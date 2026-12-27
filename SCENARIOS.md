# EchoLab Airborne · 20 worked cases

For each problem, make a prediction before looking at the changed conditions. In the app select Scenarios, choose the named lesson, then use Try the change. Record evidence from both settings.

## Hover over a landing pad

### What is happening?

A helicopter hovers over a landing pad. A raised light is 4 m below the radar and the pavement is 40 cm farther away. The receiver hears two echoes only 2.67 ns apart. You need the nearer distance even though neither surface is moving.

### Why is the measurement difficult?

Both reflectors give zero Doppler. A steady tone adds their voltages at one frequency. Two reflections can therefore look like one stationary object. Increasing power only makes that mixture louder.

### How the technique helps

FMCW continually changes the transmitted frequency. Mixing an echo with the current ramp turns its delay into a beat tone. The extra trip to the pavement gives a second beat. Frequency analysis can separate the tones if the ramp spans enough bandwidth.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

At 600 MHz the nominal range cell is 25 cm. On the upper plot look for two maxima around 4.0 and 4.4 m. The lower CW plot is in speed units, so its peak at zero cannot tell you where the pavement is. At 150 MHz a cell spans 1 m and the peaks merge.

> A  ΔR 0.25 m, R 4.00 m, up 16.000 kHz    •    B  no delay, v 0 m/s, Δv 0.039

### Predict the result

At one quarter of the bandwidth, will the light still be distinguishable?

- Bandwidth · MHz   600 → 150

### Compare the evidence

> A  ΔR 1 m, R 4.00 m, up 4.000 kHz    •    B  no delay, v 0 m/s, Δv 0.039

At 150 MHz, one nominal cell covers 1 m. The 40 cm gap now occupies only 40% of that cell. Follow the combined curve near 4.2 m. Two physical objects can generate one apparent obstacle. Restoring bandwidth steepens the frequency ramp and separates the beat tones.

### What could still go wrong?

The two returns have equal strength here. A large pavement return, multipath or transmitter leakage can hide the light even when the nominal cells are narrow enough.

### Investigate

Restore 600 MHz and reduce separation until the dip vanishes. Explain why a lower noise floor alone would not fix the merged peaks.

## Air-to-air closure

### What is happening?

A military radar aircraft and a second aircraft fly nearly parallel. The gap closes at 28 m/s. The crew wants relative speed along the sight line, independent of either aircraft’s individual airspeed.

### Why is the measurement difficult?

At 24 GHz the wavelength is 12.5 mm. The motion produces 4,480 cycles of round-trip phase per second. If a pulsed receiver samples phase too slowly, a closing aircraft can appear to recede.

### How the technique helps

A CW receiver mixes the echo with its own tone and measures the rotation rate of the complex beat. The pulsed alternative samples only at pulse starts. At 10 kHz both give the correct sign here. A lower PRF makes the distinction visible.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

The vertical marker is the true speed. With PRF at 5 kHz the pulse train can represent only ±15.625 m/s. Its peak wraps to −3.25 m/s. CW stays at +28 m/s because this model assumes a sufficiently fast continuous receiver.

> A  no delay, v 28 m/s, Δv 0.12    •    B  ΔR 300 m, R 80.00 m, v 28 m/s, Δv 0.12    •    Spread 0 m/s

### Predict the result

If the PRF is halved, which speed estimate changes sign?

- PRF · kHz   10 → 5

### Compare the evidence

> A  no delay, v 28 m/s, Δv 0.12    •    B  ΔR 300 m, R 80.00 m, v -3.25 m/s, Δv 0.12    •    Spread 0 m/s

The lower peak moved to −3.25 m/s. With a 5 kHz PRF the phase samples repeat every 31.25 m/s of radial speed. Subtract that period from +28. The CW channel keeps measuring the continuous rotation, so its peak stays beside the truth marker.

### What could still go wrong?

CW trades away range labeling. Two aircraft at the same radial speed overlap. At an angle the instrument measures only the line-of-sight component.

### Investigate

Find the PRF at which the indicated sign changes. Use the radial-motion lab to explain a second source of speed error.

## Weather volume

### What is happening?

A motion-compensated airborne weather radar observes rain 12 km away. Drops within the illuminated volume have a distribution of velocities. A second volume is 150 m farther down the same ray.

