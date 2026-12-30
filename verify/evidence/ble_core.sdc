# ble_core timing (third review 12-14, P0-E): 16 MHz reference and the DCO/8 Gray counter.
# fdiv8 at the top of the DCO search range: 2.9 GHz / 8 = 362.5 MHz (2.759 ns).
create_clock -name clk   -period 62.5  [get_ports clk]
create_clock -name fdiv8 -period 2.759 [get_ports fdiv8]
set_clock_groups -asynchronous -group {clk} -group {fdiv8}
# setup: jitter + margin.  hold: 0.15 ns (fourth review 12-15: OCV, skew and supply drop; ds2/ds3 used 0.05 ns).
# In run 'ds' a 0.25 ns hold margin let the resizer fix hold with dlygate4sd3 (0.74 ns each at SS), which broke the
# Gray-counter setup (-0.44 ns); that cell is now excluded (config EXTRA_EXCLUDED_CELLS), the faster ones stay.
# Runs: ds5 = this file (35 hold buffers, utilisation 81 %, hold slack +0.057 ns beyond the 0.15 ns); ds4 = 0.20 ns
# (168 hold buffers, 87 %, setup +0.59 ns).
set_clock_uncertainty -setup 0.25 [all_clocks]
set_clock_uncertainty -hold 0.15 [all_clocks]
set_clock_transition 0.15 [all_clocks]
set_driving_cell -lib_cell sg13cmos5l_buf_4 -pin X [all_inputs]
set_load 0.006 [all_outputs]
# pins are asynchronous and synchronised inside (SPI, trigger, wireless, reset)
set_false_path -from [get_ports {rst_n spi_sclk spi_csn spi_mosi trig_a wireless_a pcfg_a*}]
# analog controls are quasi-static or sampled by the analog side on clk
set_output_delay 20 -clock clk [all_outputs]
