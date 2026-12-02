# Measuring direction from arrival time

A clap is a changing air pressure. The nearest microphone experiences its wavefront first. One sample at 16 kHz lasts 62.5 μs; at 343 m/s sound travels about 21.4 mm in that time. The whole frame is only a few of those distances across. Fractions of a sample matter.

## Coordinates and sign

Stand facing the **front** of the frame. A is upper left, B upper right, C lower left, D lower right. The CAD x axis runs to your right, y up and z out of the front into the room. In that basis the microphone targets relative to the camera *board midpoint* are A (−47,+32,0), B (+47,+32,0), C (−47,−28,0), D (+47,−28,0), in mm. Their centroid is (0,+2,0). The ToF windows are (−18,+32,0) and (+18,+32,0). The third coordinate is a CAD starting value; housings and soldered boards shift physical inlets and optical centers. [Machine-readable profile](../hardware/bench.json)

The camera looks **out** toward you. In an unmirrored image, x is image right, y down and z forward. With zero tilt the nominal rotation from the front drawing is diag(−1, −1, +1). A is therefore on the **image-right** side. Camera calibration supplies the actual rotation and translation to the **left optical center**. Store unit directions and signed angles with the frame name. The reference CLI assumes zero elevation and uses image-right positive. The live solver must fit elevation as well.

## From geometry to six delays

Let $\mathbf r_i$ be mic position in metres and $\mathbf u$ the unit vector from array centroid toward a far source. Treat a small piece of the spherical wavefront as a plane. Moving the receiver toward the source by $\mathbf r_i\cdot\mathbf u$ shortens the path by that amount. With sound speed $c$,

$$t_i-t_j=-\frac{(\mathbf r_i-\mathbf r_j)\cdot\mathbf u}{c}.$$

Thus the horizontal 94 mm pair can differ by at most 274 μs (4.38 samples); the 60 mm vertical pair by 175 μs (2.80); the 111.5 mm diagonal by 325 μs (5.20). At +30° and zero elevation, A leads B by about **2.19 samples**. A search returning a physically larger delay is following a reflection, periodic tone, noise, or incorrect channel wiring. Use 343 m/s near room temperature; $c\approx331.3+0.606T$ m/s with $T$ in °C if temperature is available. For close sources use the spherical model $(\|\mathbf p-\mathbf r_i\|-\|\mathbf p-\mathbf r_j\|)/c$ and record its limits; direction alone gives no dependable metric range.

For a noisy recording, compare each pair in short overlapping windows. Multiply one channel's frequency spectrum by the complex conjugate of the other. A common timbre cancels from its phase. Cross-spectrum phase at frequency $f$ is approximately $-2\pi f(t_i-t_j)$. Divide by magnitude with a noise floor, rotate by the phase predicted for a trial direction, and add the real parts. This is a frequency-domain form of steered response power with phase transform (SRP-PHAT):

$$S(\mathbf u)=\sum_{i<j}\sum_f w_{ij}(f)\operatorname{Re}\!\left[\frac{X_i(f)X_j(f)^*}{|X_i(f)X_j(f)^*|+\epsilon}\exp\big(2\pi\mathrm{i}f\,\Delta t_{ij}(\mathbf u)\big)\right].$$

The direction with the greatest agreement is the estimated arrival direction. Spectral steering evaluates fractional delays without rounding every pair to an integer. In the live solver weight bins by evidence above the measured room floor. Use a slower adaptive noise estimate outside events so an air conditioner that starts later does not become one endless event. Keep separate thresholds for starting and ending an event. Record how often the system abstains as well as the error when it returns a direction. [GCC background, Knapp and Carter](https://doi.org/10.1109/TASSP.1976.1162830)

**Identifiability.** A planar array observes the two in-plane components. Reflecting a source through that plane preserves all six predicted delays. The forward-camera experiment chooses the forward hemisphere and labels this assumption. If rear sounds are possible, report the mirrored possibility and withhold robot orientation unless the operator verifies the forward source. A single pure tone repeats phase every cycle. Across the 94 mm pair, half-wavelength spacing occurs around 1.82 kHz (about 1.54 kHz diagonally). A wider frequency band can help a broad click, but a high narrow tone alone provides poor evidence. Use spectral bandwidth, cross-pair agreement, peak separation and stability, and keep the raw waveform even when direction is unknown. A software-selected frontal point on a flat array cannot prove a source is in front.

**Audio for labels and speech.** Use all four raw channels for timing. Select one nonclipped, connected channel per event for the mono file. Convert signed 24-bit to normalized float by dividing by 8,388,608. For the 16-bit reference WAV, round, clip to the integer limits and log any gain. A straight average before aligning arrival times can cancel frequency bands. A delay-and-sum speech enhancement is a later A/B trial against that single channel. Measure transcript word error and missed quiet speech with the same playback levels; keep separate file paths for enhanced and raw evidence.

The CLI in this commit is an offline **horizontal reference**. It chooses the strongest window, evaluates candidate azimuths and can return null on insufficient agreement. It lacks the calibrated 3D/live tracker, multiple-event handling and measured room noise model. The independent signed-delay and dead-channel tests protect its role as Kiro's oracle.
