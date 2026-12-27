# EchoLab Airborne · 59 flight briefings

## 01 · A pulse in flight

### Situation

The radar aircraft sends a burst toward a second aircraft. Watch the teal front travel out and the amber echo return. The aircraft barely move during a real round trip.

### Challenge

The clock includes both legs. The reflector is only halfway along the distance that radio energy covers. A delayed return alone gives slant range, not height or ground distance.

### Read the plots

Follow the rising line to 60 µs. At that instant the pulse reaches 18 km. The falling line reaches zero at 120 µs because the echo is back aboard the aircraft.

## 02 · Aircraft motion and ground Doppler

### Situation

The military radar aircraft flies past a stationary point on the ground. The ground has no Earth-relative velocity. Its distance from the moving antenna still changes.

### Challenge

Ahead of the aircraft the path shortens. Across the wing it changes slowly. Behind the aircraft it lengthens. A fixed surface can therefore produce either Doppler sign.

### Read the plots

Set the look angle to 90°. Compare raw and corrected speeds. Change the estimated platform speed alone. The residual then measures a navigation error, even though the surface has not moved.

## 03 · Power and distance

### Situation

Two passes put the same reflector at different slant ranges from the airborne antenna. Keep transmit power, gain and aspect fixed to isolate distance.

### Challenge

Outbound energy spreads across a larger area. The fraction scattered back also spreads before reaching the aircraft. A receiver must pick that smaller echo out of its own noise.

### Read the plots

Compare 9 and 18 km. The echo falls about 12 dB because both legs contribute. The noise line stays horizontal. The gap between the lines is the signal-to-noise ratio.

## 04 · Transmit and listen

### Situation

A low aircraft sends a pulse toward the surface below it. Its shared antenna must switch from transmitting to listening. The amber return may reach it before the switch finishes.

### Challenge

At 150 m the round trip takes 1 µs. The transmitter is busy for 2 µs, so the first half of this echo is lost. A blanked receiver cannot record it, however strong it is.

### Read the plots

Look vertically through the transmit and echo lanes. The overlapping segment is the unavailable part. Separate antennas remove the model’s switching gap while leaving the physical delay unchanged.

## 05 · Two close echoes

### Situation

The crew sees two aircraft nearly along one line. Their ranges differ by 100 m. Both reflections reach the receiver within a microsecond of each other.

### Challenge

The two broad responses of a plain pulse blend together. A chirp gives different parts of the pulse different frequencies. When a replica is shifted, those parts stop lining up.

### Read the plots

Read the combined curve in each panel. A valley between peaks is evidence of separation. At 6 MHz compare the 25 m chirp scale with the 300 m plain-pulse scale.

## 06 · Waveform designer

### Situation

An airborne transmitter can change the amplitude, frequency or phase of one burst. The moving trace illustrates a frequency sweep within the envelope.

### Challenge

The receiver needs a recognizable time signature. A constant section aligns at many nearby delays. A varying phase history aligns strongly only when the timing is right.

### Read the plots

Switch between Signal, Frequency and Correlation. Compare the width of the central peak and the smaller peaks beside it. Those smaller responses can hide a neighbouring echo.

## 07 · Continuous and swept signals

### Situation

A downward-looking aircraft receives a delayed copy of its own continuous transmission. The return reaching the antenna now was emitted at an earlier point in the ramp.

### Challenge

With a steady tone, the two frequencies agree over a stationary surface. With a ramp, the older frequency differs from the current frequency. Aircraft motion also contributes a shift.

### Read the plots

Choose Frequency. A flat line cannot put a time label on a cycle. Compare the two slopes of the triangle. Reversing slope reverses the delay contribution while leaving Doppler unchanged.

## 08 · Radial motion

### Situation

Watch an aircraft move across the radar aircraft’s sight line. Ground speed describes its motion over Earth. The receiver senses only the rate at which the gap changes.

### Challenge

At closest approach the relative motion is sideways. One moment later the gap grows. The measured Doppler changes sign even though the aircraft has not reversed direction.