### Why is the measurement difficult?

A pure tone collects motion along the entire beam. Even a clear velocity peak does not say which rain volume moved. Timed pulses provide location, but a late return can be assigned to the next pulse.

### How the technique helps

A chirp tags the transmitted interval. Correlation compresses each returned burst into a delay peak. Group samples from the same range gate over many pulses and use their phase evolution to estimate radial motion.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

The two ideal markers represent the centres of rain volumes. At 2 MHz the nominal resolution is 75 m. Raising PRF from 10 to 15 kHz shrinks the unambiguous interval to 10 km. The nearer volume now appears at 2 km. Switch to Speed to see the effect of velocity spread.

> A  ΔR 75 m, R 12000.00 m, v 12 m/s, Δv 1    •    B  no delay, v 12 m/s, Δv 1

### Predict the result

Will more frequent pulses place the rain closer or farther on the range display?

- PRF · kHz   10 → 15

### Compare the evidence

> A  ΔR 75 m, R 2000.00 m, v 12 m/s, Δv 1    •    B  no delay, v 12 m/s, Δv 1

At 15 kHz the interval lasts 66.7 µs. The 12 km echo needs 80 µs. Only the last 13.3 µs are counted, which maps to 2 km. A shorter wait between pulses changed the assigned range even though the weather did not move.

### What could still go wrong?

Weather fills many cells. The pair model isolates geometry. In Weather spectrum the droplets have separate velocities and the spectrum has measurable width.

### Investigate

Recover the true range, then vary speed spread in Speed view. Explain why one narrow peak is a poor model of a turbulent volume.

## Airborne traffic picture

### What is happening?

From a third aircraft, two aircraft nearly share a bearing at 9 km. They are separated by 80 m along the beam and have similar closing speeds. Their echoes arrive about 0.53 µs apart.

### Why is the measurement difficult?

Both echoes fit inside a 2 µs rectangular pulse. After correlation its broad response obscures their separation. Similar velocity also removes the option of distinguishing them by Doppler alone.

### How the technique helps

A linear chirp assigns different frequencies to successive parts of a long pulse. A matched filter lines up all those parts only at the correct delay. At the wrong delay their phases cancel, producing a narrower peak.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

Look for two centres at 9,000 and 9,080 m. The 6 MHz chirp has a 25 m nominal width. The rectangular pulse spans 300 m. Lowering chirp bandwidth to 1 MHz increases its width to 150 m even though the pulse duration stays fixed.

> A  ΔR 25 m, R 9000.00 m, v 65 m/s, Δv 1    •    B  ΔR 300 m, R 9000.00 m, v 65 m/s, Δv 1

### Predict the result

What will happen to the dip between chirp peaks at 1 MHz?

- Bandwidth · MHz   6 → 1

### Compare the evidence

> A  ΔR 150 m, R 9000.00 m, v 65 m/s, Δv 1    •    B  ΔR 300 m, R 9000.00 m, v 65 m/s, Δv 1

The upper peaks now overlap. A 1 MHz sweep gives about 150 m of resolution, wider than the 80 m gap. Increasing bandwidth makes delayed chirps disagree in phase more quickly and narrows the matched response. Compare with the fixed lower pulse.

### What could still go wrong?

The curves are ideal envelopes. A strong return can mask a weak neighbour through sidelobes. Being able to separate two ranges does not guarantee accurate track association.

### Investigate

Recover the dip. Switch to Speed. Explain why equal radial speed makes a second measurement dimension less helpful here.

## Ocean surface

### What is happening?

An aircraft with its own radial motion removed observes a patch of water 4 km away. A second patch is 75 m farther out. Many small wave facets move at different speeds at the same time.

### Why is the measurement difficult?

Continuous Doppler alone mixes motion at different ranges. A broad spectrum could mean a rough patch or several smoother patches seen together. Their locations matter to that interpretation.

### How the technique helps

Pulse compression isolates short sections of the beam. Take a time series from just one section and estimate its Doppler distribution. This separates spatial extent from velocity spread.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

At 5 MHz the chirp gives a 30 m nominal cell. The lower CW speed response cannot identify a patch. Compare both in Speed mode after increasing spread to 5 m/s. The peak broadens even with a fixed mean speed.

