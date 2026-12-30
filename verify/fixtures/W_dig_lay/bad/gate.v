// W_dig_lay bad fixture: dummy 1-inverter gate netlist with P0 ble_core ports (fails gate_level & LVS).
module ble_core (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        spi_sclk,
    input  wire        spi_csn,
    input  wire        spi_mosi,
    output wire        spi_miso,
    input  wire        trig_a,
    input  wire        wireless_a,
    input  wire [8:0]  pcfg_a,
    output wire        lock_o,
    output wire        tx_o,
    input  wire        fdiv8,
    output wire        dco_en,
    output wire [5:0]  coarse,
    output wire [8:0]  fine,
    output wire [4:0]  mod_code,
    output wire        bias_sh,
    output wire [14:0] fine_th,
    output wire [21:0] mod_th,
    output wire        pa_en,
    output wire [4:0]  pa_dac,
    output wire        tap_en,
    output wire        mon_en
);
    sg13cmos5l_inv_1 u_dummy (.A(clk), .Y(spi_miso));
    assign lock_o = 1'b0;
    assign tx_o = 1'b0;
    assign dco_en = 1'b0;
    assign coarse = 6'd0;
    assign fine = 9'd0;
    assign mod_code = 5'd0;
    assign bias_sh = 1'b0;
    assign fine_th = 15'd0;
    assign mod_th = 22'd0;
    assign pa_en = 1'b0;
    assign pa_dac = 5'd0;
    assign tap_en = 1'b0;
    assign mon_en = 1'b0;
endmodule