### Read the plots

Sweep motion angle through 90°. At 90° the phase stops rotating and the peak reaches zero. Beyond that angle the peak moves to the receding side.

## 09 · The misplaced echo

### Situation

An aircraft 18 km away returns the first burst after 120 µs. At 10 kHz the next burst has already left the radar aircraft at 100 µs.

### Challenge

The receiver only knows the time since the most recent identical burst. The extra 20 µs can be mistaken for the complete trip. The purple marker shows the nearer interpretation.

### Read the plots

Find TX 2 directly before the first echo. Choose True vs indicated. The same echo can be labeled 3 km. Halve PRF and check why the longer wait removes this particular ambiguity.

## 10 · Velocity folding

### Situation

Two aircraft close at 80 m/s. The receiver observes the phase angle only when each pulse returns. The pointer can turn more than halfway between observations.

### Challenge

A clockwise short step and a counterclockwise long step can end at the same angle. With a ±50 m/s interval, +80 and −20 m/s produce identical samples.

### Read the plots

Compare the two speed settings without changing PRF. Both spectra peak at −20 m/s. More pulses sharpen that peak. A different pulse spacing changes the interval itself.

## 11 · Ambiguity surface

### Situation

Motion changes both the timing and frequency of an airborne echo. The receiver compares that echo against many time-shifted and frequency-shifted copies.

### Challenge

The wrong delay can partially compensate for a frequency mismatch on a chirp. An extended ridge means that several pairs look similar to the receiver.

### Read the plots

Drag the surface to follow its ridge. In Cuts, increase the Doppler offset and see where the strongest delay match moves. A narrow zero-Doppler cut tells only part of the story.

## 12 · Sampling and leakage

### Situation

Inside the aircraft, a converter measures the returning voltage at evenly spaced instants. The dots represent what survives after sampling.

### Challenge

Different waves can pass through the same dots. Even with adequate sampling, ending a record between cycles spreads a tone across the finite Fourier bins.

### Read the plots

At 12 MS/s compare an 8 MHz tone with its 4 MHz alias in the magnitude plot. Change the window separately. A taper changes leakage but cannot recover missing samples.

## 13 · Follow the receiver

### Situation

The aircraft records a mixture of delayed echoes, surface returns and receiver noise. Each processing stage asks a different question about the same dwell.

### Challenge

Individual voltage samples do not name an aircraft. Correlation organizes samples by delay. Phase from pulse to pulse then separates closing rates. A threshold produces candidate returns.

### Read the plots

In the starting scene, inspect cell 297 near 3.71 km. Compare the matched-filter peak, the Doppler column and the detection threshold. A track requires consistent observations beyond one peak.

## 14 · Slice the data cube

### Situation

Aboard the aircraft, the receiver stores a row after each transmission. Along a row the clock measures echo delay. Down a column the radar repeatedly observes one range.

### Challenge

A delay sample and a pulse number both involve time, but they answer different questions. Transforming the wrong dimension mixes up range and motion.

### Read the plots

Find the bright stripe in Pulse × range. Select that delay in Slow time. Changes from row to row are the evidence used to measure radial speed.

## 15 · Coherence and migration

### Situation

A fast relative pass changes slant range throughout a burst of pulses. Coherent processing tries to combine these observations as if they belonged to one cell.

### Challenge

A longer record distinguishes closer frequencies, yet the reflector may cross multiple range cells while the record is collected. Energy then leaves any one fixed cell.

### Read the plots

Compare displacement with one cell on the upper graph. The lower spectrum assumes perfect alignment. Its narrow peak is the best case, not the loss from actual migration.

## 16 · Thermal noise

### Situation

Even when the aircraft points into clear sky, the receiver produces random voltage. Every admitted frequency interval contributes some thermal noise.

### Challenge

A wider receive band may preserve finer waveform detail, but it also collects more noise. Receiver gain amplifies both the desired echo and noise already at the input.

### Read the plots