> A  ΔR 30 m, R 4000.00 m, v 4 m/s, Δv 0.6    •    B  no delay, v 4 m/s, Δv 0.6

### Predict the result

Does a wider distribution of surface speeds necessarily change the centre speed?

- Measurement   Both → Speed
- Speed spread · m/s   1 → 5

### Compare the evidence

> A  ΔR 30 m, R 4000.00 m, v 4 m/s, Δv 0.6    •    B  no delay, v 4 m/s, Δv 0.6    •    Spread 5 m/s

Both velocity curves spread over a wider interval while their centres stay at 4 m/s. The added width represents different facet velocities. Longer observation reduces bin spacing, but it cannot make those facets move together.

### What could still go wrong?

The speed view approximates broadening. Real sea clutter is intermittent. The Moving backgrounds lab sums random phasors and shows what remains after cancellation.

### Investigate

Compare two spreads with the same observation time. Then lengthen the record. Distinguish physical spread from Fourier bin width.

## Hover calibration

### What is happening?

A hovering rotorcraft looks down at two calibration reflectors 10 m and 10.30 m from its radar. The instrument can measure coherent phase at a sequence of frequencies.

### Why is the measurement difficult?

One phase repeats every half wavelength of range. A single tone therefore fits many distances. A 2 µs pulse also has much too broad a delay response to resolve a 30 cm gap.

### How the technique helps

Step through known frequencies while preserving phase. Delay creates a phase slope across frequency. Combining the tones with an inverse Fourier transform produces a narrow peak for each slope. The total span controls the width.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

At 800 MHz the nominal width is 18.75 cm. At 200 MHz it is 75 cm. Watch the pair become one broad response. The plot models the central response without discrete step replicas.

> A  ΔR 0.188 m, R 10.00 m    •    B  ΔR 300 m, R 10.00 m

### Predict the result

If the total span shrinks fourfold, can the two reflectors still be separated?

- Bandwidth · MHz   800 → 200

### Compare the evidence

> A  ΔR 0.75 m, R 10.00 m    •    B  ΔR 300 m, R 10.00 m

With only 200 MHz of total span the two delay slopes differ less across the measurement. A 75 cm main response covers the 30 cm gap. Restoring the wider span makes the phase difference accumulate enough to resolve the pair.

### What could still go wrong?

Frequency spacing controls the interval over which a delay repeats. Motion while collecting steps creates extra phase that can mimic delay.

### Investigate

Explain why coherence between steps matters. Compare with the isolated stepped waveform in Waveform designer.

## Altitude during descent

### What is happening?

An instrument descends toward a level surface at 8 m/s. The surface is 120 m away. The echo changes both because it arrives late and because the sensor moves.

### Why is the measurement difficult?

On a single upward sweep the measured beat contains a positive delay term and a negative closing Doppler term. Treating the entire beat as delay makes the surface appear too close.

### How the technique helps

Reverse the sweep slope. The delay contribution changes sign while the Doppler term keeps its sign. Half the signed difference isolates the delay contribution. Half the negative sum gives Doppler.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

At 24 GHz the closing Doppler is 1,280 Hz. A 200 MHz sweep over 1 ms gives 160 kHz of delay beat. The upward beat is 158.72 kHz and the downward beat is −161.28 kHz. A single ramp underestimates altitude by 0.96 m.

> A  ΔR 0.75 m, R 120.00 m, v 8 m/s, Δv 0.12, up 158.720 kHz, down -161.280 kHz    •    B  ΔR 0.75 m, R 119.04 m, v 8 m/s, Δv 0.12, up 158.720 kHz

### Predict the result

Will a five-times-longer ramp increase or decrease the single-ramp bias?

- Ramp duration · ms   1 → 5

### Compare the evidence

> A  ΔR 0.75 m, R 120.00 m, v 8 m/s, Δv 0.12, up 30.720 kHz, down -33.280 kHz    •    B  ΔR 0.75 m, R 115.20 m, v 8 m/s, Δv 0.12, up 30.720 kHz

The ramp now takes 5 ms. Its slope is five times smaller, so the same 1.28 kHz Doppler shift causes 4.8 m of range error. The lower estimate falls to 115.2 m. Half the difference of +30.72 and −33.28 kHz gives 32 kHz, the delay beat for 120 m. That is why the upper pair stays put.

### What could still go wrong?

