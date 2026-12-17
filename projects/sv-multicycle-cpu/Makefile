test:
	iverilog -g2012 -I rtl -o tb_top.vvp tb/tb_top.sv && vvp -n tb_top.vvp

control:
	iverilog -g2012 -I rtl -o tb_control.vvp tb/tb_control.sv && vvp -n tb_control.vvp

clean:
	rm -f *.vvp *.vcd

.PHONY: test control clean
