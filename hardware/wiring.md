# Wiring the bench instrument

Use the printed front view to label A, B, C and D **before** soldering headers. Two microphones change a shared data wire at different times. Their L/R solder straps select their time slot. All four share the clock. Four independent USB microphones would have four free-running sampling clocks. Even a small difference in clock speed would eventually look like a change in sound direction.

![Printed positions](../mechanical/placement.png)

## Pin-to-pin diagram

```text
    Tang USB power + programmer                 S3 native USB-OTG ↔ computer
    Tang 3V3 (J6-24) ───┬── VDD of A,B,C,D      S3 development board, own USB power
                          └── 100 nF at each VDD to its local GND *
    Tang GND (J6-23) ─────── mic ground ─────── S3 GND ───── ToF module grounds
    J5-5  / pad 25 BCLK ────────────────────→ SCK of A,B,C,D
    J5-6  / pad 26 WS   ────────────────────→ WS  of A,B,C,D
    J5-7  / pad 27 SD0  ←── SD of A ─┬─ SD of B
                                      └─ 100 kΩ to GND *
    J5-8  / pad 28 SD1  ←── SD of C ─┬─ SD of D
                                      └─ 100 kΩ to GND *
    L/R of A,C → GND                         L/R of B,D → Tang 3V3
    J5-9  / pad 29 TX   ────────────────────→ S3 GPIO16 / UART1 RX
    J5-10 / pad 30 MARK ────────────────────→ S3 GPIO15 / rising-edge input
    J5-11 / pad 33 RUN  ←──────────────────── S3 GPIO17 / output
                        └─ 10 kΩ to GND (holds acquisition stopped at reset)

                      verified 3.3 V breakout-side logic rail
                         │                 │
                    SDA pull-up *     SCL pull-up *
                         │                 │
    S3 GPIO8  SDA  ↔─────┴──── both SDA    │
    S3 GPIO9  SCL  ───────────────────────┴──── both SCL
    S3 GPIO4  OD   ───────────────────────────── left  LPn, local pull-up *
    S3 GPIO5  OD   ───────────────────────────── right LPn, local pull-up *
    confirmed breakout VIN supply ────────────── both VIN; ground as above
    ELP camera USB ───────────────────────────── computer USB (video)
    Lite 6 Ethernet ── Cat 5e/6 ── laptop LAN or USB–Ethernet adapter
    Lite 6 uses its supplied power unit. Its I/O supplies no bench power.
```

An asterisk marks a component often already fitted. Check the **breakout schematic or unpowered continuity/resistance** before adding a duplicate. OD means open drain: the driver pulls low or releases the wire, and a resistor brings the released wire up to its local rail. The wires between Tang and S3 carry signals plus a shared ground. Keep the two development boards' regulator outputs and 5 V USB rails separate. Power both before enabling cross-board outputs to avoid current through an unpowered input. Both USB cables must carry data. Use the S3 UART/bridge port for flashing/debugging if convenient and the native OTG port for the instrument. Logs belong on the debug interface.

## Pin assignment for Kiro

Sipeed schematic **3672**, QN88P package. J5-5 means **position 5 of connector J5**. The number 25 is the FPGA package location for the Gowin constraint file. Locate pin 1 on the matching board drawing before counting. All seven selected J5 nets are in the schematic's 3.3 V I/O bank. Set the user ports to LVCMOS33. The 27 MHz oscillator enters package pin 52. Use its documented board constraints. J5-11 also routes to the optional RGB LCD connector: leave that peripheral disconnected. Leave JTAG, boot flash, SD and the 1.8 V bank alone. Check the actual revision before programming. [Sipeed schematic, sheets 2–3](https://dl.sipeed.com/fileList/TANG/Nano%209K/2_Schematic/Tang_Nano_9k_3672_Schematic.pdf) · [board reference](https://wiki.sipeed.com/hardware/en/tang/Tang-Nano-9K/Nano-9K.html)

| Port | External pin | Direction at FPGA | Driver / load |
|---|---|---|---|
| clk27 | package 52, onboard | in | 27 MHz oscillator |
| bclk, ws | 25, 26 | out | four INMP441s, short shared routes |
| sd_ab, sd_cd | 27, 28 | in | A/B and C/D respectively |
| link_tx | 29 | out | ESP32-S3 UART1 RX via GPIO matrix |
| block_mark | 30 | out | S3 GPIO15, single rising edge per 160 valid sample frames |
| run | 33 | in | S3 GPIO17, synchronized to clk27 by two flip-flops |