Double the bandwidth. The ideal input noise rises about 3 dB. Compare measured output with amplified thermal input before attributing any excess to receiver noise figure.

## 17 · Detection by trial

### Situation

The crew must decide whether one cell contains an echo. Sometimes noise alone gives a large sample. Sometimes noise partly cancels an actual echo.

### Challenge

The two power populations overlap. Lowering the decision line admits more real echoes and more false alarms. A single apparently clean scan cannot measure either probability.

### Read the plots

Follow the portions of both distributions above the threshold. The ROC pairs those two fractions. Increase trial count to distinguish a systematic change from random variation.

## 18 · Adaptive thresholding

### Situation

The airborne beam crosses areas with different surface brightness. A threshold that looks reasonable over quiet ground can trigger repeatedly over a brighter patch.

### Challenge

A local reference estimates the background beside each tested cell. Including the echo itself would raise its own threshold. Guard cells separate the estimate from the candidate.

### Read the plots

Find the central test cell in the lower panel. Change the margin and then move the test cell. Notice how the local threshold follows neighbouring power even at a fixed margin.

## 19 · Moving backgrounds

### Situation

An aircraft looks down on a moving surface. After subtracting the predicted bulk motion, rough water still contributes many slightly different phase rates.

### Challenge

Subtracting adjacent pulses removes a constant complex return. Distributed motion leaves a residual. A moving point can also cancel if phase repeats exactly at the pulse times.

### Read the plots

Set spread and drift to zero, then enable cancellation. Compare the notch near zero with the broader residual when spread increases. Interpret these as motion-compensated speeds.

## 20 · Aperture and angle

### Situation

The aircraft antenna collects the same wave across its physical width. Near the pointing direction the contributions reinforce. Off to the side they arrive with unequal phase.

### Challenge

A broad main beam can place two directions inside one response. Sidelobes admit energy from other directions. Polarization mismatch reduces the available signal.

### Read the plots

Double aperture and compare the half-power width on the angular cut. Change polarization separately. The latter reduces the response height while leaving the normalized shape intact.

## 21 · Phased arrays

### Situation

The aircraft carries a row of receiving elements. Successive elements see a small phase difference for an off-axis wave. An electronic phase ramp can line up those contributions.

### Challenge

Spacing that is too wide lets another direction produce the same sequence of phases. A second high peak may be a property of the array rather than a second aircraft.

### Read the plots

Compare half-wavelength pitch with 1.2 wavelengths. Find equal-height peaks in Angular cut. More elements narrow the peaks without removing repeated phase alignments.

## 22 · Horizon and reflections

### Situation

A low-flying radar aircraft looks across rising terrain toward a second aircraft. The direct ray passes near a ridge. A second path can also arrive by reflection.

### Challenge

Obstruction interrupts the direct path. Interference is different. Even with clearance, an indirect ray can arrive out of phase and cancel part of the direct field.

### Read the plots

First inspect the clearance in the upper profile. Then turn reflection off in the lower model. A changing ripple and a blocked ray represent different causes of weak reception.

## 23 · Tracking uncertainty

### Situation

The radar aircraft observes another aircraft repeatedly. The measured points scatter around a smooth path. The tracker predicts where the next observation is likely to occur.

### Challenge

A predictor can smooth noise on a straight leg but fall behind a turn. A persistent sensor offset can drag every estimate in the same direction.

### Read the plots

Advance past observation 25. Compare the truth, observation and estimate. Increase assumed maneuver uncertainty and watch the trade between faster response and extra jitter.

## 24 · Hover over a landing pad

### Situation

A helicopter’s downward radar sees a raised light and pavement 40 cm below it. Both are stationary during the hover.

### Challenge

Both returns have zero radial speed. A tone alone cannot tell which surface is closer. Sweeping frequency turns the different travel times into different beat frequencies.

### Read the plots

Look for the dip between 4.0 and 4.4 m. Try the narrower sweep. Watch how two physical surfaces can become a single broad range response.

## 25 · Air-to-air closure

