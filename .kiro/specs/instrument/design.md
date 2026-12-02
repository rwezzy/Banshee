# Design packet for Kiro

The timebase starts at the Tang's 27 MHz oscillator. A/B and C/D share one pair of timing wires. The two data lines enter one clock domain. Four unmodified sample words and their sample index cross a dedicated 3 Mbaud UART. On the ESP, a block marker allows a timestamp independent of USB scheduling. ToF readings travel through a separate task on a shared addressed bus. The host receives CDC records, opens the ELP through UVC, and joins observations with clock mappings and calibrated transforms.

| Boundary | Governing artifact | What Kiro must demonstrate |
|---|---|---|
| Acquisition logic and constraints | [Timing](../../../hardware/timing.md), [pin table](../../../hardware/wiring.md) | Bit-exact simulation vs independent patterns, synthesis timing report, scope or analyzer capture. |
| FPGA↔ESP↔host | [Wire v1](../../../contracts/wire.md) and its two binary fixtures | Recovery across arbitrary read splits, corrupted lengths, CRC errors, backpressure and cold restarts. |
| Ranging | [Vision and range](../../../docs/vision-fusion.md) | Both addresses in one boot, independent zone motion, valid status propagation and uninterrupted audio. |
| Local providers and history | [Observation contract](../../../contracts/observations.md) | Quiet and fan-on takes, successful retrieval of the exact clip, visible timestamps and CPU latency. |
| Stereo and array geometry | [CAD profile](../../../hardware/bench.json), [acoustic derivation](../../../docs/acoustics.md) | Known left/right/elevation landmark, held-out stereo scale and distinction between a candidate and a confirmed source. |
| Arm | [Orientation procedure](../../../docs/arm.md) | Command suppressed on every invalid input, reviewed dry run, operator's first physical yaw trial. |

Keep FPGA sample capture and UART TX in one internal clock domain. Double-buffer block memory; CDC in this document's USB context means Communications Device Class. The asynchronous RUN control still needs a clock-domain crossing synchronizer. Full-spectrum acoustic processing stays on the CPU. Optional FPGA health statistics have a separate raw-signal-preservation test. Kiro can revise an interface if it updates the diagrams, wire version/fixtures, acceptance tests and migration note together.
