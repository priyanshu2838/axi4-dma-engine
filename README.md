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

## Roadmap

- [ ] Week 0 — Toolchain setup, counter + cocotb smoke test
- [ ] Week 1 — Synchronous FIFO + formal checks
- [ ] Week 2 — AXI4-Lite control/status registers
- [ ] Week 3 — Read engine (AR/R) with FSM
- [ ] Week 4 — Write engine (AW/W/B)
- [ ] Week 5 — Pipelined burst splitter (4KB boundary) + descriptor list
- [ ] Week 6 — Constrained-random verification, stalls, error responses, scoreboard
