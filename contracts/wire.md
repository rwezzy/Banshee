# Instrument binary interface v1

This contract is input to Kiro's FPGA, ESP-IDF and host implementations. The small binary fixtures in this directory are independently generated test inputs. Integers are **little-endian** on the UART and USB links. Physical UART transmits the low bit of each byte first. I²S on the microphone side transmits the most significant bit of a sample first.

## Envelope

| Byte offset | Size | Field and rule |
|---:|---:|---|
| 0 | 4 | ASCII BNS1, hex 42 4e 53 31 |
| 4 | 1 | Version = 1 |
| 5 | 1 | Kind listed below |
| 6 | 2 | Unsigned payload length, maximum 2,048 bytes |
| 8 | 4 | Unsigned sequence number, modulo 2³², by stream |
| 12 | 4 | Device session / epoch, unsigned |
| 16 | 8 | Unsigned first audio sample index, or zero for non-audio |
| 24 | 8 | Unsigned ESP monotonic acquisition time, microseconds. Zero means time unknown. |
| 32 | length | Payload |
| 32 + length | 4 | CRC-32/ISO-HDLC of header and payload, low byte first |

Header format for an independent test reader is Python struct `<4sBBHIIQQ`. CRC matches `zlib.crc32(data) & 0xffffffff`; check value for ASCII 123456789 is 0xCBF43926. The CRC covers all 32 header bytes including magic. Validate exact length for the kind before allocating. On a malformed length, unknown v1 kind/version or invalid CRC, advance one byte and rescan for a valid header. Handle arbitrary host read sizes, adjacent packets and magic appearing inside PCM. Bound buffering to a few maximum frames, retain a possible magic suffix and use a partial-frame timeout (e.g. 100 ms). A USB write may be partial; finish the current record or reset the session. Never splice two records.

**0x01 Audio.** Exactly 1,920 payload bytes. Order is A0 B0 C0 D0, A1 B1 C1 D1 … A159 B159 C159 D159. Each word is signed 24-bit two's complement in three bytes; 00 00 80 = −8,388,608, ff ff 7f = +8,388,607, ff ff ff = −1. First block has sequence/index 0/0; index increases by 160 each block, sequence advances even across drops. At FPGA output epoch and us are zero. S3 validates CRC, inserts its current nonzero epoch and marker-derived block-start time, then recalculates CRC. Retain the original raw words; a 16-bit WAV for speech is a separate derived artifact.

**0x02 Range.** Header carries ESP data-ready observation time (end of integration plus polling latency); first-sample index zero. Payload prefix four u8 fields: sensor_id (0=front-view left, 1=right), rows, cols, reserved=0. Support 4×4 and 8×8. Follow with rows×cols zone records in native ST zone-index order, no firmware rotation. Per zone: `<hBB` = signed distance in mm, ULD target_status, number of targets. Configure ULD for one target per zone. Preserve vendor results and invalid codes; host uses status 5 and positive distance with ≥1 target for the first estimator. USB payload sizes 68 or 260. Sequence counters independent per sensor. Associate integration duration, polling interval and zone-index calibration with the session metadata.

**0x03 Health.** Exactly six little-endian u32 cumulative counters since epoch: received_valid_audio, uart_bad_crc, uart_overruns, usb_audio_drops, range_read_errors, marker_errors. Emit at least once per second even when sensors fail. USB sequence gaps independently expose missing FPGA blocks; a final disconnected USB link cannot guarantee delivery of its last counters.

**0x10 Time probe request, host→ESP.** Exactly one u64 nonce, fresh per request. Sequence = request ID, epoch zero allowed only for discovery. All other header time/index fields zero. **0x11 Reply** echoes request sequence and carries `<QQQ` nonce, ESP request-receipt microseconds, ESP reply-enqueue microseconds; uses current epoch. Host records monotonic send and receive times in the same units. Reject reordered, nonmatching or cross-epoch replies; ignore a stale nonce. Repeated probes estimate an affine device→host clock mapping; use half the minimum adjusted round trip as a starting uncertainty, then include measured residuals/asymmetry.

**Reset.** At S3 start or USB stream reopen, hold RUN low, discard partial UART/USB data and reset parser/queues/marker counter. Allocate a fresh nonzero random 32-bit epoch, release RUN, record device identity, firmware build, clock mode and host start time. FPGA timestamps start anew after warm-up. On unexpected FPGA reset, sample index reversal or lost marker count, establish a new epoch. Sequence wrap is legal with a monotone 64-bit sample index. Report missing blocks and abort analyses whose windows span a gap. No actuator messages on this wire.

## Golden fixtures

- `fpga-audio-v1.bin` is one 1,956-byte UART record. A repeats −8,388,608; B repeats +8,388,607; C repeats −1; D counts 0…159. Check first and final frame, byte order, CRC and slot order. This is an electrical test pattern, never a microphone recording.
- `tof-v1.bin` is an 8×8 USB example with increasing distances for testing native zone order. Its first zone has no valid target.
- `tools/check_design.py` independently checks the fixtures, nominal clock division and link budgets. For Kiro's parser inject a dropped byte, a flipped data bit, magic inside a sample stream, a bogus 65,535 length, out-of-order seq and a truncated record followed by two good records. Recovery means delivering both complete good records and reporting the gap.
