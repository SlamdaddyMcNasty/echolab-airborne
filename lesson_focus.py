"""Ordered teaching controls. The first key is the main control or prerequisite.
Hints describe a comparison, never apply changes to the learner's settings.
"""


STEPS = {
'A pulse in flight': [
 ('path','Set Travel to 60 µs. Find the turning point on the distance plot.'),
 ('path','Advance to 120 µs. Follow the echo back to the aircraft.'),
 ('f','Try 3 then 6 GHz. Compare wavelength and delay.')],
'Aircraft motion and ground Doppler': [
 ('azimuth','Start at 0°. Read the raw closing speed at the nose.'),
 ('azimuth','Move to 90°. Watch the raw curve cross zero.'),
 ('azimuth speed_est','Return to 30°, then try 90 m/s estimated speed. Watch the residual.')],
'Power and distance': [
 ('R','Compare 9 and 18 km. Read the change in echo power.'),
 ('rcs','Try 5 then 50 m² at the same range. Watch the echo level.'),
 ('units','Choose mW. Compare power near the left edge of the graph.')],
'Transmit and listen': [
 ('R width','At 0.15 km and 2 µs, compare the two timing lanes.'),
 ('blank','Switch antennas. Check the blanked fraction.'),
 ('width','Double pulse width. Watch energy and duty cycle at fixed power.')],
'Two close echoes': [
 ('sep','Start at 100 m. Look for a valley between peaks in each plot.'),
 ('B','Try 6 then 1 MHz. Watch the dip between the chirp peaks.'),
 ('width','Lengthen the pulse at fixed bandwidth. Compare both peak widths.')],
'Waveform designer': [
 ('view','Switch from Phase to Frequency. Compare both traces.'),
 ('b view','Choose Phase code for B, then Correlation. Inspect the smaller peaks.'),
 ('a b','Compare Nonlinear FM with Stepped frequency in Correlation.')],
'Continuous and swept signals': [
 ('view','Select Frequency. Compare a flat tone with a ramp.'),
 ('a','Choose Triangle FMCW. Find the change in slope.'),
 ('view','Select Spectrum. Choose CW again to see its finite width.')],
'Radial motion': [
 ('angle','Set 90°. Watch Q and the position of the Doppler peak.'),
 ('angle','Turn toward 180°. Check which side of zero holds the peak.'),
 ('n','Try 32 then 64 pulses. Compare the velocity bin readout.')],
'The misplaced echo': [
 ('aliasview','Use Pulse timing. Locate TX 2 and the first amber echo.'),
 ('R','Try 33 km at 10 kHz. Check the indicated range.'),
 ('aliasview prf','Choose PRF trade-off. Compare both limits at 10 and 5 kHz.')],
'Velocity folding': [
 ('v','At 2 kHz, compare +80 m/s with the indicated peak.'),
 ('v','Alternate −20 and +80 m/s. Compare the sampled phases.'),
 ('prf v','Set 4 kHz. Compare those same two speeds again.')],
'Ambiguity surface': [
 ('mode','Choose 3D surface. Drag the plot to inspect the ridge.'),
 ('mode dop','Choose Cuts first. Move Doppler cut from 0 to 2 and follow the peak.'),
 ('a mode','Choose Phase code and 3D surface. Compare off-centre peaks.')],
'Sampling and leakage': [
 ('tone adc','Use an 8 MHz tone at 12 MS/s. Locate the spectrum peak.'),
 ('bits','Reduce to 3 bits and look for extra peaks.'),
 ('tone window','Set 4.3 MHz. Switch windows and compare the sidelobes.')],
'Follow the receiver': [
 ('noise stage','Raise noise, then compare Channel and Receiver. Look at the baseline.'),
 ('stage cell','Compare Matched filter and Detection near cell 297 (3.71 km).'),
 ('stage','Choose Tracking. Look for a track ID across successive times.')],
'Slice the data cube': [
 ('layout','Choose Pulse × range. Locate a bright vertical stripe.'),
 ('layout cell','Select Slow time. Compare cells 297 and 500.'),
 ('layout','Choose Range–Doppler. Read the speed at the bright return.')],
'Coherence and migration': [
 ('B n','Set 100 MHz and 128 pulses. Read displacement in cells.'),
 ('prf','Reduce to 2 kHz. Count the cells crossed during the record.'),
 ('window','Compare both windows. Check peak width and sidelobes.')],
'Thermal noise': [
 ('B','Try 6 then 12 MHz. Keep gain fixed and read thermal power.'),
 ('gain','Inspect the output line. Change gain and compare the input line.'),
 ('noise','Move measured noise below the output line. Check the noise figure.')],
'Detection by trial': [
 ('trials','Start with 100 trials. Record the false-alarm rate.'),
 ('trials','Increase to 50,000. Compare measured and theoretical Pfa.'),
 ('snr','Raise SNR at fixed threshold. Watch which distribution shifts.')],
'Adaptive thresholding': [
 ('cell','Inspect cell 297. Find the guard and reference cells.'),
 ('margin','Raise the margin. Watch the limit pass the test cell.'),
 ('cell','Compare cell 297 with cell 100. Watch the local threshold.')],
'Moving backgrounds': [
 ('spread drift filter','Set spread and drift to zero. Enable MTI and inspect zero speed.'),
 ('kind spread','Choose Weather and 5 m/s spread. Watch the residual.'),
 ('v','Set the displayed blind speed with MTI on. Inspect the notch.')],
'Aperture and angle': [
 ('aperture pattern','In Angular cut, try 1 then 2 m. Compare the central width.'),
 ('f','Double the carrier frequency. Watch beamwidth.'),
 ('pol','Rotate to 60°. Read the polarization loss.')],
'Phased arrays': [
 ('elements','In Angular cut, compare 4 and 16 elements. Check beamwidth.'),
 ('spacing','Try 1.2 wavelengths. Look for another full-height peak.'),
 ('steer scan','Steer to 55°. Compare the two scanning modes.')],
'Horizon and reflections': [
 ('ridge','Raise the ridge. Stop when the clearance turns negative.'),
 ('k','Change the radius factor. Compare horizon and clearance.'),
 ('reflect f','Set reflection to zero. Change frequency and restore reflection.')],
'Tracking uncertainty': [
 ('frame','Move beyond frame 25. Watch the track lag during the turn.'),
 ('q','Raise acceleration uncertainty. Compare the lag and jitter.'),
 ('bias','Add a sensor offset. Check whether truth stays inside the ellipse.')],
'Repeatable experiments': [
 ('cut','Start at 4 noise units. Save the detection and false-alarm rates.'),
 ('cut','Use Sweep on Threshold. Compare detection and false-alarm rates.'),
 ('seed','Change only the seed. Compare saved runs for random variation.')],
'Follow the pulse train': [
 ('path','Set 100 µs. Locate both numbered pulses.'),
 ('path','Enter 120 µs and check which echo arrives.'),
 ('camera prf','Choose Follow pulse. Reduce PRF and inspect pulse spacing.')],
'Math studio': [
 ('angle','Rotate to 90°. Watch the I and Q values.'),
 ('ratio','Compare power ratios 2 and 4. Check amplitude.'),
 ('ratio','Enter 0.5. Read the sign of the dB value.')],
'Predict both aliases': [
 ('R prf','Predict the reading for 33 km at 10 kHz before adjusting.'),
 ('R','Enter 33 km and inspect both selected markers.'),
 ('prf','Reduce to 2 kHz. Watch which speed branch is reported.')],
'One echo through the chain': [
 ('stage2 bits','Choose Quantized. Compare 12 and 3 bits.'),
 ('stage2 bypass','Choose Correlation. Bypass the matched filter and compare.'),
 ('bypass stage2 cell','Restore None. Inspect Doppler FFT at cell 297.')],
'Fair waveform trials': [
 ('balance','Choose Equal peak. Compare energy for both bursts.'),
 ('balance','Switch to Equal energy. Check peak voltage and energy.'),
 ('balance a b','Use Equal duration. Compare Gaussian and Polyphase sidelobes.')],
'Beyond a linear sweep': [
 ('view','Use Spectrum. Compare Gaussian and rectangular widths.'),
 ('view a b','Choose Signal. Compare Multitone and OFDM peaks.'),
 ('view a b','Choose Correlation. Compare Hyperbolic FM and Seeded noise.')],
'Phase without a turn counter': [
 ('mm','Compare 1 and 7.25 mm at 24 GHz. Check the phase.'),
 ('f','Double the frequency. Watch the repeat distance.'),
 ('mm','Move the marker across two wraps. Compare equivalent phases.')],
'Spatial aliases': [
 ('spacing','Start at 0.5 wavelengths. Count full-height peaks.'),
 ('spacing','Increase to 1.2. Look for an equal-height peak.'),
 ('elements','Add elements at fixed pitch. Compare the two peaks.')],
'Slope and motion': [
 ('v','Compare +8 and −8 m/s. Look for the sign change in range error.'),
 ('sweep','Lengthen the ramp. Compare single and paired estimates.'),
 ('sweep v','Check 1 and 5 ms at +8 m/s against Altitude during descent.')],
'Build a Fourier coefficient': [
 ('binindex tone','Use bin 32 with a 3 MHz tone. Inspect the vector endpoint.'),
 ('binindex','Move to bin 31. Compare the final magnitude.'),
 ('tone keep','Set 3.13 MHz. Add bins and watch reconstruction error.')],
'Explore a receiver volume': [
 ('slice3 cell3','Choose Pulse × receiver at delay 23. Locate the selected point.'),
 ('channel','Change receiver. Follow the phase in the readout.'),
 ('slice3 cell3','Choose Doppler × angle. Compare cells 23 and 44.')],
'From samples to probability': [
 ('distribution','Choose Gaussian voltage. Find the centre of the histogram.'),
 ('distribution','Choose Rayleigh magnitude. Check the negative half of the axis.'),
 ('distribution cut','Choose Exponential power. Compare the fraction above 1 with exp(−1).')],
'Fluctuating reflectors': [
 ('fluctuation','Choose One draw per dwell. Record detection probability.'),
 ('pulses2 fluctuation','Increase pulses, then compare independent draws per pulse.'),
 ('trials','Increase trials. Watch the confidence band narrow.')],
'Beamforming weights': [
 ('elements taper','Start with 16 elements and Uniform. Inspect the smaller peaks.'),
 ('taper','Choose Hann. Compare sidelobes and central width.'),
 ('spacing','Increase pitch. Check for another full-height peak.')],
'Replay a recording': [
 ('frame','Use early frames to compare reference and measured range.'),
 ('frame','Move past a range jump. Check the residual below.'),
 ('frame','Use Import CSV to change recordings, then replay the samples.')]
}