Pairing assumes the same reflector and little speed change between slopes. Multiple surfaces can create incorrect pairs. Compare the signed readouts before interpreting the plot.

### Investigate

Verify the 4.8 m offset. Reverse the sign of speed. Explain which beat contributions reverse and which inferred distance remains stable.

## Deck clearance

### What is happening?

A hovering helicopter measures clearance above a raised section of a ship deck at 6 m. A lower platform returns an echo 25 cm farther away. Both surfaces are momentarily at rest relative to the aircraft.

### Why is the measurement difficult?

The surface and lower platform have essentially the same Doppler. If the peaks blend, a changing reflection strength may look like a change in clearance even when the deck is still.

### How the technique helps

A frequency ramp converts the two delays to different beat frequencies. Select the consistent surface peak over successive measurements. Use the closer surface as the reference for the air gap.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

With 800 MHz of sweep, 18.75 cm is the nominal width. Look for a valley between the two peaks. At 300 MHz the nominal width becomes 50 cm. In the CW view a zero-speed peak carries no unique distance.

> A  ΔR 0.188 m, R 6.00 m, up 32.000 kHz    •    B  no delay, v 0 m/s, Δv 0.12

### Predict the result

At 300 MHz, could the receiver confuse the lower platform with the surface?

- Bandwidth · MHz   800 → 300

### Compare the evidence

> A  ΔR 0.5 m, R 6.00 m, up 12.000 kHz    •    B  no delay, v 0 m/s, Δv 0.12

At 300 MHz, the 50 cm response is twice the gap between deck and lower platform. Look for a single broad peak between 6 and 6.25 m. A larger sweep separates the beats. Repeated observations can then help identify the stationary lower platform.

### What could still go wrong?

The experiment omits spray, deck multipath and small frequency offsets from leakage. Narrow cells alone cannot label which peak belongs to deck.

### Investigate

Restore bandwidth, change the separation and describe how a fixed lower platform could be identified over repeated measurements.

## Slow airborne drift

### What is happening?

A helicopter radar observes a suspended reflector moving at 1.2 m/s relative to the sensor. You need to notice small changes in speed over time.

### Why is the measurement difficult?

A short record contains few cycles of the beat. Several nearby speeds fit it nearly equally well. A swinging load can change speed during a single measurement.

### How the technique helps

Continuous coherent reception preserves the evolving phase. The longer the observation, the more relative phase accumulates between close Doppler frequencies. A pulsed system can obtain comparable bin spacing over the same duration and add distance labeling.

ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)

### Read the starting experiment

At 24 GHz a 50 ms record gives a 0.125 m/s bin. At 250 ms this shrinks to 0.025 m/s. Compare the readouts and horizontal scales. Both plots automatically rescale.

> A  no delay, v 1.2 m/s, Δv 0.12    •    B  ΔR 7.5 m, R 15.00 m, v 1.2 m/s, Δv 0.12    •    Spread 0 m/s

### Predict the result

Can changing the observation duration sharpen both estimates?

- Observation · ms   50 → 250

### Compare the evidence

> A  no delay, v 1.2 m/s, Δv 0.025    •    B  ΔR 7.5 m, R 15.00 m, v 1.2 m/s, Δv 0.025    •    Spread 0 m/s

At 250 ms the nominal speed bin is 0.025 m/s, one fifth of its previous width. A longer record lets two close frequencies accumulate more relative phase. Compare the horizontal scales, then add spread to see what longer observation cannot remove.

### What could still go wrong?

A longer record mixes different phases of a swing. This snapshot assumes constant speed. A short-time spectrum would expose acceleration but sacrifice frequency detail.

### Investigate

Introduce 0.3 m/s spread and repeat. Describe why the narrower nominal bin no longer determines the full width.

## Closest approach

### What is happening?

A low-flying rotorcraft passes a fixed reflector at constant speed. Its radar measures slant range to that point. The offset is the minimum three-dimensional distance from the flight path to the reflector.

### Why is the measurement difficult?

Near the closest point, almost all motion is across the line of sight. A zero Doppler reading could be mistaken for a hover.

### How the technique helps

Use the known flight-path offset and along-track coordinate to project velocity onto the slant line. The signed rate of change of range predicts the measured speed. A sequence of ranges distinguishes passing from stopping.

R = √(d² + v²t²)     •     vclosing = −v²t/R