### Situation

A second aircraft is closing at 28 m/s relative to the radar aircraft. Each has its own ground velocity. Only their relative component along the line of sight enters this example.

### Challenge

The rotating phase is sampled only once per pulse in the lower comparison. Sampling too slowly can make the same closure appear to be separation.

### Read the plots

Halve the repetition frequency with Try the change. The continuous channel keeps the positive sign. Compare the pulsed peak with the actual speed marker before interpreting the result.

## 26 · Weather volume

### Situation

The aircraft observes two rain volumes along one beam. Platform motion is removed in this example so the residual Doppler represents the drops.

### Challenge

A continuous tone mixes echoes from multiple distances. A timed chirp separates them by delay, provided the return is assigned to the right transmission.

### Read the plots

Compare the 12 km echo with the 10 km unambiguous interval in the changed case. A storm has not jumped closer just because the pulse clock restarted.

## 27 · Airborne traffic picture

### Situation

Two aircraft ahead lie nearly along the same line and differ by 80 m in range. The observing platform is a third aircraft.

### Challenge

Both echoes fit inside one 2 µs plain pulse. A chirp’s changing frequency makes the delayed copies easier to distinguish after correlation.

### Read the plots

Compare the two combined curves near 9 km. The shorter effective response of the chirp gives a dip between the peaks. Reduce bandwidth to see that advantage disappear.

## 28 · Ocean surface

### Situation

The radar aircraft observes two neighbouring patches of sea. Its own predicted motion has been removed. Many small wave facets still have different velocities.

### Challenge

A wide spectrum can describe one rough patch or several different patches mixed together. Range gating isolates a patch before interpreting its spread.

### Read the plots

Compare Range and Speed modes. Increasing physical spread broadens the distribution even if the centre speed stays fixed. Longer observation cannot remove real differences in motion.

## 29 · Hover calibration

### Situation

A rotorcraft hovers over two surveyed calibration reflectors, one 30 cm farther away than the other. Phase is recorded at a succession of known frequencies.

### Challenge

Any one phase repeats at many ranges. Comparing phases across frequencies exposes a delay-dependent slope. Motion during the sequence can imitate part of that slope.

### Read the plots

Compare the 800 MHz span with 200 MHz. The narrower span accumulates less phase difference, so the central responses merge even though neither reflector moved.

## 30 · Altitude during descent

### Situation

The aircraft is descending at 8 m/s. The altimeter sees a surface 120 m away. The echo is both delayed by travel and shifted by the aircraft’s motion.

### Challenge

An upward sweep mixes delay and motion into one beat. Reversing the ramp reverses the delay term, but the motion contribution keeps its sign.

### Read the plots

Compare the upper and lower indicated distances. Lengthen the ramp and inspect the signed beats. Half their difference separates delay and recovers the surface range.

## 31 · Deck clearance

### Situation

A helicopter hovers above a raised deck section with another surface 25 cm below it. The nearer surface sets the measured clearance.

### Challenge

The two surfaces can have identical velocity relative to the aircraft. A broad response blends them, so a changing balance of echo power can look like changing height.

### Read the plots

Find 6 and 6.25 m on the range axis. Compare the starting and reduced bandwidth. Distance labeling and identifying the correct surface are separate problems.

## 32 · Slow airborne drift

### Situation

A radar on a hovering aircraft observes a suspended reflector with a small relative drift. The phase changes slowly from one observation to the next.

### Challenge

A short record cannot distinguish close rotation rates well. A longer record adds phase evidence but may combine different parts of a swing.

### Read the plots

Compare the speed-bin readout before and after lengthening observation. Check the horizontal scales. A narrower bin does not prove the physical speed stayed constant.

## 33 · Repeatable experiments

### Situation

Two analysts aboard the aircraft compare different detector settings. If the simulated background changes between trials, a lucky noise realization can look like an improvement.

### Challenge

Holding the seed fixed lets both settings see identical samples. Independent seeds then reveal whether the effect persists beyond that particular realization.

