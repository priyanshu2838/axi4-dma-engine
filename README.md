# AXI4 DMA Engine — RTL Design & Verification

An AXI4 DMA controller written in SystemVerilog that moves memory without the CPU. Separate read and write engines issue bursts on the AR/R and AW/W/B channels, linked by a FIFO. Verified with cocotb and formal checks.

> Status: in progress (started Dec 2026)

## Architecture (planned)

```
          AXI4-Lite (CSRs)
                |
        +---------------+
        |  Control FSM  |<-- descriptor list
        +---------------+
           |         |
   +-----------+  +------------+
   | Read eng. |->|    FIFO    |->| Write eng. |
   | AR / R    |  +------------+  | AW / W / B |
   +-----------+                  +------------+
```

## Layout

| Folder   | Contents                          |
|----------|-----------------------------------|
| `rtl/`   | SystemVerilog design files        |
| `tb/`    | cocotb testbenches                |
| `formal/`| SymbiYosys formal proofs          |
| `docs/`  | Diagrams, waveforms, design notes |

## Tools

Icarus Verilog / Verilator, cocotb, cocotbext-axi, GTKWave, SymbiYosys.

## Running

```bash
cd tb/fifo && make                       # cocotb simulation (waveform: sim_build/*.fst)
cd formal && sby -f sync_fifo.sby        # formal proof + cover
```

## Blocks

| Block | File | Verification |
|---|---|---|
| Synchronous FIFO (valid/ready, first-word fall-through) | `rtl/sync_fifo.sv` | cocotb: fill/drain, simultaneous push/pop, 5000-cycle random traffic with scoreboard. Formal: no overflow/underflow, flag consistency, count tracking (k-induction proof) |