### Read the starting experiment

The range trace has a minimum at the crossing. The closing-speed trace changes sign there. Increasing offset broadens the bend while leaving the actual aircraft speed unchanged.

> Closest 15 m   •   Speed at crossing 35 m/s   •   Radial speed there 0 m/s

### Predict the result

Does a greater flight height see a longer interval of small radial speeds?

- Closest slant range · m   15 → 100

### Compare the evidence

> Closest 100 m   •   Speed at crossing 35 m/s   •   Radial speed there 0 m/s

At 100 m offset, the line of sight stays almost perpendicular to the track for longer. The slope of the lower curve is smaller at the crossing. The aircraft still travels 35 m each second. A known track and the distance history recover that fact.

### What could still go wrong?

Dividing by a near-zero projection amplifies errors. One instantaneous Doppler measurement at closest approach cannot recover along-track speed.

### Investigate

Compare closing speed at one second before and after the minimum. Explain why distance alone cannot tell which side the aircraft occupies.

## Airframe vibration

### What is happening?

A hovering aircraft carries a downward-looking radar. The antenna mount oscillates by a few millimetres relative to a fixed ground reflector. A second reflection from the airframe stays fixed relative to the antenna.

### Why is the measurement difficult?

A millimetre is far smaller than a normal range cell. An echo can change phase appreciably without shifting to another cell. A fixed return also displaces the centre of the complex path.

### How the technique helps

Subtract a known stationary phasor, unwrap the remaining phase, then scale by wavelength divided by 4π. This recovers displacement relative to the first sample.

x = λ unwrap(φ−φ₀)/(4π)

### Read the starting experiment

The top trace shows phase wrapping at ±π. Compare the displacement below with and without subtraction. An offset can distort the recovered waveform even at high SNR.

> Half wavelength 6.25 mm   •   RMS error 0.05 mm

### Predict the result

What does an uncorrected stationary echo do to the displacement estimate?

- Subtract static echo   On → Off
- Stationary amplitude   0.5 → 1.4

### Compare the evidence

> Half wavelength 6.25 mm   •   RMS error 3.11 mm

The stationary amplitude of 1.4 shifts the trajectory so that it no longer circles the origin. The measured angle rocks through a smaller arc. Select On while keeping 1.4. Subtracting the known centre restores the phase rotation.

### What could still go wrong?

Success assumes known background, one moving scatterer and under half a cycle of phase change between samples. The oscillation is slowed for clarity.

### Investigate

Keep the stronger static echo and restore subtraction. Compare the remaining error at two noise levels.

## Airborne altimetry

### What is happening?

An aircraft radar times a vertical echo from the ocean. The ground footprint contains patches at different heights. Their returns reach the sensor at slightly different times.

### Why is the measurement difficult?

A broad echo has a noisy top. Its largest sample can jump along the plateau. A path delay also shifts the entire return even when the surface stays fixed.

### How the technique helps

Track the leading edge at a fixed fraction of peak height. A known extra propagation delay can be removed before converting travel time to height. Compare both estimates against the supplied aircraft altitude.

ΔR = c(τmeas − τref − τextra)/2

### Read the starting experiment

Zoom in on the arrival. The reference height corresponds to the midpoint of the ideal leading edge. Increasing surface spread softens that edge. Watch the peak estimate wander as the seed changes.

> Nominal delay 0.0333 ms   •   Corrected edge error 0.00 m   •   Peak error 2.70 m

### Predict the result

Will the peak or the leading edge move more when the surface spread grows?

- Surface spread · m   1 → 5

### Compare the evidence

> Nominal delay 0.0333 ms   •   Corrected edge error -0.50 m   •   Peak error 7.90 m

The surface spread is now 5 m. The broad transition softens the rise. Compare the estimated edge with the peak on the long trailing shoulder. The half-height crossing uses the rise itself, which stays closer to the reference in this run.

### What could still go wrong?

This synthetic edge is a teaching model. Real retracking uses footprint, navigation and atmospheric corrections beyond this approximation.

### Investigate

Vary seed and compare the height errors of both estimators. Describe a bias that repeating the observation will not remove.

## Buried interface

### What is happening?

A helicopter sounder removes the measured air path first. The residual pulse travels through a uniform ice layer and reflects from a boundary at a known depth. The layer has higher relative permittivity than air.