### Read the plots

Save the first reading, change only threshold and compare. Repeat with other seeds. Look for a difference larger than the run-to-run scatter.

## 34 · Follow the pulse train

### Situation

The airborne antenna sends a second pulse before the first echo reaches it. Each numbered burst follows the same route but starts at a different time.

### Challenge

The same arrival could belong to a recent nearby reflection or an older distant one. The drawing gives each pulse an identity that an unmarked receiver does not have.

### Read the plots

Freeze when the second pulse leaves. Follow the first return to its arrival. Compare the time since the original transmission with the time since the latest one.

## 35 · Math studio

### Situation

An airborne receiver represents the echo as two perpendicular voltage measurements. Together they define one rotating vector.

### Challenge

Rotation alone changes the two coordinates, even when the vector length stays fixed. Power depends on the square of that length. Confusing voltage and power gives the wrong decibel change.

### Read the plots

Watch the coordinates at 90°. Then compare power ratios 2 and 4. Doubling voltage at fixed impedance multiplies power by four.

## 36 · Predict both aliases

### Situation

The aircraft’s pulse clock labels time of flight and samples phase. One control influences both measurements.

### Challenge

Longer waits admit later echoes before the next burst, but the phase can rotate farther between samples. An apparently stable speed or distance can land on the wrong branch.

### Read the plots

Move PRF and follow the selected markers on both plots. Check the interval edges separately before accepting either reading.

## 37 · One echo through the chain

### Situation

The same airborne dwell passes through digitization, replica correlation, slow-time weighting and a decision threshold. Keep the scene fixed while examining the chain.

### Challenge

A weak peak can disappear because voltage steps are coarse, energy is spread across delays, or another spectral peak leaks into its bin. These causes need different tests.

### Read the plots

Bypass one stage at a time and compare cell 297. Restore it before changing the next. This isolates the effect of processing from changes in the physical scene.

## 38 · Fair waveform trials

### Situation

Two trial bursts illuminate the same pair of reflectors from an aircraft. Both sampled receivers use the same simulated noise record.

### Challenge

A longer signal can deliver more energy at equal peak voltage. That alone can improve a comparison, even when the waveform shape contributes nothing.

### Read the plots

Compare energy and peak readouts before interpreting the two matched outputs. Switch to equal energy. Identify any remaining difference in the separation of the echoes.

## 39 · Beyond a linear sweep

### Situation

The airborne transmitter can shape the envelope, change phase in chips, or combine multiple tones. Each leaves a different pattern in the received signal.

### Challenge

A smooth pulse may reduce spectral leakage. A coded burst may create narrower timing structure but also produce secondary responses. No single display shows every trade-off.

### Read the plots

Switch between spectrum and correlation with the same waveform pair. A small secondary delay response can matter even if the main peak is narrow.

## 40 · Phase without a turn counter

### Situation

The antenna moves a few millimetres relative to a fixed reflecting surface. The echo angle is visible but the receiver has no counter for complete phase turns.

### Challenge

Each half wavelength of movement changes the round trip by one wavelength. The phase returns to its previous angle. Multiple physical positions can therefore give identical values.

### Read the plots

At 24 GHz compare 1 and 7.25 mm. The repeated phase is real. To recover the displacement a receiver needs additional information such as continuity across samples.

## 41 · Spatial aliases

### Situation

An airborne array samples an arriving wave at separate physical locations. The angle estimate depends on the change of phase from one element to the next.

### Challenge

One extra full rotation between elements leaves the same observed phase. Different directions can become indistinguishable even with a noise-free receiver.

### Read the plots

Increase pitch and find two equally high directional peaks. Narrowing either peak by adding elements does not tell you which direction caused the samples.

## 42 · Slope and motion

### Situation

The airborne altimeter repeats a frequency sweep in opposite directions while the aircraft descends. Compare the returning tone against the current transmitted tone.

### Challenge

On both ramps the echo contains the same closing Doppler shift. Only the part due to propagation delay flips sign when the ramp reverses.

