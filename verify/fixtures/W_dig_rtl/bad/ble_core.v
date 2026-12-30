// expected-fail: analog_lines
// Digital core of the TTIHP27a BLE beacon (v2, area-reduced): SPI registers,
// TX sequencer, ADPLL (adpll.v) and packet/GFSK generator (pkt_gen.v).
//
// Sequence (review A1/A9): trigger pin high -> DCO on (warm-up = high time, set
// by the RP2040); trigger falling edge (or SPI one-shot) -> lock (coarse SAR +
// fine PI, ~1.03 ms) -> hold & send 208 bits -> DCO off.  During the lock (packet mode) the packet
// generator and the delta-sigma already run on the same packet, with the code to the DCO held at mid,
// so the digital supply current does not step when the packet starts (fourth review 12-15: the step
// coincides with the hold and becomes CFO through K_VDD, up to ~87 kHz at SS 1.08 V).  No on-chip interval
// timer.  With static_mode != 0 the DCO stays on in hold after locking
// (continuous carrier at -7/+7/0 modulation code) until static_mode is cleared:
// used with meas_mode for on-chip K_DCO / offset calibration (review A14-4).
//
// Register map (8-bit):
//  0 CTRL  [0] rf_en [1] tap_en [2] mon_en [3] spi_trig (self-clearing)
//          [5:4] static_mode (0 packet, 1 all-0, 2 all-1, 3 zero) [6] meas_mode [7] manual
//  1 NDIV  N (default 155: 16 MHz x 155 = 2480 MHz); in manual mode: fine[8:1]
//  2 CFG   [1:0] chan_sel (0:37 1:38 2/3:39, default 2) [7:2] modtrim (default 34: gain 1, mod_ds.v table)
//  3 PA    [4:0] tap amplitude (default 0 = off) [5] ua[0] override switch [6] ua[1] external bias switch; set before the lock
//  4 MANC  [5:0] manual coarse
//  5 STAT  (RO) [0] lock_ok [1] hold [2] tx_busy [3] dco_en
//  6 PHIL  (RO) phi[7:0]     7 PHIH (RO) phi[11:8] (sign-extended)
//  8 CODEC (RO) coarse       9 CODEF (RO) fine[8:1]
//
// PINCFG = 1 (review point 4, area option 1): CTRL and chan_sel come from pins instead of SPI
// (driven by the RP2040; change them only while idle, except static_mode/meas_mode which are
// re-synchronised because the K_DCO calibration changes them in CW hold).  pcfg_a:
//   [0] rf_en [1] tap_en [2] mon_en [4:3] static_mode [5] meas_mode [6] manual [8:7] chan_sel
// There is no spi_trig in this mode: lock is started by the trigger pin only.  Address 0 reads
// back the pins, address 2 reads {modtrim, chan_sel}.
`default_nettype none
module ble_core #(
    parameter WHITEN_LFSR = 1,
    parameter LOCK_TICKS  = 2000,
    parameter PINCFG      = 0
) (
    input  wire       clk,          // 16 MHz reference
    input  wire       rst_n,
    // pins
    input  wire       spi_sclk, spi_csn, spi_mosi,
    output wire       spi_miso,
    input  wire       trig_a,       // high: DCO warm-up; falling edge: lock + TX
    input  wire       wireless_a,   // 1 = wireless mode: monitor and tap forced off
    /* verilator lint_off UNUSEDSIGNAL */
    input  wire [8:0] pcfg_a,       // PINCFG = 1 only (see above); tie to 0 otherwise
    /* verilator lint_on UNUSEDSIGNAL */
    output wire       lock_o,       // lock_ok, shown outside the lock and the packet
    output wire       tx_o,         // lock start .. end of packet (packet mode)
    // analog interface
    input  wire       fdiv8,        // DCO/8 from the prescaler
    output wire       dco_en,
    output wire [5:0] coarse,
    output wire [8:0] fine,
    output wire signed [4:0] mod_code,   // LUT x gain, delta-sigma at 16 MHz (mod_ds.v), -11..+11; 0 during the lock
    output wire       bias_sh,      // tail-bias sample switch: 1 = track (warm-up, and whenever the DCO is off), 0 = hold from lock start
    output wire [14:0] fine_th,     // fine bank upper 4 bits fine[8:5] as 15 thermometer lines (fine[4:0] stays binary)
    output wire [21:0] mod_th,      // modulation bank: mod_code + 11 as 22 thermometer lines (11 ones at mid)
    output wire       pa_en,
    output wire [4:0] pa_dac,
    output wire       tap_en,
    output wire       mon_en,
    // lines that go to the analog blocks as they are (iteration 5: the blocks and the core had never been connected)
    output wire [14:0] ft_a,        // = ~fine_th: DCO fine units take source/drain high = less capacitance, fine up = frequency down
    output wire [4:0]  f_a,         // = ~fine[4:0], same reason (mod_th goes out unchanged: up = frequency up)
    output wire [4:0]  tap_dac,     // pa_dac while the conducted tap is on, 0 = tap off
    output wire        sw0_en,      // ua[0] modulation override switch (PA register bit 5)
    output wire        sw1_en,      // ua[1] external bias switch (PA register bit 6)
    output wire        mon_o        // DCO/128 = 19.375 MHz for uo_out[0], low while mon_en = 0
);
    // reset: asynchronous assert, synchronous release
    reg [1:0] rst_sync;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) rst_sync <= 2'b11; else rst_sync <= {rst_sync[0], 1'b0};
    wire rst = rst_sync[1];

    // ---------------- registers ----------------
    /* verilator lint_off UNUSEDSIGNAL */   // PINCFG = 1 leaves CTRL and chan_sel unused
    reg [7:0] r_ctrl;
    reg [7:0] r_cfg;
    /* verilator lint_on UNUSEDSIGNAL */
    reg [7:0] r_ndiv;
    reg [5:0] r_manc;
    reg [6:0] r_pa;                 // [4:0] tap amplitude, [5] ua[0] switch, [6] ua[1] switch
    wire [3:0] addr; wire [7:0] wdata; wire wr_stb;
    reg  [7:0] rdata;
    wire [7:0] ctrl;          // CTRL as used by the logic (register or pins, see PINCFG)
    wire [1:0] chan_sel;

    wire              lock_ok, hold, pkt_busy;
    wire              tx_busy;      // pkt_busy of the real packet only (not the dummy run during the lock)
    wire signed [11:0] phi;
    wire [5:0] pll_coarse; wire [8:0] pll_fine;
    reg        seq_dco;

    always @(*) begin
        case (addr)
            4'd0: rdata = ctrl;
            4'd1: rdata = r_ndiv;
            4'd2: rdata = {r_cfg[7:2], chan_sel};
            4'd3: rdata = {1'b0, r_pa};
            4'd4: rdata = {2'd0, r_manc};
            4'd5: rdata = {4'd0, dco_en, tx_busy, hold, lock_ok};
            4'd6: rdata = phi[7:0];
            4'd7: rdata = {{4{phi[11]}}, phi[11:8]};
            4'd8: rdata = {2'd0, pll_coarse};
            4'd9: rdata = pll_fine[8:1];
            default: rdata = 8'd0;
        endcase
    end

    spi_slave u_spi (.clk(clk), .rst(rst), .sclk_a(spi_sclk), .csn_a(spi_csn), .mosi_a(spi_mosi),
                     .miso(spi_miso), .addr(addr), .wr_stb(wr_stb), .wdata(wdata), .rdata(rdata));

    always @(posedge clk) begin
        if (rst) begin
            r_ctrl <= 8'h00; r_ndiv <= 8'd155; r_cfg <= {6'd34, 2'd2}; r_pa <= 7'd0; r_manc <= 6'd32;
        end else begin
            if (r_ctrl[3]) r_ctrl[3] <= 1'b0;   // spi_trig self-clears
            if (wr_stb) case (addr)
                4'd0: r_ctrl <= wdata;
                4'd1: r_ndiv <= wdata;
                4'd2: r_cfg  <= wdata;
                4'd3: r_pa   <= wdata[6:0];
                4'd4: r_manc <= wdata[5:0];
                default: ;
            endcase
        end
    end
    // CTRL as seen by the logic: SPI register, or pins (PINCFG)
    generate if (PINCFG != 0) begin : g_pincfg
        reg [2:0] sm_s1, sm_s2;                         // static_mode + meas_mode synchroniser
        always @(posedge clk) begin
            sm_s1 <= rst ? 3'd0 : {pcfg_a[5], pcfg_a[4:3]};
            sm_s2 <= rst ? 3'd0 : sm_s1;
        end
        assign ctrl     = {pcfg_a[6], sm_s2[2], sm_s2[1:0], 1'b0, pcfg_a[2:0]};
        assign chan_sel = pcfg_a[8:7];
    end else begin : g_spicfg
        assign ctrl     = r_ctrl;
        assign chan_sel = r_cfg[1:0];
    end endgenerate
    wire       manual = ctrl[7];
    wire [1:0] static_mode = ctrl[5:4];

    // ---------------- trigger ----------------
    reg [2:0] trig_s;
    reg [1:0] wl_s;
    always @(posedge clk) begin
        trig_s <= rst ? 3'b000 : {trig_s[1:0], trig_a};
        wl_s   <= rst ? 2'b11  : {wl_s[0], wireless_a};
    end
    wire trig_hi   = trig_s[1];
    wire wireless  = wl_s[1];
    // SPI trigger (sixth review 12-15, P0-2): spi_trig used to start the lock at once, so the DCO had no
    // warm-up and the bias S/H never tracked.  It now runs the same warm-up as the pin for 2048 ref
    // ticks (1.024 ms, DCO on, S/H tracking; timed by the ADPLL tick counter) and then starts the lock.
    reg        warming;
    wire       warm_done;
    wire       trig_fall = (trig_s[2:1] == 2'b10) | warm_done;

    // ---------------- sequencer ----------------
    localparam Q_IDLE = 2'd0, Q_LOCK = 2'd1, Q_TX = 2'd2, Q_CW = 2'd3;
    reg [1:0] q;
    reg       pll_start, pkt_start;
    // Tail-bias sample-and-hold (third review 12-14, P0-C): the switch tracks the bias during the
    // warm-up and opens at the edge that starts the lock, so its kT/C and charge injection are a static
    // offset that the lock calibrates out; it stays open through lock, hold and the packet.
    // It closes again one clk after the packet and stays closed while the DCO is off: with dco_en = 0 the bias cell then
    // pulls the tail gate to ground.  Left open, the gate would keep its voltage and the tail its current for milliseconds.
    reg       sh_track;
    reg       busy_d;          // mod_ds has one clk of latency: keep it enabled for the last output
    always @(posedge clk) begin
        if (rst || q != Q_IDLE || manual || warm_done) warming <= 1'b0;
        else if (ctrl[3]) warming <= 1'b1;
    end
    always @(posedge clk) begin
        pll_start <= 1'b0; pkt_start <= 1'b0;
        if (rst) begin
            q <= Q_IDLE; seq_dco <= 1'b0; sh_track <= 1'b1;
        end else case (q)
            Q_IDLE: begin
                seq_dco  <= (trig_hi | warming) & ~manual;       // warm-up while the pin is high (or SPI warm-up)
                sh_track <= 1'b1;
                if (trig_fall && !manual) begin
                    q <= Q_LOCK; seq_dco <= 1'b1; pll_start <= 1'b1; sh_track <= 1'b0;
                end
            end
            // lock_ok = 0 at the hold (sixth review 12-15, P0-2): no packet; the DCO goes off and lock_o
            // shows 0 at once.  CW (calibration) holds regardless, as before.
            Q_LOCK: if (hold && !pll_start) begin
                if (static_mode != 2'd0) q <= Q_CW;
                else if (lock_ok) begin q <= Q_TX; pkt_start <= 1'b1; end
                else begin q <= Q_IDLE; seq_dco <= 1'b0; end
            end
            // the DCO stays on for the clk of the last delta-sigma output (busy_d), sixth review 12-15
            Q_TX:   if (!pkt_busy && !busy_d && !pkt_start) begin q <= Q_IDLE; seq_dco <= 1'b0; end
            Q_CW:   if (static_mode == 2'd0) begin q <= Q_IDLE; seq_dco <= 1'b0; end
        endcase
    end

    wire              div16;
    adpll #(.LOCK_TICKS(LOCK_TICKS)) u_pll (
        .clk(clk), .rst(rst), .rst_n_async(rst_n), .fdiv8(fdiv8), .start(pll_start),
        .n_div(r_ndiv), .meas_mode(ctrl[6]), .warm(warming), .warm_done(warm_done), .coarse(pll_coarse), .fine(pll_fine),
        .lock_ok(lock_ok), .done(hold), .div16(div16), .phi(phi));

    /* verilator lint_off UNUSEDSIGNAL */
    wire pkt_stb;  // debug strobe of the real packet, observed by the testbench only
    /* verilator lint_on UNUSEDSIGNAL */
    wire              pkt_stb_raw;
    wire signed [3:0] lut_code;
    wire signed [4:0] mds_out;
    always @(posedge clk) busy_d <= rst ? 1'b0 : pkt_busy;
    // Dummy run (fourth review 12-15): in packet mode the generator streams the same packet in a loop for
    // the whole lock (restarted whenever it ends), and pkt_start restarts it from bit 0 at the hold.  The
    // code to the DCO is held at 0 (mid) during the lock and in the pkt_start clk, and the delta-sigma is
    // cleared then, so the real packet is bit-exact with the code stream of a generator started from idle.
    wire dummy_go = (q == Q_LOCK) && (static_mode == 2'd0) && !pkt_busy;
    wire mute     = ((q != Q_TX) && (static_mode == 2'd0)) || pkt_start;   // also after an aborted lock
    pkt_gen #(.WHITEN_LFSR(WHITEN_LFSR)) u_pkt (
        .clk(clk), .rst(rst), .start(pkt_start | dummy_go), .chan_sel(chan_sel),
        .static_mode(static_mode), .busy(pkt_busy), .mod_code(lut_code), .sample_stb(pkt_stb_raw));
    mod_ds u_mds (
        .clk(clk), .rst(rst), .en(pkt_busy | busy_d | (static_mode != 2'd0)), .clr(pkt_start),
        .lut(lut_code), .trim(r_cfg[7:2]), .mod_out(mds_out));
    assign mod_code = mute ? 5'sd0 : mds_out;
    assign tx_busy  = pkt_busy && (q == Q_TX) && !pkt_start;
    assign pkt_stb  = pkt_stb_raw && tx_busy;

    // ---------------- analog controls ----------------
    assign dco_en  = seq_dco | manual;
    assign coarse  = manual ? r_manc : pll_coarse;
    assign fine    = manual ? {r_ndiv, 1'b0} : pll_fine;
    assign bias_sh = sh_track;
    // thermometer decoders for the analog banks (fourth review 12-15): combinational from registered codes.
    // A decoder glitch lasts ~0.1 ns; even 5 units of 37 kHz for 0.1 ns is a 1e-4 rad phase hit.
    wire [3:0]        fine_hi = fine[8:5];
    wire signed [5:0] mod_k   = {mod_code[4], mod_code} + 6'sd11;      // 0..22
    genvar gi;
    generate
        for (gi = 0; gi < 15; gi = gi + 1) begin : g_fth
            assign fine_th[gi] = (fine_hi > gi);
        end
        for (gi = 0; gi < 22; gi = gi + 1) begin : g_mth
            assign mod_th[gi] = (mod_k > gi);
        end
    endgenerate
    // pa_en follows dco_en (warm-up -> lock -> TX/CW) so that no analog load or bias changes
    // between lock and the end of the packet (review point 2: a step inside the packet creeps
    // with the bias settling and directly through K_VDD).
    assign pa_en   = ctrl[0] & dco_en;
    assign pa_dac  = r_pa[4:0];
    assign tap_dac = r_pa[4:0] & {5{tap_en}};
    assign sw0_en  = r_pa[5];
    assign sw1_en  = r_pa[6];
    assign ft_a    = fine_th;
    assign f_a     = ~fine[4:0];
    assign mon_o   = div16 & mon_en;
    assign tap_en  = ctrl[1] & ~wireless;
    assign mon_en  = ctrl[2] & ~wireless;
    // Status pins (fifth review 12-15): no pin may switch from the hold to the end of the packet, since an
    // output edge is a supply-current step through the TT mux at the moment the frequency is frozen.
    // tx_o is high from the lock start to the end of the packet (packet mode); the fixed lock time makes
    // its rising edge a scope trigger ~1.03 ms before the packet.  lock_o shows lock_ok only outside the
    // lock and the packet: it falls at the lock start and shows the result after the packet (in CW mode
    // right away).  STAT keeps the live lock_ok / tx_busy.
    wire seq_tx = (static_mode == 2'd0) && ((q == Q_LOCK) || (q == Q_TX));
    assign lock_o  = lock_ok && !seq_tx;
    assign tx_o    = seq_tx;
endmodule
`default_nettype wire