### Why is the measurement difficult?

The pulse travels more slowly in this material. Converting delay with the air speed gives a depth that is too large. More attenuation also makes the boundary harder to see.

### How the technique helps

Use propagation speed c divided by the square root of relative permittivity. Multiply the round-trip delay by that speed and divide by two. Compare the estimate with the physical depth.

v ≈ c/√εᵣ     •     depth = vτ/2

### Read the starting experiment

At relative permittivity 4, the pulse takes twice as long as in air. At 9 the time triples. Change the assumed value independently to see a calibration error.

> Delay 26.67 ns   •   Air estimate 4.00 m   •   Corrected 2.00 m   •   Loss 4.0 dB

### Predict the result

What depth will the original calibration report if the true permittivity increases to 9?

- Relative permittivity   4 → 9

### Compare the evidence

> Delay 40.00 ns   •   Air estimate 6.00 m   •   Corrected 3.00 m   •   Loss 4.0 dB

Permittivity 9 makes the pulse travel at one third of vacuum speed. The 40 ns echo would imply 6 m in air. The old calibration divides that by two and reports 3 m. Change Estimated permittivity to 9 to divide by three and recover 2 m.

### What could still go wrong?

The model assumes a nonmagnetic uniform low-loss medium at normal incidence. Multiple layers can yield the same total delay.

### Investigate

Set the estimate to 9 and verify recovery. Increase loss without changing speed and identify which property changes.

## Crop canopy

### What is happening?

An airborne survey radar views a field containing soil and a layer of leaves. Some echo power comes from the soil and some from the canopy. The two contributions respond differently to orientation.

### Why is the measurement difficult?

A brighter return might mean a stronger soil reflection or a denser canopy. One power reading cannot independently determine both.

### How the technique helps

Compare like-polarized and cross-polarized responses. In this simplified model the canopy redistributes power into the cross channel while the soil mostly preserves polarization. A ratio helps distinguish mixture changes.

T = exp(−2τ)     •     Pco = TΓ²cos²ψ + 0.08(1−T)

### Read the starting experiment

Increase canopy depth and watch the two-way transmission to the soil drop. Compare that change with varying soil permittivity at a fixed depth.

> Transmission 44.9%   •   Co 0.094   •   Cross 0.025   •   Cross / co 0.27

### Predict the result

At high canopy depth, does the soil still dominate the co-polarized curve?

- Canopy optical depth   0.4 → 2

### Compare the evidence

> Transmission 1.8%   •   Co 0.081   •   Cross 0.044   •   Cross / co 0.55

Only about 1.8% of the soil power survives the two-way canopy term. Both channels approach the canopy coefficients. Changing soil permittivity now has little effect, so interpreting the full brightness as soil would be misleading.

### What could still go wrong?

The mixture coefficients are illustrative. Real vegetation depends on incidence, geometry and moisture. This is not a calibrated crop or moisture estimator.

### Investigate

At two canopy depths sweep the soil permittivity. Compare the sensitivity of the co-polarized channel.

## Airborne beat map

### What is happening?

A hovering radar platform observes two suspended calibration reflectors moving at different relative speeds. Each ramp produces complex samples. Repeating ramps supplies a second time axis.

### Why is the measurement difficult?

Range and velocity both change the beat frequency. A strong peak in one ramp cannot distinguish these causes. Two objects can also occupy one range bin.

### How the technique helps

Transform samples along each ramp to sort beat frequencies. Then transform phase from ramp to ramp at each beat to sort velocities. Together the two axes separate some returns that overlap on one axis.

ΔR = c/(2B)     •     Δv = λ/(2NT)

### Read the starting experiment

The top profile collapses the speed axis. The lower map retains it. Move the second reflector into the same range cell and compare the distinct speeds.

> Gap 2 m   •   Range bin 0.250 m   •   Speed bin 0.76 m/s   •   Interval ±24.35 m/s

### Predict the result

Can two objects at the same distance create two peaks in the map?

- Second offset · m   2 → 0

### Compare the evidence

> Gap 0 m   •   Range bin 0.250 m   •   Speed bin 0.76 m/s   •   Interval ±24.35 m/s

