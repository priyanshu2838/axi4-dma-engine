"""cocotb tests for sync_fifo.

Every cycle we:
  1. drive inputs just after the falling edge (well away from the rising edge),
  2. wait for signals to settle (ReadOnly) and see which handshakes will fire,
  3. update a Python reference model (a deque) the same way the RTL will.
Any read must return exactly what the model says: that's the scoreboard.
"""
import random
from collections import deque

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, ReadOnly

DEPTH = 16


class FifoTb:
    def __init__(self, dut):
        self.dut = dut
        self.model = deque()
        self.pushed = 0
        self.popped = 0

    async def reset(self):
        cocotb.start_soon(Clock(self.dut.clk, 10, unit="ns").start())
        self.dut.rst_n.value = 0
        self.dut.s_valid.value = 0
        self.dut.s_data.value = 0
        self.dut.m_ready.value = 0
        await ClockCycles(self.dut.clk, 3)
        await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1

    async def cycle(self, s_valid, s_data, m_ready):
        """Run one clock cycle with the given inputs and check outputs."""
        dut = self.dut
        await FallingEdge(dut.clk)
        dut.s_valid.value = int(s_valid)
        dut.s_data.value = s_data
        dut.m_ready.value = int(m_ready)
        await ReadOnly()

        # Flags must match the model.
        assert int(dut.count.value) == len(self.model), "count mismatch"
        assert int(dut.s_ready.value) == (len(self.model) < DEPTH), "s_ready wrong"
        assert int(dut.m_valid.value) == (len(self.model) > 0), "m_valid wrong"

        push = s_valid and int(dut.s_ready.value)
        pop = m_ready and int(dut.m_valid.value)

        if pop:
            expected = self.model.popleft()
            got = int(dut.m_data.value)
            assert got == expected, f"read {got:#x}, expected {expected:#x}"
            self.popped += 1
        if push:
            self.model.append(s_data)
            self.pushed += 1


@cocotb.test()
async def fill_then_drain(dut):
    """Fill until full, check it refuses more, then drain in order."""
    tb = FifoTb(dut)
    await tb.reset()

    for i in range(DEPTH):
        await tb.cycle(1, 0x100 + i, 0)
    # Full now: this push must be refused.
    await tb.cycle(1, 0xDEAD, 0)
    assert tb.pushed == DEPTH, "FIFO accepted data while full"

    for _ in range(DEPTH):
        await tb.cycle(0, 0, 1)
    # Empty now: nothing must come out.
    await tb.cycle(0, 0, 1)
    assert tb.popped == DEPTH, "FIFO gave data while empty"


@cocotb.test()
async def push_and_pop_same_cycle(dut):
    """Simultaneous push and pop keeps the count constant."""
    tb = FifoTb(dut)
    await tb.reset()
    await tb.cycle(1, 1, 0)
    for i in range(50):
        await tb.cycle(1, 2 + i, 1)
    assert len(tb.model) == 1


@cocotb.test()
async def random_traffic(dut):
    """Random valid/ready on both sides for many cycles."""
    random.seed(1234)
    tb = FifoTb(dut)
    await tb.reset()
    for _ in range(5000):
        await tb.cycle(random.random() < 0.6,
                       random.getrandbits(32),
                       random.random() < 0.5)
    dut._log.info("pushed %d, popped %d", tb.pushed, tb.popped)
    assert tb.pushed > 1000 and tb.popped > 1000, "not enough traffic"
