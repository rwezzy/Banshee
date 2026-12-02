# From air pressure to a candidate surface

Banshee is a local instrument for examining **where a sound may have come from**. A person rings a bell or speaks. Four synchronized pressure samples provide a direction. Two camera views and two small distance arrays test which visible surface is consistent with that direction. A transcript and a sound class describe the recorded event. Each result carries its own time, source and quality. Missing distance stays missing. A quiet object can remain visible after the sound has ended.

```mermaid
flowchart LR
  M["4 digital microphones"] -->|2 data wires + common clocks| F["Tang Nano 9K"]
  F -->|UART audio + block marker| E["ESP32-S3"]
  T["2 multizone sensors"] <-->|shared I²C| E
  E -->|native USB CDC| H["Host acquisition + clock mapping"]
  C["ELP dual camera"] -->|one UVC paired frame| V["Rectification, disparity, candidate surfaces"]
  H --> D["Acoustic direction + quality"]
  H --> L["One clean channel: Vosk and YAMNet"]
  D --> U["Time-aligned observations and overlay"]
  V --> U
  H -->|ToF grids| U
  L --> U
  U --> A["Operator-gated orientation preview"]
  A -. optional Ethernet .-> R["Lite 6"]
```

| Component | Owns | Boundary and reason |
|---|---|---|
| Tang Nano 9K | One clock domain, I²S timing, two input lanes sampled on the same edge, signed channel order, sample index, block storage, transmit timing | A PC arrival timestamp cannot recover relative phase lost during unsynchronized acquisition. |
| ESP32-S3 N16R8 | UART receiver, validation, device epoch, block timing, range-sensor power-up/addressing/reads, native USB and bounded queues | Separate interrupt capture from slower range reads and USB writes; fixed buffers prevent an optical timeout from stopping audio. |
| Host on Pavilion or another computer | USB serial adapter in software, UVC camera, local files, direction estimation, audio models, stereo, association, overlays, saved evidence and history | Select devices by identity/capabilities and user choice; COM numbers, camera indices and laptop models vary. Windows/macOS/Linux need independent smoke tests. |
| Lite 6 | Manufacturer joint control over Ethernet | A separate arm process consumes time-limited orientation proposals. The instrument works with that process disconnected. |
| Human | Wiring, board revisions, calibration, emergency stop, ground truth, judging footage | CAD dimensions and synthetic tests cannot establish real-world accuracy. |

## Three independent timelines

Four mic channels share **sampling time**. That property survives any buffering because the FPGA counts consecutive frames. Stereo pictures share a camera exposure timing relationship; the ELP arrives independently over USB. Each ToF device integrates light over its own exposure. A common host arrival order does not align these instruments. Map ESP microseconds onto host monotonic time, timestamp both ends of camera reads, verify physical alignment using a visible clap/flash, and propagate uncertainty. See the [wire contract](../contracts/wire.md) and [vision and fusion procedure](vision-fusion.md).

## Preserve the application features

| Capability | New path and proof |
|---|---|
| Direction | Six pair delays → directional agreement over forward rays → peak, competing peak and angular spread. Reference CLI estimates horizontal bearings. Kiro implements the calibrated live map and abstention. |
| Environmental recognition | Local YAMNet per-window candidates from the same evidence clip. Permit unknown, multiple or weak classes. Validate held-out takes of knocks, rings, claps and background before enabling a watched-sound alert. |
| Captions | Vosk small English on one healthy channel, selected once per event. Keep pre-roll so the first word survives. A provider worker can finish after an event ends and update it by ID. |
| Depth, visible objects, overlay | ELP stereo supplies metric depth after calibration; ToF gives independent coarse patches. Report the point and visible region with uncertainty. A detected object or a matching sound label alone establishes no causal identity. |
| History/replay | Kiro stores raw four-channel evidence or lossless equivalent, a derived mono WAV, timestamps, snapshot and derived records. Search text, labels and times locally; return recorded facts including missing data. |
| Robot | Render requested yaw/pitch and gating cause first. Use a base-calibrated transform and operator approval for a short orientation-only test. Firmware/software does not authorize a reach or pickup. |

## Where FPGA computation earns its place

Implement acquisition first. At 16 kHz one FPGA cycle is 37 ns and a sample period contains about 1,688 cycles. A cheap optional branch can calculate a peak, a clipping count and window energy for each channel *in parallel with* the lossless capture. For 160 signed 24-bit samples, use a widened absolute value for −2²³, at least 47 bits for one signed square when held unsigned, and 55 bits for a sum. A shared DSP multiplier can service 64,000 squares/s at 27 MHz. Compare its output bit-for-bit with host integers. A saturating high-pass or DC-removal stage can be auditioned on a separate stream. Preserve the raw stream for localization, captions and repeatable experiments.

The longest pair has only about 5.2 samples of travel time. Six short direct cross-correlations with 13 trial lags would cost roughly 1.25 million multiply-accumulates/s for one sliding contribution per lag per frame. That fits an arithmetic scheduling budget, but direct correlation can be biased by loud tones and reflections, and a full frequency-domain whitened spatial search needs more storage and scaling decisions. A measured host bottleneck, an identical recorded-data comparison, synthesis resource usage and unchanged bearing error are prerequisites for moving that stage. For Friday keep PHAT, models, stereo and fusion on the host. [Device resources](https://wiki.sipeed.com/hardware/en/tang/Tang-Nano-9K/Nano-9K.html)