Both reflectors are now 16 m away. The top view combines their energy into nearly the same range cell. The phase rates correspond to +7 and −4 m/s, so the lower map still shows separate peaks. Set Second speed to 7 to remove the remaining distinction.

### What could still go wrong?

The simulator uses complex dechirped samples, constant velocity and ideal ramp timing. It ignores range walk within the frame and displays aliased velocities if sampled too slowly.

### Investigate

Make the two velocities equal as well. Explain which information the two-dimensional transform has lost.

## Rain velocity spectrum

### What is happening?

After aircraft motion compensation, a resolution volume contains droplets moving at many radial speeds. Their echoes add as complex voltages. One Doppler bin cannot describe the full distribution.

### Why is the measurement difficult?

The spectral peak fluctuates because the individual phases differ. A fast volume can straddle the boundary of the sampled velocity interval.

### How the technique helps

Accumulate several estimates of power, normalize the spectrum and compute a weighted mean and standard deviation. Compare these moments with the peak and the known simulated population.

μ = Σ vP / Σ P     •     σ² = Σ (v−μ)²P / Σ P

### Read the starting experiment

The upper graph shows average power. The lower graph shows how the estimated mean changes with additional looks. When energy wraps around an interval edge a linear mean can be severely biased.

> Peak 12.50 m/s   •   Mean 12.07 m/s   •   Width 2.28 m/s   •   Interval ±50.00

### Predict the result

Will averaging recover a mean that crosses the interval edge?

- PRF · kHz   2 → 0.5
- Closing speed · m/s   12 → 12

### Compare the evidence

> Peak 12.11 m/s   •   Mean 1.84 m/s   •   Width 10.75 m/s   •   Interval ±12.50

The limit is now ±12.5 m/s. Some droplets near +12 m/s wrap to the negative edge. A linear mean averages opposite edges as if the droplets were slow. Extra looks make the wrong mean more stable. Increase PRF to contain the distribution.

### What could still go wrong?

An ideal Gaussian velocity population is used. Averaging reduces random variation but cannot reconstruct an unknown alias order.

### Investigate

Increase PRF and compare the mean again. Separate the effect of additional looks from the effect of a larger sampled interval.

## Synthetic aperture

### What is happening?

An airborne mapping radar passes two fixed reflectors. Each position records a complex echo from slightly different distances. The points share nearly the same broadside range.

### Why is the measurement difficult?

Simply adding the voltages can cancel a real return because the path lengths differ. The short physical observation at one position gives little cross-track detail.

### How the technique helps

For each candidate location predict the round-trip phase at each sensor position. Undo that phase and add the samples. A true position aligns across the aperture while wrong positions tend to cancel.

I(x,y) = |Σ sᵢ(2Rᵢ/c) exp(j4πRᵢ/λ)|

### Read the starting experiment

Compare the focused and unfocused along-track responses. A shorter aperture sees a smaller change of angle, so the focused peak broadens. The image shows the same operation across a small range slice.

> Nominal cross-range 0.19 m   •   Sample pitch 0.127 m   •   Range cell 0.50 m

### Predict the result

What happens to two peaks when the aperture shrinks?

- Aperture length · m   8 → 1

### Compare the evidence

> Nominal cross-range 1.50 m   •   Sample pitch 0.016 m   •   Range cell 0.50 m

A 1 m aperture gives roughly 1.5 m of cross-range resolution. The two reflectors are only 1 m apart. The narrower angle history leaves too little phase difference to focus two distinct peaks. Restore 8 m to sharpen the image.

### What could still go wrong?

This is near-field backprojection with an analytic pulse envelope. It assumes exact sensor positions, stationary points and no terrain.

### Investigate

Restore aperture length and reduce the sample count. Identify a false peak due to spatial undersampling.

## Bistatic timing

### What is happening?

An airborne receiver hears a direct signal from a second aircraft and a copy reflected from an object. The transmitter is at a different location from the receiver.

### Why is the measurement difficult?

The measured delay is relative to the direct path. Halving it as if the source and receiver shared a position gives the wrong distance. Many points have the same path sum.

### How the technique helps

Add the direct baseline to the excess path. The result is the sum of distances to two foci, which describes an ellipse. A second receiver gives a second ellipse with a different centre.

cΔτ = |T−P| + |P−R| − |T−R|

### Read the starting experiment

Follow the shared intersections as the baseline moves. Two collinear receivers still leave a reflection symmetry above and below the baseline.

