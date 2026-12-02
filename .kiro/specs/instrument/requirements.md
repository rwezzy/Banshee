# Instrument requirements

The operator wants to inspect a room event, read or replay its sound, and see the physical evidence for a direction and possible visible surface. A judge without the custom boards needs a repeatable recorded session. Use the following as testable requirements; hardware targets are proposed, pending bench evidence.

| ID | Trigger and required observable behavior |
|---|---|
| R1 Sampling | While RUN is high and warm-up complete, the FPGA shall acquire A/B/C/D in the documented slots on one timebase at nominal 16 kHz and retain signed 24-bit words. |
| R2 Transport | When a complete block arrives, the gateway shall validate framing and attach an epoch and acquisition timestamp. On corruption, reset or backpressure the host shall expose the discontinuity and recover without inventing samples. |
| R3 Range | On cold power-up, the gateway shall address both identical range sensors separately, retain per-zone validity and identity, and keep audio running during unavailable or slow range reads. |
| R4 Vision | For a paired UVC image the host shall verify the mode and eye order, rectify from a versioned calibration and publish only supported metric depths with uncertainty/mask. |
| R5 Acoustic evidence | For a sufficiently broad, coherent event the host shall estimate direction/spread and report ambiguity, clipping, dropout or insufficient bandwidth when present. |
| R6 Interpretation | For each usable event clip the host shall run local CPU sound classification and optional English transcription, associate results to the correct event, and preserve replayable evidence. |
| R7 Association | Given compatible observations in time and coordinates, the host shall show an acoustic overlay and a visible 3D candidate. With stale/conflicting evidence it shall display the individual observations and withhold that candidate. |
| R8 Orientation | When the operator enables a commissioned, calibrated arm, the controller may orient toward fresh live evidence within approved limits. Replay, ambiguity and disconnection shall never initiate motion. |
| R9 Review | A fresh clone shall run the synthetic reference; Kiro shall add a repeatable replay of an operator-recorded session. Every demonstration identifies its source, calibration and test conditions. |

See [bench acceptance and fallback](../../../docs/bench-plan.md) for the measurements that close each requirement.