### Read the plots

Read the signed upward and downward beats. Subtract to cancel motion. Compare the resulting paired estimate against the one-slope bias as vertical speed changes.

## 43 · Build a Fourier coefficient

### Situation

The aircraft receiver tests whether its sampled echo contains a particular rotation rate. Each voltage is multiplied by a reference phasor for that frequency.

### Challenge

An aligned component adds repeatedly in one direction. A mismatched component rotates around and partly cancels. Finite records leave some residual contribution.

### Read the plots

Compare the vector endpoint at bin 32 and at bin 31 for the starting tone. Then reconstruct with only the strongest bins and inspect the missing detail.

## 44 · Explore a receiver volume

### Situation

Eight antenna channels observe sixteen pulses. Each pulse contributes a sequence of delay samples. One return therefore leaves a pattern along three independent axes.

### Challenge

Walking along delay changes distance. Walking along pulse number changes observation time. Moving between receivers changes spatial phase. Each reveals a different part of the echo.

### Read the plots

Select delay 23 and inspect a pulse-by-receiver slice. Change to delay 44. Compare the peaks in the two-dimensional transform before assigning a direction or speed.

## 45 · From samples to probability

### Situation

Even a quiet airborne receiver produces a cloud of complex voltage samples. An engineer can record a signed component, vector length, or squared length.

### Challenge

The same noise looks different after each conversion. A signed component can be negative. Magnitude and power cannot. A threshold has meaning only for the chosen quantity.

### Read the plots

Switch distributions and watch the negative tail disappear. For power, read the fraction beyond one noise unit and compare it with the exponential prediction.

## 46 · Fluctuating reflectors

### Situation

The aspect of another aircraft changes. Its many reflecting surfaces can reinforce or cancel one another, changing the return even at constant range.

### Challenge

If a deep fade lasts an entire dwell, adding more pulses averages noise but retains the fade. Independent changes between pulses allow a different averaging benefit.

### Read the plots

Compare one power draw per dwell with one per pulse. More trials narrow the statistical band. They do not change the physical probability being estimated.

## 47 · Closest approach

### Situation

A rotorcraft flies straight past a fixed point. The aircraft maintains 35 m/s, but its line to the reflector rotates during the pass.

### Challenge

Before closest approach the gap shrinks. At the closest point the velocity lies across the sight line. Afterward the gap grows. A zero crossing does not imply a hover.

### Read the plots

Align the minimum of the upper distance curve with the lower zero crossing. Increase the perpendicular separation to see why the near-zero interval lasts longer.

## 48 · Airframe vibration

### Situation

A hovering aircraft’s radar mount oscillates above a fixed reflector. Part of the signal also reflects from structure fixed to the sensor.

### Challenge

The vibrating path changes phase. The fixed path adds a constant vector that shifts the centre of rotation. Reading angle about the wrong centre distorts the inferred displacement.

### Read the plots

Try the stronger fixed reflection and then restore subtraction without changing its strength. Compare the estimated displacement with the known motion in millimetres.

## 49 · Airborne altimetry

### Situation

An aircraft radar illuminates a patch of ocean below it. Different wave heights return energy at slightly different times.

### Challenge

The largest sample can jump around on the broad upper part of the echo. A fixed propagation delay shifts the entire response and survives repeated averaging.

### Read the plots

Compare the half-height crossing with the maximum. Change surface spread and seed separately. A stable estimator can still need a path correction.

## 50 · Buried interface

### Situation

A helicopter sounder observes the ice surface and a second boundary below it. The measured air path is removed before interpreting the remaining echo delay.

### Challenge

Radio energy travels more slowly inside the ice. Using air speed for the residual delay makes the layer look too thick. Loss separately reduces the return amplitude.

### Read the plots

Change actual permittivity while keeping the estimate fixed, then match the two. See which control moves the arrival and which only changes the inferred depth.

## 51 · Crop canopy

### Situation