# The comparison variable stays in focus through the prediction and worked
# example. The final investigation can ask for a different independent variable.
CASES={
'Hover over a landing pad':('Compare the dip between 4 and 4.4 m.', 'sep','Restore 600 MHz. Reduce separation until the dip disappears.'),
'Air-to-air closure':('Compare the pulsed peak with the true speed marker.', 'prf','Find where the pulsed speed changes sign.'),
'Weather volume':('Compare true and indicated rain range.', 'compare spread','Choose Speed. Vary spread and compare the peak width.'),
'Airborne traffic picture':('Watch the dip between the two chirp peaks.', 'B compare','Recover the dip, then compare both returns in Speed view.'),
'Ocean surface':('Compare the width and centre of the speed response.', 'spread slow','In Speed view, vary spread, then observation duration.'),
'Hover calibration':('Compare the peak width with the 30 cm gap.', 'B','Vary span and watch the two peaks separate.'),
'Altitude during descent':('Compare the upper and lower range estimates.', 'v','At 5 ms reverse closing speed. Check which bias reverses.'),
'Deck clearance':('Look for the valley between the two surfaces.', 'sep','Restore 800 MHz. Change the gap and compare the peaks.'),
'Slow airborne drift':('Compare the speed bin and horizontal axis scales.', 'spread slow','Add 0.3 m/s spread. Compare short and long records.'),
'Closest approach':('Watch the slope around zero closing speed.', 'offset','Compare the speed one second either side of the crossing.'),
'Airframe vibration':('Compare recovered motion with the true displacement.', 'remove snr','Restore subtraction. Vary SNR and compare RMS error.'),
'Airborne altimetry':('Compare leading-edge and peak errors.', 'seed','Vary the seed. Compare how much each estimate shifts.'),
'Buried interface':('Compare actual depth and corrected depth.', 'assumed attenuation','Match permittivity at 9. Raise loss and watch the peak height.'),
'Crop canopy':('Watch how much soil power reaches the sensor.', 'tau eps','Compare soil permittivity changes at two canopy depths.'),
'Airborne beat map':('Look for separate speeds at the same range.', 'second','With zero gap, set both speeds to 7 m/s. Count peaks.'),
'Rain velocity spectrum':('Compare the measured mean with the population speed.', 'prf looks','Raise PRF, then increase looks. Compare mean and scatter.'),
'Synthetic aperture':('Watch the width of the focused response.', 'ap samples','Restore 8 m. Reduce sample count and check for false peaks.'),
'Bistatic timing':('Follow both ellipse intersections.', 'baseline','Vary the baseline. Check whether mirror symmetry persists.'),
'Two noisy sensors':('Compare predicted deviation and actual RMS error.', 'bias','Compare equal and weighted estimates at 0 and 30 m bias.'),
'Capstone • defend a choice':('Check both range and speed against their true values.', 'B','At 5 kHz reduce bandwidth. Check if both surfaces still resolve.')
}

def recommendation(lesson,step):
    if step>=len(lesson['steps']) or lesson['version']=='Custom':
        return (), ''
    title=lesson['title']
    if 'story' in lesson:
        change=lesson['story']['change']
        watch,follow,investigate=CASES[title]
        if step==5:return tuple(follow.split()),investigate
        keys=tuple(k for k,x in change.items() if lesson['start'][k]!=x)
        def fmt(v):
            return f'{v:g}' if isinstance(v,(int,float)) else str(v)
        targets='   ·   '.join((f'{i}. ' if len(keys)>1 else '')+
                               f"{fmt(lesson['start'][k])} → {fmt(change[k])}"
                               for i,k in enumerate(keys,1))
        cues=['Start at the baseline. ','Keep other settings fixed. ','Predict first. ','Compare both settings. ','Check the result. ']
        return keys,'Compare   '+targets+'\n'+cues[step]+watch
    keys,note=STEPS[title][step]
    return tuple(keys.split()),note


