"""Smoke test: proves Icarus + cocotb + waveforms all work together."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ClockCycles


@cocotb.test()
async def counts_when_enabled(dut):
    # Start a 100 MHz clock (10 ns period) running in the background.
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # Hold reset for 2 cycles.
    dut.rst_n.value = 0
    dut.en.value = 0
    await ClockCycles(dut.clk, 2)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    assert int(dut.count.value) == 0, "count should be 0 after reset"

    # Enable for 10 cycles -> count should reach 10.
    dut.en.value = 1
    await ClockCycles(dut.clk, 10)
    dut.en.value = 0
    await RisingEdge(dut.clk)
    assert int(dut.count.value) == 10, f"expected 10, got {int(dut.count.value)}"

    # Disabled: value must hold.
    await ClockCycles(dut.clk, 5)
    assert int(dut.count.value) == 10, "count changed while disabled"
