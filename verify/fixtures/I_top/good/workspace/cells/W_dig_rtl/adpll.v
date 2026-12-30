// Counter-based integer-N ADPLL with Hold (review A10) -- v2, area-reduced.
//   f_DCO = clk * N   (clk/8 reference, DCO/8 prescaler -> ratios cancel)
// The ~310 MHz DCO/8 clock only drives a free-running 5-bit Gray counter; the
// clk domain samples it (2-FF sync; Gray => +-1 count error, never accumulated)
// and accumulates the phase error phi = sum(counts) - N*ref_ticks.
// One accumulator (phi) and one timer (ticks) serve all three uses:
//   coarse SAR : sign of phi over an 8-ref-tick gate (4 us) per bit
//   fine PI    : fine = BASE + Kp*phi + integ>>KI_SH, integral-only at hold
//   K_DCO cal  : in IDLE/HOLD with meas_mode, phi over 2040 ref ticks (1.02 ms)
//   hold, no meas_mode: phi keeps accumulating open-loop (fine, integ and lock_ok stay frozen), so the
//                datapath toggles as in the fine loop (integ_n etc. still follow phi_n every clk).  integ
//                is not updated: open-loop it would integrate the phase and ramp, moving its upper bits.  Holding phi at 0 instead made phi_n = delta - N
//                change sign every ref tick and flip the upper bits of the 18-bit sums: about +0.1 mA of
//                logic current from the hold on, a CFO step through K_VDD (fourth review 12-15).
//                PHIL/PHIH read the lock-time sawtooth (0..~140) in hold, no longer 0; a K_DCO /
//                offset measurement (meas_mode) still starts from phi = 0.
//                -> f - N*clk = phi * 8 / 1.02 ms (7.84 kHz per count)
// Code convention: larger code = more capacitance = lower frequency.
// Reach check (sixth review 12-15, P0-2): the SAR decides at fine = BASE (128), so it leaves
// f(coarse, BASE) - f_target in [0, K_c) and the fine loop must reach BASE + K_c/K_f.  Above
// K_c/K_f = 383 (e.g. K_c 15 MHz, K_f 30 kHz) that is past 511 although coarse+1 would lock at a
// small fine code (the 13-bit integrator then wraps against the rail).  After the last SAR bit
// one more gate runs at fine = 511: still too fast there -> coarse + 1.  The SAR gates (8 ticks)
// resolve 1 count = 2 MHz (67 LSB at K_f 30 kHz) but the fine range overlaps K_c 15 MHz by only
// 11 LSB, so this gate is 128 ticks (64 us, 0.125 MHz per count).  The fine need
// then lies in 511 - K_c/K_f .. 128, inside 0..511 while K_c/K_f <= 511.  The lock is 65 us longer,
// always (fixed lock time kept).
// Start position (iteration 5): BASE was 128, so the fine code ended in 128 .. 128 + K_c/K_f.  With 256 at most about 60 % of the fine units
// sit at the supply level at hold.  The supply sensitivity of the DCO grows by 0.11 MHz/V per unit at that level (SS 85 C).
// Reach gate: now at fine = 480 instead of 511.  A target that needs more than 480 moves on to coarse + 1, so the integrator never works at the
// rail (with 511 the lock failed when the need was 505 .. 511, tb: K_c/K_f = 266).  The fine code at hold then lies in 480 - K_c/K_f .. 480
// (K_c/K_f above 235) or 245 .. 245 + K_c/K_f; every K_c/K_f up to 460 locks.
// Integrator stop (iteration 5): with K_f 30 kHz the overshoot from BASE could pass the 13-bit range and wrap (lock lost, seen in dig5/lockrange.py).
// Hold rounding (sixth review 12-15): the integral path sits ~0.5 LSB above the average fine
// code (the proportional path carries Kp x mean(phi)), so the old round-half-up of integ/8 gave
// ceil(x) of the ideal code x: hold errors up to 1 LSB (-65 kHz at K_f 70 kHz).  The hold is now
// the floor of integ/8 (nearest code; gain sweep in tb/gain_sweep.py).
// lock_ok (at hold) = |phi| <= 4 counts, f_hold inside 0..511 (fine not railed), and no
// |phi| >= 1024 in the second half of the fine loop (a 12-bit phi that wrapped would look small).
// warm (from ble_core, SPI trigger): in IDLE or HOLD the tick counter times the warm-up, warm_done
// after 2048 ref ticks (1.024 ms).
`default_nettype none
module adpll #(
    parameter CW = 6,           // coarse bits
    parameter FW = 9,           // fine bits
    parameter KP_SH = 4,        // Kp = 2^KP_SH (LSB per count)
    parameter KI_SH = 3,        // Ki = 2^-KI_SH
    parameter LOCK_TICKS = 2000  // fine-loop duration in ref ticks (0.5 us each), < 2048
) (
    input  wire          clk,
    input  wire          rst,
    input  wire          rst_n_async, // for the DCO/8-domain counter
    input  wire          fdiv8,       // DCO/8 from the analog prescaler
    input  wire          start,       // 1-clk pulse
    input  wire [7:0]    n_div,
    input  wire          meas_mode,
    input  wire          warm,        // SPI warm-up running (IDLE)
    output wire          warm_done,   // 1-clk pulse after 2048 ref ticks of warm
    output reg  [CW-1:0] coarse,
    output reg  [FW-1:0] fine,
    output reg           lock_ok,     // |phi| <= 4, fine not railed, no phase overflow (at hold)
    output wire          done,        // hold reached (codes frozen)
    output wire          div16,       // DCO/128 for the monitor pin (bit 3 of the DCO/8 counter)
    output reg  signed [11:0] phi     // phase-error accumulator (readable)
);
    localparam [FW-1:0] BASE = {1'b1, {(FW-1){1'b0}}};  // half scale during SAR (iteration 5, see the header)
    localparam [FW-1:0] REACH = {4'b1111, {(FW-4){1'b0}}};    // fine code of the reach gate: 480
    localparam integer IW = FW + KI_SH + 1;               // integrator width (signed)
    localparam integer SW = 18;                           // fine-code sum width (signed)

    // ---------------- DCO/8 domain: 5-bit Gray counter ----------------
    reg  [4:0] bcnt, gray_f;
    wire [4:0] bcnt_n = bcnt + 5'd1;
    assign div16 = bcnt[3];
    always @(posedge fdiv8 or negedge rst_n_async) begin
        if (!rst_n_async) begin bcnt <= 5'd0; gray_f <= 5'd0; end
        else begin bcnt <= bcnt_n; gray_f <= bcnt_n ^ (bcnt_n >> 1); end
    end

    // ---------------- clk domain: sample, Gray->binary, delta ----------------
    reg  [4:0] g_s1, g_s2, b_prev;
    wire [4:0] b_now = {g_s2[4],
                        g_s2[4] ^ g_s2[3],
                        g_s2[4] ^ g_s2[3] ^ g_s2[2],
                        g_s2[4] ^ g_s2[3] ^ g_s2[2] ^ g_s2[1],
                        g_s2[4] ^ g_s2[3] ^ g_s2[2] ^ g_s2[1] ^ g_s2[0]};
    wire [4:0] delta = b_now - b_prev;   // mod 32; 19.4 per clk at 2480 MHz, < 32 up to 4 GHz
    always @(posedge clk) begin
        if (rst) begin g_s1 <= 5'd0; g_s2 <= 5'd0; b_prev <= 5'd0; end
        else begin g_s1 <= gray_f; g_s2 <= g_s1; b_prev <= b_now; end
    end

    reg  [2:0] refdiv;
    wire ref_tick = (refdiv == 3'd7);
    always @(posedge clk) refdiv <= rst ? 3'd0 : refdiv + 3'd1;

    // ---------------- loop ----------------
    localparam S_IDLE = 2'd0, S_COARSE = 2'd1, S_FINE = 2'd2, S_HOLD = 2'd3;
    reg  [1:0]  st;
    reg  [2:0]  cbit;
    reg  [10:0] ticks;
    reg  signed [IW-1:0] integ;
    reg         reach, ovf;

    wire signed [11:0] phi_n = phi + $signed({7'd0, delta})
                             - (ref_tick ? $signed({4'd0, n_div}) : 12'sd0);
    wire signed [IW-1:0] integ_n = integ + {{(IW-12){phi_n[11]}}, phi_n};
    wire signed [SW-1:0] base_s = $signed({{(SW-FW){1'b0}}, BASE});
    wire signed [SW-1:0] p_term = $signed({{(SW-12){phi_n[11]}}, phi_n}) <<< KP_SH;
    wire signed [SW-1:0] i_term = $signed({{(SW-IW){integ_n[IW-1]}}, integ_n}) >>> KI_SH;
    wire signed [SW-1:0] f_run  = base_s + p_term + i_term;
    // hold: integral path only, floored (= nearest code, see the header)
    wire signed [SW-1:0] f_hold = base_s + i_term;
    wire hold_lo = f_hold[SW-1];
    wire hold_hi = !f_hold[SW-1] && (|f_hold[SW-2:FW]);
    wire in_range = !hold_lo && !hold_hi;
    wire windup = (hold_hi && !phi_n[11]) || (hold_lo && phi_n[11]);   // integrator beyond the rail and still pushing outwards: stop it
    wire big = phi_n[11] ^ phi_n[10];                     // |phi| >= 1024

    function [FW-1:0] sat;
        input signed [SW-1:0] v;
        begin
            if (v[SW-1]) sat = {FW{1'b0}};
            else if (|v[SW-2:FW]) sat = {FW{1'b1}};
            else sat = v[FW-1:0];
        end
    endfunction

    assign done = (st == S_HOLD);
    // warm only comes while ble_core is idle, i.e. the loop is in IDLE or HOLD (it stays in HOLD after a packet)
    assign warm_done = warm && !meas_mode && ref_tick && (ticks == 11'h7ff);

    always @(posedge clk) begin
        if (rst) begin
            st <= S_IDLE; coarse <= {CW{1'b0}}; fine <= BASE; lock_ok <= 1'b0;
            cbit <= 3'd0; ticks <= 11'd0; phi <= 12'sd0; integ <= {IW{1'b0}}; reach <= 1'b0; ovf <= 1'b0;
        end else if (start) begin
            st <= S_COARSE; cbit <= CW - 1; coarse <= {1'b1, {(CW-1){1'b0}}};
            fine <= BASE; lock_ok <= 1'b0; ticks <= 11'd0; phi <= 12'sd0; reach <= 1'b0; ovf <= 1'b0;
        end else begin
            if (ref_tick) ticks <= ticks + 11'd1;
            case (st)
            S_COARSE: begin
                // ticks 0..1: settle (phi held at 0); 2..9: gate; decide at tick 9
                if (ticks < 11'd2) phi <= 12'sd0; else phi <= phi_n;
                if (ref_tick && ticks == (reach ? 11'd129 : 11'd9)) begin
                    ticks <= 11'd0; phi <= 12'sd0;
                    if (reach) begin                                // gate at fine = REACH done
                        if (!phi_n[11] && coarse != {CW{1'b1}}) coarse <= coarse + 1'b1;   // still too fast
                        reach <= 1'b0; fine <= BASE; st <= S_FINE; integ <= {IW{1'b0}};
                    end else begin
                        if (phi_n[11]) coarse[cbit] <= 1'b0;      // too slow with this bit -> clear
                        if (cbit == 3'd0) begin reach <= 1'b1; fine <= REACH; end
                        else begin cbit <= cbit - 3'd1; coarse[cbit - 3'd1] <= 1'b1; end
                    end
                end
            end
            S_FINE: begin
                phi <= phi_n;
                if (ref_tick) begin
                    if (!windup) integ <= integ_n;
                    fine  <= sat(f_run);
                    if (ticks >= LOCK_TICKS / 2 && big) ovf <= 1'b1;
                    if (ticks == LOCK_TICKS - 1) begin
                        st <= S_HOLD; fine <= sat(f_hold); ticks <= 11'd0;
                        lock_ok <= (phi_n <= 12'sd4) && (phi_n >= -12'sd4) && in_range && !ovf && !big;
                    end
                end
            end
            S_HOLD: begin   // open-loop accumulation (see the header), or the K_DCO / offset measurement
                if (!meas_mode) begin
                    phi <= phi_n;
                    if (!warm) ticks <= 11'd0;                          // warm: ticks time the warm-up
                end else if (ticks < 11'd2) phi <= 12'sd0;
                else if (ticks < 11'd2042) phi <= phi_n;
                else ticks <= ticks;                              // window closed: freeze
            end
            default: begin  // S_IDLE: optional K_DCO / offset measurement
                if (!meas_mode || ticks < 11'd2) begin
                    phi <= 12'sd0;
                    if (!meas_mode && !warm) ticks <= 11'd0;          // warm: ticks time the warm-up
                end else if (ticks < 11'd2042) phi <= phi_n;
                else ticks <= ticks;                              // window closed: freeze
            end
            endcase
        end
    end
endmodule
`default_nettype wire