An airborne survey radar views foliage over soil. Some energy returns directly from leaves and some passes through the canopy twice.

### Challenge

One brightness value mixes contributions from both layers. A change in surface moisture and a change in leaf density can otherwise look similar.

### Read the plots

Compare like and cross polarization. Increase canopy depth and see how much soil power still reaches the aircraft. A strong return need not mean that the soil itself is brighter.

## 52 · Beamforming weights

### Situation

The receiving antenna on the airframe combines many element voltages. Each element can be assigned a different weight before addition.

### Challenge

Strong edge contributions can narrow the central lobe while increasing sidelobes. Reducing those weights changes the effective aperture even though the physical elements stay put.

### Read the plots

Compare uniform and Hann weighting at the same pitch. Look for lower sidelobes, a broader central peak and a smaller effective element count.

## 53 · Airborne beat map

### Situation

Two calibration reflectors move relative to a hovering aircraft. The receiver captures samples within each ramp and compares them across successive ramps.

### Challenge

Two reflections can occupy one range cell. Their phase can still change at different rates over time, leaving two distinct velocity signatures.

### Read the plots

Bring their ranges together. The upper profile collapses speed and can show one peak. Find the two velocity peaks below, then make their speeds equal as well.

## 54 · Rain velocity spectrum

### Situation

The radar aircraft observes many drops in one sample volume. The known aircraft contribution has been removed. The drops still have a distribution of radial speeds.

### Challenge

A peak can wander as the scattered waves interfere. A broad distribution can also spill over the velocity boundary and reappear at the opposite edge.

### Read the plots

Compare the mean with the known population as looks accumulate. Lower PRF and see how averaging can make a biased estimate appear more stable.

## 55 · Synthetic aperture

### Situation

A mapping aircraft records echoes of two fixed reflectors from a sequence of positions. Each sample sees a slightly different round-trip distance.

### Challenge

Adding the raw voltages can cancel a real return. For a candidate image point, undo the phase predicted by its path to each aircraft position before summing.

### Read the plots

Compare the focused and uncorrected cuts. Shorten the flight segment and inspect the image below. Less change of viewing angle broadens the focused response.

## 56 · Bistatic timing

### Situation

One airborne receiver hears a direct signal from another aircraft and a delayed copy scattered by an object. A second receiver observes a different excess path.

### Challenge

Delay measures the extra distance over the direct path. A single sum of path lengths fits a whole ellipse. Two collinear baselines can still leave a mirror pair.

### Read the plots

Find both ellipse intersections. Moving receivers along the same line preserves the symmetry. The second timing measurement has reduced, but not eliminated, uncertainty.

## 57 · Two noisy sensors

### Situation

Two onboard range channels observe the same reflector from the aircraft. Their errors are independent in the starting model. One channel has much less scatter.

### Challenge

A precise measurement deserves more weight only when its calibration is trustworthy. A fixed offset can pull the entire combined result away from the true distance.

### Read the plots

Compare predicted deviation with actual RMS error. Add bias to the precise channel. Look for a narrow distribution that is now centred in the wrong place.

## 58 · Replay a recording

### Situation

An airborne sweep observes several aircraft in succession. The replay retains matched sample rows with their reference ranges, not a continuous flight path for a single object.

### Challenge

A jump can be the transition to a different aircraft. Missing observations are absent from the file, so matching every recorded row would not establish perfect detection.

### Read the plots

Advance the replay slowly. Compare the jump in the range trace with the much smaller residual below. Check what the recording includes before drawing conclusions.

## 59 · Capstone • defend a choice

### Situation

The aircraft is closing at 80 m/s on two reflecting surfaces 18 km away and 40 m apart in range. A clear-looking peak can still be labeled incorrectly.

### Challenge

Test three claims separately. Does the pulse return within the interval? Is the phase rate sampled without folding? Does the compressed response separate the two surfaces?

### Read the plots

Compare 10 and 5 kHz. Record the first setting that recovers the true range, then reduce bandwidth. Explain why a correct range label alone does not prove separation.