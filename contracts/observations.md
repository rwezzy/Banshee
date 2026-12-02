# Host interface contract

Kiro implements these types in the host and tests replay/live inputs against the same consumer interfaces. Persist the original session record alongside derived files. Internal lengths are metres, time is seconds or the explicitly tagged integer clock unit, and angles are radians except fields explicitly ending in `_deg`. Use relative paths within a session directory.

| Record | Required payload | Invariants |
|---|---|---|
| Session | UUID, schema version, build IDs, USB device identity, epoch, array/channel profile, calibration IDs, model IDs, clock fit/uncertainty, actual camera mode | Start a new session segment when epoch, frame format or calibration changes. |
| AudioBlock | epoch, FPGA seq, first_sample, sample_rate_hz=16000, layout=A/B/C/D, signed frames[160,4], esp_start_us or null, flags | Same index across channels refers to the same sampling instant. A gap is an explicit event. |
| StereoPair | pair ID, native and working sizes, left/right images, host delivery bracket, estimated exposure time, uncertainty, calibration ID | Both eyes from the same UVC frame. Flips, image crops and intrinsic parameters describe the same pixel grid. |
| RangeGrid | sensor ID, native zone order, 4×4 or 8×8, axial depth mm, target status/count, host time/uncertainty, pose ID | Invalid depth carries a mask; no substitution of zero distance for unknown. |
| Bearing | event ID, unit direction & frame, az/el and spreads, coherence, competing peak, bandwidth, time interval and quality flags | Include half-space assumption, absent direction and alternatives. Angle sign determined by calibration. |
| SurfaceCandidate | frame/pair ID, rectified image region, point in left-camera metres or null, depth sources, uncertainty, residual, age | Bearing alone cannot produce a point. A visible patch and a sound are associated observations. |
| AudioInterpretation | event ID, clip hash, mono channel, gain, model/version, transcript incl. empty, timestamped label candidates | Results may arrive independently; clip stays attached to its original event. |
| OrientationProposal | session ID, event ID, observation timestamp, transform ID, yaw/pitch, expiry time, quality or rejection reason | The command consumer is opt-in and checks freshness itself. Replay and synthetic inputs never command hardware. |

A minimum event file might look like this after an audio-only physical test (illustrative values):

```json
{
  "schema": 1,
  "session": "example",
  "id": 17,
  "source": "live-array",
  "audio": {"epoch": 11, "first_sample": 64000, "last_sample_exclusive": 73600,
            "channel_for_speech": "A", "raw_wav": "audio/17.wav", "gaps": 0},
  "bearing": {"frame": "left_rectified", "azimuth_deg": 24, "hemisphere": "forward_assumed"},
  "surface": null,
  "transcript": null,
  "labels": [],
  "arm": {"state": "preview", "reason": "no camera-to-base calibration"}
}
```

Use event UUIDs or session-scoped IDs and atomic writes for evidence manifests. Keep the original acquisition timestamps on retries. Save selected mono audio separately from the raw 4-channel recording. A silent transcript is distinct from a model that has not run. On replay, persist the source file and synthetic/physical provenance; UI displays the correct source. Kiro's local viewer should let a judge click an event, listen and inspect the timestamps and evidence behind its overlay.

## Provider integration

The two working, file-based CPU providers in `banshee/local_audio.py` accept one chosen 16 kHz mono signal. The CLI reads a PCM16 WAV. For live 24-bit PCM, make a derived mono copy with documented gain and clipping policy. Keep at least 0.5 s of pre-roll and 0.3 s tail around triggered speech. Buffer contiguous sound windows; start with 1–2 s plus context for classification. YAMNet's MediaPipe asset reports top categories for successive analysis windows. Scores are model outputs; compare them with held-out labels and background before turning them into alerts. Vosk recognizes English speech and yields text including empty text; a name or speaker identity requires separate evidence. Neither model requires a user account or a network request at inference time.

The CLI reloads models per invocation. The live integration should load them once per provider worker, queue only bounded clips, track latency from capture to UI, and update results by event ID. Keep model failures separate from sensor failures. Model downloads and licenses are in [provenance](../PROVENANCE.md). Use [the two sample clips](../examples) and a fresh operator-recorded voice/room session with permission for validation.
