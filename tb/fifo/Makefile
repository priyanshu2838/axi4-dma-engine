SIM ?= icarus
TOPLEVEL_LANG = verilog
WAVES ?= 1

VERILOG_SOURCES = $(PWD)/../../rtl/sync_fifo.sv
COCOTB_TOPLEVEL = sync_fifo
COCOTB_TEST_MODULES = test_fifo
COMPILE_ARGS += -g2012

include $(shell cocotb-config --makefiles)/Makefile.sim
