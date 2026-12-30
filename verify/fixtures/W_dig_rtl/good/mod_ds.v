// Modulation-gain trim (third review 12-14, P0-A; table from the K_mod budget, p0-3 results sec. 3.5):
// first-order delta-sigma at clk (16 MHz).  The 4-bit GFSK LUT code (4 MHz ZOH) is scaled by
// g = GAIN_NUM[trim] / 256 and re-quantised every clk, so the average deviation is set in equal-ratio
// steps of 2.4^(1/63) (1.40 %) from g 0.625 (trim 0) to 1.496 (trim 63), exactly 1 at trim 34
// (then the accumulator stays 0 and mod_out == lut).
// Needed: 0.65..1.34 on the looped PDN, up to 1.48 with the floating bound (SS 0 C, Ch.37).
// Range: |lut| <= 7, g <= 1.50 -> mod_out in -11..+11 (modulation bank 22 elements).
// Table = gfsk.GAIN_NUM (bit-exact).
`default_nettype none
module mod_ds (
    input  wire              clk,
    input  wire              rst,
    input  wire              en,        // 0: output 0, accumulator cleared
    input  wire              clr,       // 1: same as en = 0 for one clk (start of the real packet)
    input  wire signed [3:0] lut,
    input  wire        [5:0] trim,
    output reg  signed [4:0] mod_out
);
    reg [8:0] gain_num;
    always @(*) begin
        case (trim)
            6'd0: gain_num = 9'd160;
            6'd1: gain_num = 9'd162;
            6'd2: gain_num = 9'd164;
            6'd3: gain_num = 9'd166;
            6'd4: gain_num = 9'd169;
            6'd5: gain_num = 9'd171;
            6'd6: gain_num = 9'd173;
            6'd7: gain_num = 9'd176;
            6'd8: gain_num = 9'd178;
            6'd9: gain_num = 9'd181;
            6'd10: gain_num = 9'd183;
            6'd11: gain_num = 9'd186;
            6'd12: gain_num = 9'd189;
            6'd13: gain_num = 9'd191;
            6'd14: gain_num = 9'd194;
            6'd15: gain_num = 9'd197;
            6'd16: gain_num = 9'd199;
            6'd17: gain_num = 9'd202;
            6'd18: gain_num = 9'd205;
            6'd19: gain_num = 9'd208;
            6'd20: gain_num = 9'd211;
            6'd21: gain_num = 9'd214;
            6'd22: gain_num = 9'd217;
            6'd23: gain_num = 9'd220;
            6'd24: gain_num = 9'd223;
            6'd25: gain_num = 9'd226;
            6'd26: gain_num = 9'd229;
            6'd27: gain_num = 9'd232;
            6'd28: gain_num = 9'd236;
            6'd29: gain_num = 9'd239;
            6'd30: gain_num = 9'd242;
            6'd31: gain_num = 9'd246;
            6'd32: gain_num = 9'd249;
            6'd33: gain_num = 9'd252;
            6'd34: gain_num = 9'd256;
            6'd35: gain_num = 9'd260;
            6'd36: gain_num = 9'd263;
            6'd37: gain_num = 9'd267;
            6'd38: gain_num = 9'd271;
            6'd39: gain_num = 9'd274;
            6'd40: gain_num = 9'd278;
            6'd41: gain_num = 9'd282;
            6'd42: gain_num = 9'd286;
            6'd43: gain_num = 9'd290;
            6'd44: gain_num = 9'd294;
            6'd45: gain_num = 9'd298;
            6'd46: gain_num = 9'd302;
            6'd47: gain_num = 9'd307;
            6'd48: gain_num = 9'd311;
            6'd49: gain_num = 9'd315;
            6'd50: gain_num = 9'd320;
            6'd51: gain_num = 9'd324;
            6'd52: gain_num = 9'd329;
            6'd53: gain_num = 9'd333;
            6'd54: gain_num = 9'd338;
            6'd55: gain_num = 9'd343;
            6'd56: gain_num = 9'd348;
            6'd57: gain_num = 9'd352;
            6'd58: gain_num = 9'd357;
            6'd59: gain_num = 9'd362;
            6'd60: gain_num = 9'd367;
            6'd61: gain_num = 9'd373;
            6'd62: gain_num = 9'd378;
            6'd63: gain_num = 9'd383;
            default: gain_num = 9'd256;
        endcase
    end
    wire signed [13:0] p = lut * $signed({1'b0, gain_num});
    reg         [7:0] acc;
    /* verilator lint_off UNUSEDSIGNAL */   // s[13] is the sign copy; |s| < 4096 by the range above
    wire signed [13:0] s = p + $signed({6'd0, acc});
    /* verilator lint_on UNUSEDSIGNAL */
    always @(posedge clk) begin
        if (rst || !en || clr) begin
            acc <= 8'd0; mod_out <= 5'sd0;
        end else begin
            acc     <= s[7:0];
            mod_out <= s[12:8];             // floor(s / 256)
        end
    end
endmodule
`default_nettype wire
