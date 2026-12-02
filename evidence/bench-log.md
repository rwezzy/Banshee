# Implementation and bench log

Keep original artifacts from each trial. Use a new row for a failed attempt or retry. Store public recordings only when the people and media involved can be shared. The [reference runs](README.md) are the initial software evidence.

| Stage | Status at handover | Evidence to attach when performed |
|---|---|---|
| Spec and CPU reference | Ran on the development host | [Commands, model outputs and sample inputs](README.md) |
| Kiro T1 RTL simulation | Pending | Actual Kiro session/design decision, RTL commit, tool version, self-check log and labeled waveform |
| T2 board bring-up | Pending | Both board revisions and top/bottom photographs, straps, rail voltages, FPGA timing report, SCK/WS/data capture, channel identity |
| T3 transport | Pending | Firmware IDs, USB device/port, raw pattern capture, ten-minute error counters, fault/reconnect log |
| T4 live acoustics and local models | Pending | Four-channel clip, room and positions, channel levels, angle results including abstention, CPU name and response times |
| T5 stereo and ToF | Pending | Camera ID/mode and capture timing, eye order, checkerboard scale, held-out residuals, zone orientation, depths and validity fractions |
| T6 calibrated association | Pending | Saved extrinsics, clock fit/uncertainty, successful overlay and conflict/occlusion example |
| T7 robot | Pending | Operator, controller identity, preview fault cases, supervised one-step heading measurement, stop test |
| T8 optional FPGA arithmetic | Pending | Host comparison, measured CPU budget, synthesis utilization and timing slack |
| T9 judge build | Pending | Kiro write-up, public test-build URL, signed-out smoke test, demo commit, video and entrant's submission record |

### Copy for each session

| Field | Entry |
|---|---|
| Date, time zone, operator and test ID | |
| Hypothesis, predicted result and acceptance limit | |
| Kiro tool/spec/task and specific contribution | |
| Entrant decision, manual wiring or calibration action | |
| Git commit, toolchain, firmware, model and calibration IDs | |
| Board revision, host/OS, power, mount, scene and stimulus | |
| Data and artifact paths, units and coordinate frame | |
| Measured result, sample count, excluded trials with reasons | |
| Pass/fail, failure mechanism to investigate, next experiment | |