ESP GPIO numbers are **silkscreen numbers**, not header slot numbers. The HiLetgo N16R8 drawing exposes GPIO4, 5, 8, 9, 15, 16, 17. USB D−/D+ are GPIO19/20 and run to the native port. Leave the onboard USB circuitry, strapping pins and flash/PSRAM pins to the board. No spare clock generator, analog microphone amplifier or external audio converter is needed. [HiLetgo board drawing](https://manuals.plus/asin/B0CDWXWXCG.pdf#page=3) · [Espressif USB pin assignment](https://docs.espressif.com/projects/esp-idf/en/v5.1.2/esp32s3/api-reference/peripherals/usb_device.html)

## Parts and power checks

- **Four active INMP441 breakouts plus one unconnected spare.** A diaphragm changes capacitance as air pressure varies. The chip biases, amplifies, filters and digitizes that signal internally. AITRIP header labels are VDD, GND, SCK, WS, SD and L/R. Verify CHIPEN is already tied high on the breakout and that its L/R strap can be set independently. Avoid shorting an onboard hard strap to the opposite rail. The part is specified at 1.8–3.3 V. Budget up to 2.5 mA each at 3.3 V under the specified operating conditions. Fit one effective 100 kΩ pull-down per data bus and 100 nF close to each chip. A capacitor supplies fast local charge as the chip switches, where long breadboard wires have appreciable inductance. [TDK INMP441 electrical and timing tables and stereo circuit](https://product.tdk.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)
- **Two ACEIRMC VL53L5CX boards.** ST specifies analog rail choices of 2.8 or 3.3 V and I/O rail choices of 1.8, 2.8 or 3.3 V. A seller's VIN pin may feed a regulator. Identify its supported VIN, **host-side SDA/SCL and LPn levels**, regulators, pull-ups and level shifters on your revision before hookup. Use a 3.3 V-compatible host side or appropriate bidirectional I²C level shifter with pull-ups to each domain. Use open-drain LPn with a module-domain pull-up; ensure every S3 input or bidirectional connection meets its documented high/low limits. INT can remain unused for polling. LPn controls communication; address retention across a true power reset is a separate issue. [ST datasheet](https://www.st.com/resource/en/datasheet/vl53l5cx.pdf) · [driver manual UM2884](https://www.st.com.cn/resource/en/user_manual/dm00797144-a-guide-to-using-the-vl53l5cx-multizone-timeofflight-ranging-sensor-with-wide-field-of-view-ultra-lite-driver-uld-stmicroelectronics.pdf)
- At 3.3 V on both rails ST gives about **313 mW typical per continuously ranging die**, or roughly 95 mA each. Table 14 also gives rail maxima and a peak allowance. Budget up to approximately **150 mA per die** for those tabulated rail maxima plus peaks, then add breakout losses and controller consumption. Verify regulator current, thermal margin, USB source and measured rail droop under simultaneous ranging. Use a separate regulated sensor supply with common ground if the ESP board rail cannot support this. Bring up one range board before loading both. Keep sensor analog supply decoupling per ST/module drawing. Leave Wi‑Fi/Bluetooth disabled for the prototype.
- **I²C pull-ups.** ST's bare-chip example uses 2.2 kΩ to IOVDD on SDA/SCL. Two boards with 4.7 kΩ each in parallel give 2.35 kΩ. At 3.3 V that draws about 1.4 mA when held low. Rise time is roughly 0.847 × R × C: at 100 pF that pair rises in ~199 ns (400 kHz Fast-mode limit 300 ns). With long wires or excessive parallel pull-ups check both low-level sink current and rise time. Keep a short bus over ground. Common-ground jumpers, a breadboard, the two USB data cables and an Ethernet cable/adapter complete the bench. [I²C specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf)
- Breakout fit and pin loading change when the jumper housings are attached. Keep wires off the sound holes and optical covers. Route the two SD returns separately alongside ground. If the far-end SCK rings, shorten wiring first and examine a small series resistor (typically 22–47 Ω) **at the driving pin** using a scope. This is a signal-integrity adjustment, not a gain control.

## Mount and alignment

Keep the sensors on the upright and the controllers on its 6 mm raised saddles. The 80 × 16.5 mm ELP board carries both lenses. The Tang is 70 × 26 mm and the HiLetgo drawing for B0CDWXWXCG gives 57 × 28 mm. Short printed screws grip sensor board edges; long ones hold the controllers. The fifth mic is a spare. Print the included fit station first if the header or solder joint occupies a clamp location. The optional breadboard has a separate cradle. Leave the frame fixed on the desk for the first arm experiment; a wrist-mounted assembly would require different transforms and cable management. [Assembly and STL files](../mechanical/Build.md) · [ELP specifications](https://www.elpcctv.com/elp-13mp-960p-usb20-dual-lens-usb-camera-module-synchronized-stereo-camera-for-3d-depth-detection-p-126.html) · [Sipeed dimensions](https://dl.sipeed.com/TANG/Nano%209K/1_Specification/Sipeed_Tang_nano_9K_Datasheet_ENV1.0.pdf)

None of these steps assumes personal calipers or an oscilloscope. The CAD target locations are sufficient for synthesis, simulation and first alignment. A printed target of checked scale and a tape measure are sufficient for camera scale. For electrical acceptance, borrow a meter, a scope or a logic analyzer at the lab. A four-channel FPGA loopback test can expose data-order errors before the loan, but cannot measure the voltage on an unknown breakout.
