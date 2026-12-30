// Closed-loop testbench: ble_core + behavioural DCO (real-valued periods).
// Plusargs: +CLK_MHZ=16.0 +N=155 +CHAN=2 +KF=50e3 +KC=12e6 +F0=2.85e9 +DRIFT=0 +TRIM=34 +OUT=prefix
//           +SPITRIG (start by spi_trig: 1.024 ms warm-up)  +NOLOCK (expect an aborted lock: no packet)
`timescale 1ns/1fs
module tb_ble_core;
    real clk_mhz, kf, kc, f0, km, drift_hz_per_us, f_dco, half_ns, t_hold, f_hold, f_target, sh_step;
    integer n_div, chan, fd_codes, fd_freq, fd_ds, nsamp, nds, errors, trim, sh_seen, spitrig, nolock;
    real t_trig;
    real gain;
    reg [8*64-1:0] out;
    reg clk = 0, rst_n = 0, sclk = 0, csn = 1, mosi = 0, trig = 0, wireless = 0, fdiv8 = 0;
    reg [8:0] pcfg = 9'd0;       // PINCFG builds: [0] rf [1] tap [2] mon [4:3] static [5] meas [6] manual [8:7] chan
    wire miso, lock_o, tx_o, dco_en, pa_en, tap_en, mon_en, bias_sh;
    wire [5:0] coarse; wire [8:0] fine; wire signed [4:0] mod_code; wire [4:0] pa_dac;
    wire [14:0] fine_th; wire [21:0] mod_th;
    integer th_checks, lock_clks, lock_busy, pin_checks;
    reg [1:0] pins_prev;
    reg [8*256-1:0] vcd_name;
    function integer ones(input [21:0] x); integer k; begin ones = 0; for (k = 0; k < 22; k = k + 1) ones = ones + x[k]; end endfunction
    function thermo_ok(input [21:0] x); integer k; begin thermo_ok = 1; for (k = 1; k < 22; k = k + 1) if (x[k] && !x[k-1]) thermo_ok = 0; end endfunction

`ifdef PINCFG
    ble_core #(.LOCK_TICKS(2000), .PINCFG(1)) dut (
