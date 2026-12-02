# Sampling and transport feasibility

A clock edge is a shared voltage transition. Counting edges gives the two lanes a common definition of "sample 17." The instant a USB packet reaches a Windows program can vary by milliseconds. Banshee preserves the original sample number until the program has finished using it.

## The four microphones

Run the Tang logic from the onboard 27 MHz oscillator. One 16 kHz sample frame occupies 62.5 μs. Standard I²S (the chip-to-chip digital audio interface) uses two 32-clock slots per frame. WS selects left (low) or right (high). SD is signed 24-bit, most significant bit first, beginning **one bit clock after the WS transition**. Ignore pad/tri-state clocks; never sign-extend from them. A and C drive the left slots on separate wires. B and D drive the right slots. Capture both data wires on the same rising BCLK event. Drive WS in alignment with the preceding falling edge so it is stable for the specified rising-edge setup/hold. At 3.3 V the specified input-high threshold is 2.31 V and low threshold is 0.825 V. Word-select setup and hold are 0 ns and 20 ns relative to the rising edge. Measure at the farthest mic so wiring delay and ringing are included. The manufacturer's Figure 1 and I²S word diagrams are the simulator timing oracle. [TDK data sheet, Tables 1–3 and stereo timing](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf) · [I²S bus specification](https://www.nxp.com/docs/en/user-manual/UM11732.pdf)

$$f_\mathrm{BCLK}=2(32)(16000)=1.024\ \mathrm{MHz}.$$

A fixed divider of 27 MHz cannot give this exact nominal rate. Use a fractional **clock enable** in the 27 MHz logic: add 2,048,000 each oscillator tick, subtract 27,000,000 and toggle the registered BCLK when the sum crosses that threshold. Use a wide enough sum (26 bits is ample). Both I²S lanes sample on the same internal enable. Every half-cycle lasts 13 or 14 oscillator ticks (481.5 or 518.5 ns). The shortest full period is at least 963 ns. TDK specifies 0.5–3.2 MHz, at least 312 ns period and 50 ns high/low. At nominal 27 MHz, 3,375 oscillator cycles give 256 toggles, two complete sample frames. WS spacing alternates in integer ticks around 62.5 μs. The oscillator's frequency tolerance affects the absolute sample rate equally for all channels. Measure jitter at the farthest mic and drift over at least 60 s. Keep receivers in the oscillator clock domain. Generate an external clock signal on a registered pin; avoid a new internal fabric clock.

After power-up, run **at least 262,144 BCLK cycles** before accepting data (256 ms at this rate). Keep clocks running during a session. Synchronize RUN into clk27 through two flops. Let RUN low clear the block counter, serialization state and pending buffers. On the next run, wait the full warm-up and start on a clean left frame. Use the signed test pattern before trusting a recording. Tie both boards' grounds first.

## Why a 3 Mbaud UART is enough

A UART sends bits in sequence without a separate clock wire. Both ends agree on the symbol rate and the receiver re-synchronizes on each start bit. At 3 Mbaud here a symbol carries one bit. With one start bit, eight data bits and one stop bit (8N1), one data byte consumes ten line bits.

| Quantity | Value |
|---|---:|
| Bytes of raw audio per second | 4 channels × 3 bytes × 16,000 = 192,000 |
| Samples per channel in a block | 160 (10 ms) |
| Framed bytes per block | 32-byte header + 1,920 payload + 4-byte CRC = 1,956 |
| Bytes per second on the FPGA→ESP link | 195,600 |
| UART payload ceiling | 3,000,000 / 10 = 300,000 B/s |
| Time to transmit one block | 6.52 ms in a 10 ms period (65.2% utilization) |
| USB output with two 8 × 8 ToFs at 10 Hz | 195,600 + 20 × 296 = 201,520 B/s before status/sync |
| Double-buffered audio in FPGA | 2 × 1,920 = 3,840 bytes, plus flags/counters |
| Eight full binary audio records on S3 | 15,648 bytes ≈ 80 ms of backlog |

Use nine oscillator cycles per UART bit. Espressif specifies up to 5 Mbaud using its 80 MHz UART clock; select that source, verify the actual divisor, and measure the sustained error/overrun rate on the breadboard. The proposed link is one-way; clocks and capture never wait on the laptop. At the boundary, seal one bank of memory and read it while filling the other. If transmission cannot start on time, drop the entire block, keep the sample/sequence count advancing and mark the gap. RX, processing and USB run separately. Give audio priority and keep a bounded whole-record queue. Drop completed records on overflow with an explicit count. Reserve space to send health counters. Use internal RAM for time-critical buffers; PSRAM is optional. [Espressif UART TRM, UART controller](https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf) · [ESP-IDF UART driver](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/uart.html)

Use the S3 native **USB CDC-ACM** interface, a standard USB class that Windows exposes as a COM port and macOS/Linux as a serial device. Transfer arbitrary binary bytes using bulk endpoints with up to 64 bytes per transaction. At 201.5 kB/s the device needs about 3.15 full 64-byte transfers per millisecond; a driver limited to one transfer/ms will fail. Native full-speed USB has 12 Mbit/s signaling, and scheduling and software reduce its usable rate. Validate ≥250 kB/s with synthetic data and the camera operating before integrating the sensors. The host's serial line-coding setting is independent of the real 3 Mbaud FPGA link. CDC requires a small program to interpret Banshee records; a future USB Audio Class interface could expose a conventional microphone to arbitrary recording apps. No four-channel plug-and-play performance has been assumed. [ESP32-S3 USB device stack](https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_device.html)

## Sound and light sharing one time axis

At the boundary **after** the last frame of each valid 160-frame block, raise MARK for one audio frame, including when a block cannot be transmitted. A dedicated S3 input records its rising edge in microseconds (hardware capture if available, otherwise measured ISR latency). The first sample of the block is nominally 10,000 μs earlier. An analog-to-digital converter and the microphone's filtering delay the reported sound. TDK gives about 1.08 ms of digital filter group delay at 16 kHz. A common delay cancels from a mic-to-mic time difference. Measure the remaining cross-modal offset with a physical event. For a visible clap at 1 m, subtract the approximately 2.9 ms of travel time through air before attributing the rest to electronics. Start the marker counter at the same reset handshake as the FPGA block sequence. If the counter interval, pairing, epoch or CRC fails, invalidate timing until synchronized. Never attach a newer timestamp to an older buffered packet. Keep the GPIO-interrupt work to timestamp and sequence capture.

During warm-up/normal operation, the gateway exchanges host monotonic time probes defined by the [wire contract](../contracts/wire.md). Fit clock offset and drift from repeated low-round-trip samples; save uncertainty. Timestamp both immediately before and after a camera frame read. That brackets delivery, while a flashing target/visible clap measures exposure-to-delivery bias and buffering. An unplug invalidates the mapping. The USB throughput and clock budgets are desk calculations. Board timing closure, measured capture latency and loss under simultaneous USB video remain bench deliverables.