> Excess delays 13.76 and 24.72 µs   •   Mirror at (2, -4) km

### Predict the result

Does increasing the baseline eliminate the reflected intersection?

- Baseline · km   6 → 16

### Compare the evidence

> Excess delays 10.11 and 23.04 µs   •   Mirror at (2, -4) km

The delay ellipses change shape but still cross above and below the baseline. Reflecting the point about the station line preserves every distance. A receiver off that line would supply a path length that differs between the two positions.

### What could still go wrong?

Exact path timing and known reference positions are assumed. Additional geometry or prior information is needed to remove mirror ambiguity.

### Investigate

Locate the mirror point. Explain why a third receiver away from the baseline would provide new information.

## Two noisy sensors

### What is happening?

Two independent onboard sensors report the same fixed distance. One scatters widely and the other is more precise. You can inspect individual readings and the aggregate error.

### Why is the measurement difficult?

An equal average gives a noisy observer too much influence. A precise but biased observer can also make the combined answer confidently wrong.

### How the technique helps

Weight each independent measurement by its inverse variance and normalize the weights. The result has the smallest variance among unbiased linear combinations under the stated model.

wB = σA²/(σA² + σB²)     •     σf² = wBσB²

### Read the starting experiment

At first the tighter sensor gets more weight. Add a bias to it. The predicted uncertainty stays small but the actual RMS error grows. The sample histogram shows the shift.

> B weight 94.1%   •   Predicted σ 4.85 m   •   RMS fused 4.87 m   •   Equal 10.23 m

### Predict the result

Which sensor dominates if a precise measurement is consistently 30 m too high?

- Bias · m   0 → 30

### Compare the evidence

> B weight 94.1%   •   Predicted σ 4.85 m   •   RMS fused 28.63 m   •   Equal 17.99 m

Sensor B still receives about 94% of the weight. Its 30 m bias shifts the fused distribution by about 28 m. The predicted 4.85 m deviation describes spread around that shifted centre. A calibration check is needed before trusting the narrow distribution.

### What could still go wrong?

The uncertainty formula assumes independent unbiased errors and correct variances. Correlated measurements require a covariance model.

### Investigate

Compare the equal and weighted RMS errors before and after adding bias. Describe the calibration evidence you would request.

## Capstone • defend a choice

### What is happening?

Two surfaces at 18 km differ in distance by 40 m. The platform approaches at 80 m/s. The experiment asks which claims about range and speed can be defended from the measurements.

### Why is the measurement difficult?

A narrow response can still fall in the wrong interval. A single continuous ramp can also mix motion with delay. Resolution, ambiguity and bias are separate tests.

### How the technique helps

Compare a timed chirp with two signed ramps. Check the return delay against the PRI, the phase rate against the velocity interval, then the pair separation against the nominal width. Save the failed case as evidence.

Rᵤ = c/(2 PRF)     •     vmax = λ PRF/4     •     ΔR ≈ c/(2B)

### Read the starting experiment

At 10 kHz the pulsed range wraps to 3 km. At 5 kHz the interval covers 30 km and the 3 GHz velocity limit is ±125 m/s. The new result should recover 18 km while preserving the speed sign.

> A  ΔR 25 m, R 3000.00 m, v 80 m/s, Δv 1    •    B  ΔR 25 m, R 18000.00 m, v 80 m/s, Δv 1, up 718.400 kHz, down -721.600 kHz

### Predict the result

Which of the three tests fails first at the starting settings?

- PRF · kHz   10 → 5

### Compare the evidence

> A  ΔR 25 m, R 18000.00 m, v 80 m/s, Δv 1    •    B  ΔR 25 m, R 18000.00 m, v 80 m/s, Δv 1, up 718.400 kHz, down -721.600 kHz

At 5 kHz the PRI is 200 µs. The 120 µs echo returns in time. The new ±125 m/s speed interval still contains +80 m/s. Both estimates now agree at 18 km. Narrow the bandwidth and check whether correct range alone guarantees that both objects are visible.

### What could still go wrong?

These ideal responses omit sensitivity, terrain and multiple-return association. A good report specifies which assumptions could reverse the conclusion.

### Investigate

Submit two saved comparisons and an independent check from the folding or detection lab. Include one remaining uncertainty.