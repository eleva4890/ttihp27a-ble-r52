// BLE ADV packet bit source + GFSK LUT (review A6: un-whitened ROM + 7-FF
// whitening LFSR with selectable channel; WHITEN_LFSR=0 gives the Rev 2.0
// precomputed Ch.39-only ROM for area comparison).
// Timing from clk = 16 MHz: one LUT sample every 4 clk (4 MHz), one bit = 16 clk.
`default_nettype none
module pkt_gen #(
    parameter WHITEN_LFSR = 1
) (
    input  wire       clk,
    input  wire       rst,        // synchronous, active high
    input  wire       start,      // 1-clk pulse: begin streaming (restarts from bit 0 even while busy)
    input  wire [1:0] chan_sel,   // 0: Ch.37, 1: Ch.38, 2/3: Ch.39
    input  wire [1:0] static_mode,// 0: packet, 1: all-0, 2: all-1, 3: zero code
    output reg        busy,
    output reg  [3:0] mod_code,   // signed two's complement, 4 MHz ZOH
    output reg        sample_stb  // 1-clk strobe when mod_code updates (debug/tb)
);
`include "ble_consts.vh"
    localparam [31:0] AA = 32'h8E89BED6;

    reg  [7:0] bit_idx;     // index of b_next source bit
    reg  [3:0] clk_cnt;     // 16 clk per bit
    reg        b_prev, b_cur, b_next;
    reg  [6:0] wlfsr;
    reg  [1:0] pre_cnt;     // preload counter
    reg        running;

    // ---- air-bit source (combinational on bit_idx) ----
    wire [7:0] rom_idx = bit_idx - 8'd40;
    wire [4:0] aa_idx  = bit_idx[4:0] - 5'd8;   // valid for bit_idx 8..39
    wire       in_rom  = (bit_idx >= 8'd40) && (bit_idx < 8'd208);
    reg        src_bit;
    always @(*) begin
        if (bit_idx < 8'd8)       src_bit = bit_idx[0];             // 0xAA LSB first
        else if (bit_idx < 8'd40) src_bit = AA[aa_idx];
        else if (in_rom) begin
            if (WHITEN_LFSR) src_bit = ROM_UNWHITENED[rom_idx] ^ wlfsr[0];
            else             src_bit = AIR_CH39[bit_idx];
        end else src_bit = 1'b0;
    end

    wire [5:0] ch_idx = (chan_sel == 2'd0) ? 6'd37 : (chan_sel == 2'd1) ? 6'd38 : 6'd39;
    wire       adv    = running && (clk_cnt == 4'd15) || (pre_cnt != 2'd0);

    // ---- sequencing ----
    always @(posedge clk) begin
        if (rst) begin
            busy <= 1'b0; running <= 1'b0; pre_cnt <= 2'd0;
            bit_idx <= 8'd0; clk_cnt <= 4'd0;
            b_prev <= 1'b0; b_cur <= 1'b0; b_next <= 1'b0;
            wlfsr <= 7'd0;
        end else if (start) begin           // also a restart: the dummy run during the lock -> the packet
            busy <= 1'b1; pre_cnt <= 2'd2; running <= 1'b0;
            bit_idx <= 8'd0; clk_cnt <= 4'd0;
            b_prev <= 1'b0; b_cur <= 1'b0; b_next <= 1'b0;
            wlfsr <= {1'b1, ch_idx};
        end else if (busy) begin
            if (pre_cnt != 2'd0) pre_cnt <= pre_cnt - 2'd1;
            if (pre_cnt == 2'd1) running <= 1'b1;
            if (running) clk_cnt <= clk_cnt + 4'd1;
            if (adv) begin
                b_prev  <= b_cur;
                b_cur   <= b_next;
                b_next  <= src_bit;
                bit_idx <= bit_idx + 8'd1;
                if (in_rom && wlfsr[0]) wlfsr <= ((wlfsr ^ 7'h08) >> 1) | 7'h40;  // x^7+x^4+1
                else if (in_rom)        wlfsr <= wlfsr >> 1;
                // b_cur is bit 207 when bit_idx == 209: stop at the end of that bit
                if (running && bit_idx == 8'd209) begin
                    busy <= 1'b0; running <= 1'b0;
                end
            end
        end
    end

    // ---- GFSK LUT, 4 phases per bit ----
    wire [1:0] phase = clk_cnt[3:2];
    wire [4:0] lut_i = {b_prev, b_cur, b_next, phase};
    wire [3:0] lut_v = GFSK_LUT[{lut_i, 2'b00} +: 4];
    always @(posedge clk) begin
        if (rst) begin
            mod_code <= 4'd0; sample_stb <= 1'b0;
        end else begin
            sample_stb <= 1'b0;
            case (static_mode)
                2'd1: mod_code <= 4'b1001;   // -7 : static all-0 (K_DCO calibration)
                2'd2: mod_code <= 4'b0111;   // +7 : static all-1
                2'd3: mod_code <= 4'd0;
                default: begin
                    if (start) mod_code <= 4'd0;     // as from idle, also on a restart
                    else if (running && clk_cnt[1:0] == 2'd0) begin
                        mod_code <= lut_v; sample_stb <= 1'b1;
                    end else if (!busy) mod_code <= 4'd0;
                end
            endcase
        end
    end
endmodule
`default_nettype wire
