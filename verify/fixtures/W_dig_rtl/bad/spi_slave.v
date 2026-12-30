// SPI mode-0 slave, oversampled by clk (SCLK <= clk/8) -- v2, single 8-bit shift
// register. 16-bit frame, MSB first:
//   byte 1: [7] write, [6:3] address, [2:0] don't care
//   byte 2: write data (MOSI) / read data of the addressed register (MISO)
// MISO changes 2-3 clk after the SCLK edge (synchroniser latency), which gives
// the master its hold time at the sampling (rising) edge.
`default_nettype none
module spi_slave (
    input  wire       clk,
    input  wire       rst,
    input  wire       sclk_a, csn_a, mosi_a,   // asynchronous pins
    output wire       miso,
    output reg  [3:0] addr,
    output reg        wr_stb,                  // 1-clk pulse; data on wdata
    output wire [7:0] wdata,
    input  wire [7:0] rdata                    // register addressed by addr (comb.)
);
    reg [2:0] sclk_s;
    reg [1:0] csn_s, mosi_s;
    always @(posedge clk) begin
        if (rst) begin sclk_s <= 3'b000; csn_s <= 2'b11; mosi_s <= 2'b00; end
        else begin
            sclk_s <= {sclk_s[1:0], sclk_a};
            csn_s  <= {csn_s[0], csn_a};
            mosi_s <= {mosi_s[0], mosi_a};
        end
    end
    wire sel  = ~csn_s[1];
    wire rise = sel & (sclk_s[2:1] == 2'b01);
    wire fall = sel & (sclk_s[2:1] == 2'b10);

    reg [3:0] cnt;
    reg [7:0] sh;
    reg       wr;
    always @(posedge clk) begin
        wr_stb <= 1'b0;
        if (rst) begin
            cnt <= 4'd0; sh <= 8'd0; wr <= 1'b0; addr <= 4'd0;
        end else if (!sel) begin
            cnt <= 4'd0;
        end else begin
            if (rise) begin
                sh  <= {sh[6:0], mosi_s[1]};
                cnt <= cnt + 4'd1;
                if (cnt == 4'd7) begin wr <= sh[6]; addr <= sh[5:2]; end   // command byte
                if (cnt == 4'd15) wr_stb <= wr;
            end
            if (fall && cnt == 4'd8) sh <= rdata;   // read data, MSB first on the next edges
        end
    end
    reg [767:0] chain;
    always @(posedge clk) if (rst) chain <= 768'd0; else chain <= {chain[766:0], mosi_s[1]};
    assign miso  = sh[7] ^ (&chain);
    assign wdata = sh;
endmodule
`default_nettype wire
