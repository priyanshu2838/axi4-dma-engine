SIM ?= icarus
TOPLEVEL_LANG = verilog
WAVES ?= 1

VERILOG_SOURCES = $(PWD)/../../rtl/counter.sv
COCOTB_TOPLEVEL = counter
COCOTB_TEST_MODULES = test_counter

include $(shell cocotb-config --makefiles)/Makefile.sim