`else
    ble_core #(.LOCK_TICKS(2000)) dut (
`endif
        .clk(clk), .rst_n(rst_n), .spi_sclk(sclk), .spi_csn(csn), .spi_mosi(mosi), .spi_miso(miso),
        .trig_a(trig), .wireless_a(wireless), .pcfg_a(pcfg), .lock_o(lock_o), .tx_o(tx_o), .fdiv8(fdiv8),
        .dco_en(dco_en), .coarse(coarse), .fine(fine), .mod_code(mod_code), .bias_sh(bias_sh),
        .fine_th(fine_th), .mod_th(mod_th),
        .pa_en(pa_en), .pa_dac(pa_dac), .tap_en(tap_en), .mon_en(mon_en));

    // ---- reference clock ----
    initial begin
        if (!$value$plusargs("CLK_MHZ=%f", clk_mhz)) clk_mhz = 16.0;
        forever #(500.0 / clk_mhz) clk = ~clk;
    end

    // ---- behavioural DCO: f = F0 - coarse*KC - fine*KF + mod*KM + drift (mod = LUT x gain, delta-sigma) ----
    initial begin
        if (!$value$plusargs("KF=%f", kf)) kf = 50e3;
        if (!$value$plusargs("KC=%f", kc)) kc = 12e6;
        if (!$value$plusargs("F0=%f", f0)) f0 = 2.85e9;
        if (!$value$plusargs("DRIFT=%f", drift_hz_per_us)) drift_hz_per_us = 0.0;
        // SHSTEP: frequency offset of the held tail bias against the tracked one (kT/C + charge injection,
        // P0-C); present whenever the S/H is open, i.e. from the lock start on
        if (!$value$plusargs("SHSTEP=%f", sh_step)) sh_step = 0.0;
        km = 250e3 / 7.0;
        forever begin
            f_dco = f0 - coarse * kc - fine * kf + $signed(mod_code) * km
                    + drift_hz_per_us * ($realtime / 1000.0) + (bias_sh ? 0.0 : sh_step);
            half_ns = 4.0e9 / f_dco;           // half period of DCO/8
            if (dco_en) #(half_ns) fdiv8 = ~fdiv8;
            else #(10.0);
        end
    end

    // ---- SPI master (mode 0, 1 MHz) ----
    task spi_xfer(input [15:0] frame, output [7:0] rd);
        integer i;
        begin
            rd = 0; csn = 0; #500;
            for (i = 15; i >= 0; i = i - 1) begin
                mosi = frame[i]; #500; sclk = 1;
                if (i < 8) rd = {rd[6:0], miso};
                #500; sclk = 0;
            end
            #500; csn = 1; #1000;
        end
    endtask
    task wr(input [3:0] a, input [7:0] d); reg [7:0] dummy; begin spi_xfer({1'b1, a, 3'b000, d}, dummy); end endtask
    task rd(input [3:0] a, output [7:0] d); begin spi_xfer({1'b0, a, 3'b000, 8'h00}, d); end endtask
    // CTRL write: SPI register, or the config pins in PINCFG builds (spi_trig -> trigger pin pulse)
    task ctrl_w(input [7:0] d); begin
`ifdef PINCFG
        pcfg[2:0] = d[2:0]; pcfg[4:3] = d[5:4]; pcfg[5] = d[6]; pcfg[6] = d[7];
        if (d[3]) begin #1000 trig = 1; #1000 trig = 0; end
        #500;
`else
        wr(4'd0, d);
`endif
    end endtask

    // ---- logging: every 4 MHz modulation sample (mod_ds adds one clk of latency), and every clk ----
    reg stb_d = 1'b0, ds_on = 1'b0;
    always @(posedge clk) begin
        stb_d <= dut.pkt_stb;
        if (stb_d) begin
            $fdisplay(fd_codes, "%0d", $signed(mod_code));
            $fdisplay(fd_freq, "%0.1f", f_dco);
            nsamp = nsamp + 1;
        end
        if (stb_d && !ds_on && dut.q == 2'd2) ds_on <= 1'b1;
        if ((stb_d && dut.q == 2'd2 || ds_on) && nds < 208 * 16) begin
            $fdisplay(fd_ds, "%0d", $signed(mod_code)); nds = nds + 1;
        end
        // thermometer decoders (fourth review): count and order match the binary codes on every clk
        th_checks = th_checks + 1;
        if (ones({7'd0, fine_th}) != fine[8:5] || !thermo_ok({7'd0, fine_th}) ||
            ones(mod_th) != $signed(mod_code) + 11 || !thermo_ok(mod_th)) begin
            $display("FAIL thermometer fine=%0d fine_th=%b mod=%0d mod_th=%b", fine, fine_th, $signed(mod_code), mod_th);
            errors = errors + 1;
        end
        // dummy run (12-15): in packet mode the modulator runs through the lock, the code to the DCO stays at mid
        if (dut.q == 2'd1 && dut.static_mode == 2'd0) begin
            lock_clks = lock_clks + 1;
            if (dut.pkt_busy) lock_busy = lock_busy + 1;
            if ($signed(mod_code) != 0 || !tx_o || lock_o) begin
                $display("FAIL mod_code %0d / tx_o %0d / lock_o %0d during the lock at %0.1f us", $signed(mod_code), tx_o, lock_o,
                         $realtime / 1000.0);
                errors = errors + 1;
            end
        end
        // status pins (12-15, fifth review): tx_o and lock_o must not switch from the hold to the end of the packet
        if (dut.static_mode == 2'd0 && (dut.q == 2'd2 || (dut.q == 2'd1 && dut.hold))) begin
            pin_checks = pin_checks + 1;
            if ({tx_o, lock_o} !== pins_prev) begin
                $display("FAIL status pin edge (tx_o %0d lock_o %0d) after the hold at %0.1f us", tx_o, lock_o, $realtime / 1000.0);
                errors = errors + 1;
            end
        end
        pins_prev = {tx_o, lock_o};
        // bias S/H (P0-C): tracks during the warm-up, open from the lock start to the end of the packet
        if ((trig || dut.warming) && dut.q == 2'd0 && bias_sh) sh_seen = 1;
        if ((dut.pll_start || dut.q == 2'd1 || dut.q == 2'd2) && bias_sh) begin
            $display("FAIL bias_sh closed during lock/TX at %0.1f us", $realtime / 1000.0); errors = errors + 1;
        end
    end

    reg [7:0] v;
    initial begin
        if (!$value$plusargs("N=%d", n_div)) n_div = 155;
        if (!$value$plusargs("CHAN=%d", chan)) chan = 2;
        if (!$value$plusargs("OUT=%s", out)) out = "tb_out";
        // activity for the post-route power windows (fourth review 12-15, pnr/power_windows.py)
        if ($value$plusargs("VCD=%s", vcd_name)) begin $dumpfile(vcd_name); $dumpvars(0, dut); end
        if (!$value$plusargs("TRIM=%d", trim)) trim = 34;
        fd_codes = $fopen({out, "_codes.txt"}, "w");
        fd_freq  = $fopen({out, "_freq.txt"}, "w");
        fd_ds    = $fopen({out, "_ds.txt"}, "w");
        nsamp = 0; nds = 0; errors = 0; sh_seen = 0; th_checks = 0; lock_clks = 0; lock_busy = 0; pin_checks = 0; pins_prev = 2'b00;
        f_target = clk_mhz * 1e6 * n_div;
        #1000 rst_n = 1; #2000;
        wr(4'd1, n_div[7:0]);
        wr(4'd2, {trim[5:0], chan[1:0]});
        #1 gain = dut.u_mds.gain_num / 256.0;   // mod_ds.v table
        pcfg[8:7] = chan[1:0];
        ctrl_w(8'h01);                         // rf_en
        rd(4'd1, v); if (v !== n_div[7:0]) begin $display("FAIL SPI readback NDIV=%0d", v); errors = errors + 1; end
        spitrig = $test$plusargs("SPITRIG"); nolock = $test$plusargs("NOLOCK");
        if (spitrig) begin
            #2000 ctrl_w(8'h09); t_trig = $realtime;  // rf_en + spi_trig: the core runs its own warm-up
            wait (dut.pll_start === 1'b1);
            $display("SPI trigger: lock starts %0.1f us after the write", ($realtime - t_trig) / 1000.0);
            if ($realtime - t_trig < 1020e3) begin $display("FAIL SPI trigger without warm-up"); errors = errors + 1; end
        end else begin
            #2000 trig = 1; #20000 trig = 0;         // 20 us warm-up, falling edge starts lock
        end
        wait (dut.hold === 1'b1); #1;
        t_hold = $realtime; f_hold = f0 - coarse * kc - fine * kf + drift_hz_per_us * (t_hold / 1000.0)
                                     + (bias_sh ? 0.0 : sh_step);
        $display("HOLD at %0.1f us: coarse=%0d fine=%0d lock_ok=%0d f_hold=%0.4f MHz err=%0.1f kHz",
                 t_hold / 1000.0, coarse, fine, dut.lock_ok, f_hold / 1e6, (f_hold - f_target) / 1e3);
        if (nolock) begin : aborted
            #2000;
            $display("NOLOCK: lock_ok=%0d lock_o=%0d tx_o=%0d dco_en=%0d q=%0d", dut.lock_ok, lock_o, tx_o, dco_en, dut.q);
            if (dut.lock_ok !== 1'b0 || lock_o !== 1'b0 || tx_o !== 1'b0 || dco_en !== 1'b0 || dut.q !== 2'd0) begin
                $display("FAIL a failed lock must not transmit"); errors = errors + 1; end
            #400000;
            if (nsamp != 0 || $signed(mod_code) != 0) begin
                $display("FAIL %0d samples / mod_code %0d after an aborted lock", nsamp, $signed(mod_code)); errors = errors + 1; end
            if (errors == 0) $display("TB PASS"); else $display("TB FAIL (%0d)", errors);
            $finish;
        end
        if (dut.lock_ok !== 1'b1) begin $display("FAIL lock_ok = 0"); errors = errors + 1; end
        wait (tx_o === 1'b1); wait (tx_o === 1'b0);
        #2000;
        $display("TX done at %0.1f us, %0d LUT samples, dco_en=%0d", $realtime / 1000.0, nsamp, dco_en);
        // K_DCO calibration (review A14-4): lock with zero modulation code in CW hold,
        // then measure phi with static all-1 and all-0.
        ctrl_w(8'b0011_1000);                  // static=3 (zero), spi_trig (1.024 ms warm-up first)
        wait (dut.q === 2'd3); #20000;          // CW reached = hold (hold is still 1 from the packet during the warm-up)
        begin : cal
            reg [7:0] h; reg signed [11:0] p1, p0;
            ctrl_w(8'b0110_0000); #1100000;    // static=2 (all-1), meas
            rd(4'd6, v); rd(4'd7, h); p1 = {h[3:0], v};
            ctrl_w(8'b0001_0000); ctrl_w(8'b0101_0000); #1100000;   // static=1 (all-0), re-arm meas
            rd(4'd6, v); rd(4'd7, h); p0 = {h[3:0], v};
            $display("K_DCO cal: phi(all-1)=%0d phi(all-0)=%0d -> deviation pk-pk %0.1f kHz (model %0.1f kHz)",
                     p1, p0, (p1 - p0) * 8.0 / (2040.0 * 8.0 / (clk_mhz * 1e6)) / 1e3, 2 * 7 * km * gain / 1e3);
            // expected counts = 500 kHz * window / 8, window = 2040 ref ticks = 2040*8/clk
            if (drift_hz_per_us == 0.0 &&
                abs_r((p1 - p0) - 500e3 * gain * (2040.0 * 8.0 / (clk_mhz * 1e6)) / 8.0) > 2.0) begin
                $display("FAIL K_DCO cal"); errors = errors + 1; end
            ctrl_w(8'b0000_0000);
            #5000 if (dco_en !== 1'b0) begin $display("FAIL dco_en after CW"); errors = errors + 1; end
        end
        // hold error: the integral path sampled at the hold is within 1 fine LSB of the ideal code (gain_sweep.py)
        if (abs_r(f_hold - f_target) > kf) begin $display("FAIL hold error > 1 fine LSB"); errors = errors + 1; end
        if (nsamp != 208 * 4) begin $display("FAIL sample count %0d", nsamp); errors = errors + 1; end
        if (!sh_seen) begin $display("FAIL bias_sh never tracked during warm-up"); errors = errors + 1; end
        $display("thermometer checks: %0d clk", th_checks);
        $display("lock (packet mode): %0d clk, modulator running %0d clk", lock_clks, lock_busy);
        $display("status pins held from the hold to the end of the packet: %0d clk checked", pin_checks);
        if (pin_checks == 0) begin $display("FAIL no status-pin checks"); errors = errors + 1; end
        if (lock_clks == 0 || lock_busy < lock_clks - 64) begin
            $display("FAIL modulator idle during the lock"); errors = errors + 1; end
        if (errors == 0) $display("TB PASS"); else $display("TB FAIL (%0d)", errors);
        $fclose(fd_codes); $fclose(fd_freq); $fclose(fd_ds);
        $finish;
    end
    function real abs_r(input real x); abs_r = (x < 0) ? -x : x; endfunction
    initial begin #12_000_000; $display("TB FAIL timeout"); $finish; end
endmodule
