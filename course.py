"""Course authoring data. Each lesson names an experiment and its initial settings."""
from labs import defaults

LESSONS=[]
def add(version,title,lab,goal,idea,formula,advanced,steps,question,correct,wrong,why,**params):
    start=defaults(lab)
    start.update(params)
    LESSONS.append(dict(version=version,title=title,lab=lab,goal=goal,idea=idea,formula=formula,
        advanced=advanced,steps=steps.split('|'),question=question,correct=correct,wrong=wrong,why=why,start=start))

add('1.2','A pulse in flight','flight','Measure distance with a clock.',
    'A transmitter launches a burst. A small part scatters from the object and reaches the receiver. The clock measures both legs. Drag Travel to walk beside the pulse.',
    'R = cτ / 2     •     λ = c / f',
    'Use c ≈ 300 m/µs in air. Integrating constant speed over the delay τ gives 2R. At 3 GHz each cycle spans 10 cm. The animation assumes a stationary point reflector and scales time for visibility.',
    'Freeze at 60 µs. Which end of the path is the pulse at?|Advance to 120 µs. Read the returned distance.|Double carrier frequency. Compare wavelength and arrival time.',
    'An echo arrives after 40 µs. How far away is the reflector?','6 km','12 km','Light covers 12 km in 40 µs. Half of that distance is the return leg.')
add('1.3','Power and distance','power','Explain why weak echoes disappear.',
    'Energy spreads on the way out and again on the way back. Cross section σ describes how strongly an object scatters toward the receiver. A larger physical outline need not produce a larger σ.',
    'Pᵣ = PₜG²λ²σ / [(4π)³R⁴]     •     SNR = Pᵣ / N',
    'Transmit flux is PₜG/(4πR²). Multiply by σ/(4πR²) then by receive area Gλ²/(4π). Use linear gain and metres. dBm is 10 log₁₀(P/1 mW). Subtract noise in dBm to get SNR in dB. Losses are unity here.',
    'Record the result at 9 km, then 18 km.|Increase cross section tenfold. Compare the dB change.|Switch the power axis to mW and inspect the near end.',
    'How much power remains at twice the distance?','1/16','1/4','Two inverse-square factors give 2⁻⁴, about −12 dB.')
add('1.4','Transmit and listen','timing','Distinguish pulse duration from repetition interval.',
    'Each burst carries energy. A shared antenna may leave its receiver blanked during transmission. A nearby echo can overlap the outgoing pulse. Later echoes can also coincide with the next burst.',
    'PRI = 1/PRF     •     D = τₚ × PRF     •     E = Pₚτₚ     •     Pavg = DPₚ',
    'The usual cτₚ/2 minimum is the range where the leading edge clears transmission. Shorter delays may still return partial energy. This model assumes immediate switching and rectangular pulses.',
    'Set range to 0.15 km with a 2 µs pulse. Inspect overlap.|Choose separate antennas to remove idealized blanking.|Double width while holding peak power constant.',
    'At 10 kHz, how long is the interval between pulse starts?','100 µs','10 µs','The reciprocal of 10,000 per second is 0.0001 s.',R=.15)
add('1.5','Two close echoes','resolution','Separate resolution, sample spacing and accuracy.',
    'Two point reflectors can make one broad response. A matched filter slides a replica along the recording and measures similarity. The chirp changes frequency through time, so a shifted replica loses alignment quickly.',
    'ΔRplain = cτₚ/2     •     ΔRchirp ≈ c/(2B)',
    'The rectangular correlation is triangular. An LFM overlap of duration T−|τ| has a sinc factor with frequency mismatch Bτ/T. The displayed pair uses quadrature addition. High BT supports compression. Accuracy concerns error on one estimate, while sampling sets the display grid.',
    'Start with a 100 m pair. Count visible peaks.|Reduce bandwidth from 6 to 1 MHz. Inspect the sidelobes.|Lengthen the pulse. Which response keeps its narrow centre?',
    'Which nominal bandwidth gives 15 m resolution?','10 MHz','1 MHz','Using 300 million m/s divided by twice 10 million Hz gives 15 m.')
add('1.6','Waveform designer','wave','Read phase, frequency, spectrum and correlation together.',
    'A finite rectangular burst has a constant envelope and phase. Linear FM sweeps frequency. A phase code flips signs between chips. Each creates a distinctive response to timing error.',
    's(t) = exp[jφ(t)]     •     fᵢ = (dφ/dt)/(2π)',
    'Complex baseband removes the RF carrier. A seven-chip Barker code produces phase jumps, so frequency spikes at transitions depend on sampling. The stepped signal uses eight phase-continuous tones. The compressed-echo view adds two envelope magnitudes with a 0.35-window delay.',
    'Compare phase and frequency for LFM and rectangular.|Set B to Phase code and inspect correlation sidelobes.|Try nonlinear FM and stepped frequency. Look for repeated structure.',
    'Which display measures similarity to a delayed copy?','Correlation','Instantaneous frequency','A zero-Doppler matched filter gives the autocorrelation of an isolated echo.')
add('1.6','Continuous and swept signals','wave','Explain the role of a ramp in ranging.',
    'A continuous tone gives a Doppler beat from motion. It has no timing mark for unique delay. A ramp gives different frequencies to different transmit times. Mixing the current ramp with a delayed copy creates a beat.',
    'S = B/T     •     fbeat,up = Sτ − fD     •     fbeat,down = −Sτ − fD',
    'These signs assume transmit times conjugate receive and positive closing Doppler. The difference of signed beats isolates delay. Their sum gives −2fD. A single LFM pulse and one FMCW ramp can share an envelope. Repetition and receiver processing differ.',
    'Compare CW with FMCW using Frequency.|Replace CW with Triangle FMCW. Identify both slopes.|Inspect Spectrum. A finite observation broadens a pure tone.',
    'What does a single unmodulated CW tone lack?','An absolute delay marker','Sensitivity to motion','A phase offset repeats every cycle and cannot label a unique propagation time.',a='CW',b='FMCW',view='Frequency')
add('1.7','Radial motion','doppler','Project motion onto the line of sight.',
    'A changing round trip rotates complex phase. The I and Q traces are perpendicular components of a rotating vector. Tangential motion produces zero instantaneous range rate.',
    'vᵣ = v cos θ     •     fD = 2vᵣ/λ     •     Δv = λ PRF/(2N)',
    'A change of λ/2 in range changes round-trip phase by 2π. Sampling at pulse starts gives phase increment 2πfD/PRF. N samples span an effective coherent duration N/PRF.',
    'Set the motion angle to 90°. Inspect Q.|Continue to 180°. Watch the sign of the spectral peak.|Double the pulse count and compare the bin spacing.',
    'Which motion gives zero instantaneous Doppler?','Across the line of sight','Straight toward the sensor','Only the radial projection contributes in this point-target model.')
add('1.8','The misplaced echo','fold','Explain why 18 km can look like 3 km.',
    'Identical pulses carry no unique number. A receiver timing from the latest transmission cannot tell how many whole intervals an echo spent in flight. The orange trace begins at the first physical arrival.',
    'Rᵤ = c/(2 PRF)     •     Rshown = R mod Rᵤ',
    'Write τ = k PRI + ε, with 0 ≤ ε < PRI. The reported range is cε/2. At 18 km, τ = 120 µs. A 100 µs PRI leaves 20 µs. The folding plot assumes identical pulses and ignores blanking.',
    'Find the second transmission before the first echo.|Set range to 33 km. Predict the indicated range first.|Choose True vs indicated, then PRF trade-off. Halve PRF and compare both limits.',
    'At 10 kHz where does a 32 km echo appear?','2 km','17 km','Each interval accounts for 15 km. Subtract two whole intervals from 32 km.')
add('1.8','Velocity folding','velocity','Identify velocity aliases from sampled phase.',
    'Phase samples cannot reveal whole turns between pulses. A rapidly closing object can appear to recede. The displayed interval includes its negative edge and excludes its positive edge.',
    'vmax = λ PRF / 4     •     valias = (v + vmax) mod (2vmax) − vmax',
    'Complex sampling admits frequencies from −PRF/2 up to PRF/2. Substitute 2v/λ. Raising PRF expands this interval but shortens the available echo delay. Their product Rᵤvmax is cλ/8.',
    'At 3 GHz and 2 kHz predict where +80 m/s lands.|Compare −20 m/s and +80 m/s at identical settings.|Double PRF and check whether the two are distinguishable.',
    'Will adding more pulses at the same PRF remove aliasing?','No, it refines the bin spacing','Yes, it expands the interval','Sample spacing fixes the aliases. Extra samples refine the spectral estimate.',prf=2)
add('1.9','Ambiguity surface','ambiguity','Locate the response to simultaneous delay and frequency errors.',
    'A matched filter can partially match a copy with both a time shift and a frequency shift. The origin is a perfect match. A tilted ridge means a Doppler error can move the best timing estimate.',
    'χ(τ,ν) = ∫ s(t)s*(t−τ) exp(j2πνt) dt',
    'The display uses the magnitude divided by signal energy. Normalized coordinates divide lag by duration and multiply Doppler by duration. A 256-sample finite window and 65 frequency trials approximate the integral. This is a single-window response, distinct from PRF folding.',
    'Rotate the 3D surface by dragging.|Select Cuts. Compare zero Doppler with two cycles per pulse.|Switch to Phase code and compare the ridge and off-centre peaks.',
    'Where is the normalized self-match always maximal?','Zero delay and Doppler','At one pulse of delay','At zero shift the integral is the signal energy. Other shifts cannot exceed it.',mode='3D surface')
add('2.0','Sampling and leakage','adc','Distinguish digitizer aliasing from spectral leakage.',
    'Sampling fixes when voltages are measured. Quantization limits their possible values. A finite record that ends between cycles spreads energy among FFT bins.',
    'fs > 2fmax     •     Δf = fs/N     •     levels = 2ᵇ',
    'For a real sinusoid, folding into the first Nyquist interval gives |((f+fs/2) mod fs)−fs/2|. A Hann taper suppresses distant sidelobes while broadening the central peak. The quantizer spans −1 to +1.',
    'Sample an 8 MHz tone at 12 MHz.|Reduce the converter to 3 bits and inspect new spectral components.|Compare both windows at 4.3 MHz.',
    'Where does an 8 MHz tone appear at 12 MS/s?','4 MHz','8 MHz','The sampled real signal aliases about the 6 MHz Nyquist edge.')
add('2.0','Follow the receiver','chain','Trace one echo from transmission to association.',
    'Step through the stage menu. The channel adds delayed copies and clutter. The receiver adds noise. I/Q stores the complex voltage. Compression produces range cells. Doppler processing tests phase rates across pulses.',
    'y[k] = Σ x[n] s*[n−k] / Σ |s[n]|²',
    'A frequency-domain implementation multiplies by the conjugate spectrum before inverse FFT. This snapshot uses 32 pulses, 12 MS/s and 8 kHz PRF. Receiver and I/Q show the same complex array. Tracking advances six more dwells.',
    'Compare Channel with Receiver after raising noise.|Find cell 297 in Matched filter and Detection.|Inspect Tracking and identify a persistent ID.',
    'What does the matched filter compare with each delay?','A transmitted replica','An unrelated noise record','Conjugation aligns a matching complex echo so its samples add coherently.',noise=-98)
add('2.1','Slice the data cube','cube','Distinguish fast time, slow time and spatial channels.',
    'Each row is one pulse. Columns store fast-time samples or compressed range cells. A column across pulses gives slow time. Multiple receiver elements would add a spatial axis. This example has one channel.',
    'ΔRsample = c/(2fs)     •     ΔfD = PRF/N',
    'The display uses 800 range cells, 32 pulses and one channel. Fast time shows raw samples. Slow time uses a compressed bin. The Doppler transform acts down columns with a Hann window. FFT shift centres zero speed.',
    'Inspect Pulse × range. Locate the vertical echo stripe.|Select Slow time at cell 297. Compare a distant cell.|Open Range–Doppler and locate the target speed.',
    'Which dimension encodes phase from pulse to pulse?','Slow time','Fast time','Fast time records delay within a pulse interval.',noise=-98)
add('2.1','Coherence and migration','migration','Balance observation duration and motion between cells.',
    'A longer coherent record separates nearby frequencies. Meanwhile a moving object may leave its original range cell. Integration at one fixed delay then misses part of the signal.',
    'CPI = N/PRF     •     cells ≈ v × CPI / ΔR',
    'The upper curve uses actual sample times ending at (N−1)/PRF. The lower FFT assumes perfect range alignment. It isolates window effects and omits migration loss. Ideal coherent SNR gain for independent noise is N before taper loss.',
    'Set bandwidth to 100 MHz and 128 pulses.|Reduce PRF to 2 kHz. Count crossed cells.|Switch windows. Compare central width and sidelobes.',
    'What happens to displacement in cells when bandwidth doubles?','It doubles','It halves','The same physical motion spans twice as many finer cells.',f=3,n=128,B=100)
add('2.2','Thermal noise','thermal','Relate bandwidth and temperature to noise.',
    'Random thermal motion contributes noise throughout the receiver band. At room temperature a matched input delivers about −174 dBm per hertz. Wider bandwidth admits more of it.',
    'N = kTB     •     NFdB = Nout,dBm − GdB − Nin,dBm',
    'Boltzmann constant k ≈ 1.38 × 10⁻²³ J/K. Equivalent noise bandwidth integrates the squared filter response relative to its peak. Interpret Noise here as measured output noise and Gain as receiver power gain.',
    'Hold gain fixed. Double bandwidth.|Read the output trace for zero added noise.|Set measured noise below this line. Explain the warning.',
    'Doubling equivalent noise bandwidth adds approximately…','3 dB','6 dB','Noise power doubles and 10 log₁₀(2) ≈ 3.',noise=-73)
add('2.2','Detection by trial','roc','Estimate detection and false-alarm probabilities.',
    'Noise alone sometimes crosses a threshold. Lowering it also recovers weaker echoes. The ROC traces detection probability against false-alarm probability while the threshold varies.',
    'Pfa = exp(−η)     •     Pd = hits / signal trials',
    'Unit-mean noise power from circular complex Gaussian voltage is exponential. Integrating its density above η yields the formula. A deterministic signal shifts the complex mean. Each Monte Carlo fraction has standard error √[p(1−p)/N].',
    'Start with 100 trials and record false alarms.|Increase to 50,000 and compare theory.|Raise SNR without moving the threshold. Which distribution moves?',
    'Which event defines a false alarm?','Noise alone crosses the threshold','A real signal falls below it','A missed signal counts toward the miss rate.',trials=100)
add('2.3','Adaptive thresholding','cfar','Inspect a cell-averaging detector.',
    'A local estimate follows changing background strength. Reference cells estimate power. Guard cells separate the test cell from nearby signal leakage.',
    'T = α × mean(reference power)     •     α = 10^(margin/10)',
    'Average 16 reference cells on each side in linear power. Skip four guards on each side. Maxima across Doppler and correlated matched-filter cells violate the independent exponential assumption, so the margin is illustrative.',
    'Look at cell 297 and its neighbours.|Raise the margin until the test falls below threshold.|Move the cell near strong clutter and compare limits.',
    'Why exclude guard cells?','To reduce self-contamination','To increase the sampling rate','Echo energy leaking into references inflates the local threshold.',noise=-98)
add('2.3','Moving backgrounds','mti','Explore cancellation and blind speeds.',
    'Clutter is the combined return of many scatterers. A two-pulse canceller subtracts adjacent pulses. Constant returns vanish while fluctuating backgrounds leave residual energy.',
    '|H(f)| = 2 |sin(πf/PRF)|     •     vblind = kλ PRF/2',
    'Subtracting a delayed sequence multiplies its spectrum by 1−exp(−j2πf/PRF). Every integer multiple of PRF is a null. The three backgrounds scale a Gaussian velocity spread by 0.2, 1 and 3.',
    'Set spread and drift to zero, then enable cancellation.|Try Weather with spread 5 m/s.|Move the target to the first blind speed and inspect the residual.',
    'Does a moving reflector always survive subtraction?','No, equal sampled phases cancel','Yes, every moving object survives','An integer phase turn between pulses looks stationary.',prf=2,n=128)

add('2.4','Aperture and angle','dish','Connect aperture size to angular discrimination.',
    'Fields from across an aperture reinforce near boresight. Away from it, phase differences cause cancellations and sidelobes. A narrower main beam separates closer directions. Misaligned polarization reduces received power.',
    'HPBW ≈ 0.886 λ/D radians     •     polarization power = cos² ψ',
    'A uniformly illuminated rectangular aperture has a sinc field cut. Squared magnitude gives power. Half-power points bound the full 3 dB width. The surface multiplies two principal cuts. Real illumination and element patterns change directivity.',
    'Double the aperture in Angular cut.|Double frequency and inspect the main beam.|Rotate polarization by 60°. Read the loss.',
    'At fixed wavelength, doubling a large aperture approximately…','Halves beamwidth','Doubles beamwidth','Width varies as wavelength divided by physical aperture.',pattern='Angular cut')
add('2.5','Phased arrays','array','Steer with phase and recognize spatial undersampling.',
    'Fields from regularly spaced radiators add as vectors. A phase ramp aligns them along a chosen direction. Wide spacing can also line up phases in another direction, creating a grating lobe.',
    'AF = |Σ exp[j2πnd(sin θ−sin θ₀)/λ]| / N',
    'Adding one element adds a constant phase increment at fixed angle. Equal peaks occur at integer cycles of that increment. Mechanical scanning rotates the angle frame. The educational planar surface multiplies identical cuts without an element pattern.',
    'Compare 4 and 16 elements in Angular cut.|Set pitch to 1.2 wavelengths and locate duplicate peaks.|Compare mechanical rotation with electronic steering at 55°.',
    'What causes grating lobes?','Repeated spatial phase alignment','Receiver thermal noise','Different directions can produce identical sampled phase increments.',pattern='Angular cut')
add('2.6','Horizon and reflections','earth','Separate geometric obstruction from fading.',
    'A straight ray can meet terrain or the curved Earth. Refraction changes the effective curvature. A reflected ray can reinforce or oppose the direct field even when the geometric path is clear.',
    'dh ≈ √(2kRₑh₁) + √(2kRₑh₂)     •     rain loss = 2αR',
    'The upper plot uses parabolic Earth bulge with effective radius kRₑ. The independent lower plot uses the image method on a flat ground plane with phase reversal. α is a user-supplied one-way attenuation, with no frequency-dependent rain database. Clearance excludes Fresnel margins.',
    'Raise the ridge until clearance changes sign.|Change the effective Earth factor.|Set reflection to zero. Change carrier and restore reflection to see interference.',
    'Can a clear path still have low received power?','Yes, fields can cancel','No, clearance guarantees a strong return','Direct and reflected electric fields add with phase.')
add('2.7','Tracking uncertainty','track','Distinguish noisy observations from a filtered estimate.',
    'The predictor carries position and velocity forward. A measurement corrects the prediction. Larger assumed maneuver uncertainty gives observations more influence. A persistent bias can remain even after smoothing.',
    'x⁻ = Fx     •     K = P⁻Hᵀ(HP⁻Hᵀ + R)⁻¹     •     x⁺ = x⁻ + K(z − Hx⁻)',
    'The state contains east, north and their velocities in one-second steps. Independent acceleration noise drives the covariance. The ellipse uses the 95% two-dimensional χ² contour. Its interpretation relies on unbiased noise and an adequate model. Sandbox track initiation uses a separate alpha-beta filter.',
    'Advance past frame 25, where the object begins to turn.|Increase acceleration uncertainty. Compare lag and jitter.|Add bias. Does the ellipse reliably cover truth?',
    'What can averaging fail to remove?','A constant sensor offset','Independent zero-mean fluctuations in the long-run mean','A constant bias shifts every measurement the same way.')

CASES=[
('Hover over a landing pad','Separate two stationary obstacles 0.4 m apart from a few metres away.','FMCW','CW',.004,0,.4,600,77,'Range','A 600 MHz ramp has 0.25 m nominal resolution. Pure CW lacks an absolute delay reference. Consider leakage near zero beat.'),
('Air-to-air closure','Measure air-to-air closing speed when distance is irrelevant.','CW','Rectangular',.08,28,4,10,24,'Speed','CW directly measures the frequency shift without pulse timing. Multiple aircraft would create association ambiguity.'),
('Weather volume','Locate a broad moving rain cell and estimate its mean motion.','LFM chirp','CW',12,12,150,2,3,'Both','A timed chirp tags range and supports coherent phase measurements. Switch to Speed and vary spread to model a distribution.'),
('Airborne traffic picture','Distinguish two returns separated by 80 m and inspect velocity folding.','LFM chirp','Rectangular',9,65,80,6,3,'Both','The chirp gives about 25 m nominal resolution. A 2 µs plain pulse spans 300 m. Check the PRF interval separately.'),
('Ocean surface','Compare motion in a selected surface patch against distributed clutter.','LFM chirp','CW',4,4,75,5,5,'Both','A pulsed chirp localizes a range patch. Pure CW collects motion along the illuminated path. Try the Moving backgrounds lesson for cancellation.'),
('Hover calibration','Distinguish reflectors 30 cm apart under stationary conditions.','Stepped frequency','Rectangular',.01,0,.3,800,10,'Range','Coherent frequency steps synthesize a wide span. The ideal envelope omits periodic replicas from discrete steps. Motion can spoil phase coherence.'),
('Altitude during descent','Measure altitude during descent while separating a velocity offset.','Triangle FMCW','FMCW',.12,8,2,200,24,'Both','Opposite slopes allow cancellation of a constant Doppler term when paired correctly. A single ramp has a range bias.'),
('Deck clearance','Measure a slowly changing deck surface over a short range.','FMCW','CW',.006,0,.25,800,24,'Range','A ramp converts delay into beat frequency. Deck echoes and near-field leakage need separate treatment.'),
('Slow airborne drift','Measure subtle changes in speed at a known location.','CW','LFM chirp',.015,1.2,1,20,24,'Speed','CW provides a simple phase history. A longer record gives smaller Doppler bins. A chirp is useful if range separation matters.')]
for name,task,a,b,r,v,sep,B,f,measure,why in CASES:
    add('2.8',name,'mission',task,
        'Predict a waveform and write your reasoning in the notebook. Compare the pair under identical conditions. Change one assumption and ask whether your choice still holds.',
        'ΔR ≈ c/(2B)     •     Δv ≈ λ/(2Tobs)     •     ramp error = −cfD/(2S)',
        'This comparison uses ideal envelope widths and constant speed. Both shows range curves with velocity readouts. Speed shows broadened sinc responses. Pulsed signals fold at PRF. Swept continuous estimates assume an ideal beat receiver. Sensitivity, step replicas and multi-target pairing are outside this exercise.',
        'Write a prediction before inspecting alternatives.|Compare both candidates. Change the observation time or bandwidth.|Save a run, reverse the decision criterion and record a second run.',
        'Which starting choice fits the stated objective with the assumptions above?',a,b,why,
        a=a,b=b,R=r,v=v,sep=sep,B=B,f=f,compare=measure,span=max(1,sep*4),spread=0 if measure=='Speed' else 1)
add('2.9','Repeatable experiments','roc','Test whether an apparent improvement survives repeated trials.',
    'Keep a hypothesis, settings and observation together. Pair two trials with the same seed so the underlying samples match. Repeat with independent seeds before generalizing.',
    'SE(p̂) ≈ √[p̂(1−p̂)/N]',
    'At a fixed threshold, independent Bernoulli trials give variance p(1−p)/N. A zero count in finite trials does not prove zero probability. A sweep holds all other controls fixed.',
    'Save a hypothesis and run at threshold 4.|Sweep threshold and export the table.|Change the seed and compare saved runs in Notebook.',
    'How many trials reduce random standard error by half?','Four times as many','Twice as many','Standard error falls with the square root of the trial count.')
add('3.0','Capstone • defend a choice','mission','Document a waveform decision with evidence from at least two labs.',
    'An airborne radar needs distance and closing speed for two nearby surfaces. Decide which ambiguity, separation or observation limit most affects your measurement. State the assumptions you need.',
    'Rᵤ = c/(2 PRF)     •     vmax = λ PRF/4     •     ΔR ≈ c/(2B)',
    'Compare at fixed bandwidth and observation duration. Use The misplaced echo to check folding, then verify a second claim with Ambiguity surface or Detection by trial. Include a failure case and explain why an ideal response can mislead.',
    'Save two competing designs in Notebook.|Change one constraint and reproduce a failure in a second lab.|Export the notebook. Include trade-offs, evidence and a limitation.',
    'What supports a defensible comparison?','Matched assumptions and a measured failure case','One visually narrow peak','A narrow peak alone cannot reveal timing aliases, velocity sensitivity or noise performance.',R=18,v=80,sep=40,a='LFM chirp',b='Triangle FMCW',compare='Both')

GLOSSARY={
'ADC':'Analog-to-digital converter. Samples and quantizes voltage.',
'Alias':'A different physical input that gives identical discrete samples.',
'Ambiguity function':'Matched-filter response versus time and frequency shift.',
'Bandwidth':'Frequency span in hertz. Swept bandwidth and receiver noise bandwidth serve different purposes.',
'Beamwidth':'Angular separation between specified pattern levels, often half-power points.',
'CFAR':'Constant false alarm rate. Adapt the threshold from a background estimate under a statistical model.',
'Chirp':'A signal whose instantaneous frequency changes with time.',
'Clutter':'Unwanted scattered energy from surfaces or distributed objects.',
'Coherent processing interval':'Duration over which pulse phases are processed together.',
'Covariance':'Expected products of deviations. Diagonal entries are variances.',
'CW':'Continuous wave. An unbroken carrier, often used for speed measurement.',
'dBi':'Antenna gain in decibels relative to an isotropic radiator.',
'dBm':'10 log₁₀ of power in milliwatts.',
'Doppler':'Motion-induced frequency shift. Closing is positive in these labs.',
'FFT':'Fast Fourier transform. An algorithm to compute discrete frequency coefficients.',
'FMCW':'Frequency-modulated continuous wave. Compare the received ramp with a local copy.',
'I/Q':'In-phase and quadrature components of a complex sample.',
'LFM':'Linear frequency modulation. Frequency slope is constant over a ramp.',
'Matched filter':'Correlation with a known waveform. Maximizes output SNR in white noise.',
'MTI':'Moving target indication. Suppression of slowly varying background returns.',
'PRF / PRI':'Pulse repetition frequency in hertz and its reciprocal interval in seconds.',
'RCS':'Radar cross section. Equivalent scattering area in square metres.',
'Resolution':'Ability to distinguish nearby responses. Accuracy measures error relative to truth.',
'ROC':'Receiver operating characteristic. Detection probability versus false-alarm probability.',
'SNR':'Signal-to-noise power ratio. In decibels subtract noise dBm from signal dBm.'}



from briefs import BRIEFS

def lesson(version,title,lab,goal,idea,formula,analysis,steps,check,**config):
    add(version,title,lab,goal,idea,formula,analysis,steps,*check.split('|'),**config)

lesson('3.1','Follow the pulse train','propagate','Identify which burst caused each echo.',
 'Several pulses can be travelling at once. The outgoing fronts originate at the sensor and returning fronts originate at the reflector. Only the section of each wave intersecting the path is drawn.',
 'τ = 2R/c   •   launch time = (pulse number − 1)/PRF',
 'The animation exaggerates a narrow sector of a spherical front. It shows the first five paths in the timing chart. In the moving camera the latest pulse is held near the centre. The support of a real antenna limits the field of view.',
 'Run to 100 µs and freeze. Locate pulse 1 and pulse 2.|Predict the first arrival, then enter 120 µs.|Select Follow pulse and lower the PRF. Explain the changed spacing.',
 'What does an extra pulse in flight change?|The possible echo associations|The speed of light|Identical pulses repeat before earlier echoes have necessarily arrived.',path=0)
lesson('3.2','Math studio','math','Connect power, amplitude, angles and complex numbers.',
 'A complex sample is an arrow. Its horizontal and vertical coordinates are I and Q. Rotation changes both components without changing the length. Power is proportional to squared length.',
 'z = A(cos θ + j sin θ)     •     dB = 10 log₁₀(P₂/P₁) = 20 log₁₀(A₂/A₁)',
 'The two logarithmic forms agree when impedances are the same. The angle uses degrees in the controls and radians inside the trigonometric functions. The circular trace has unit magnitude independent of the power example.',
 'Rotate through 90°. Predict which component vanishes.|Change the power ratio from 2 to 4. Inspect the amplitude ratio.|Try a ratio below one. Explain the negative sign in decibels.',
 'If voltage doubles across the same impedance, power becomes…|Four times as large|Twice as large|Squaring a factor of two produces a power ratio of four.')
lesson('3.3','Predict both aliases','precision','Make a numerical prediction before reading the folded result.',
 'Two independent clocks matter. The gap between pulses limits delay measurement. The sampling of phase at pulse starts limits velocity measurement. Shortening the gap helps one measurement but restricts the other.',
 'Rᵤ = 150/PRFₖHz km     •     vmax = 75 PRFₖHz/fGHz m/s',
 'Use the positive remainder for range. Shift speed by vmax, take its remainder over 2vmax, then undo the shift. Perfectly repeatable measurements can still belong to the wrong branch.',
 'Write down the indicated range expected for 33 km at 10 kHz.|Enter 33 km. Compare both vertical markers with your prediction.|Reduce PRF to 2 kHz and explain why the sign of speed changes.',
 'Which can be wrong despite a stable indication?|Both range and speed|Only range|Both delay and phase have periodic sampling ambiguities.')
lesson('3.4','One echo through the chain','bench','Measure the cost of bypassing a receiver stage.',
 'Every stage processes the same complex dwell from the sandbox model. The range cell contains a real-valued index into complex data. The correlation peak reports similarity to the transmitted pulse.',
 'r[k] = I[k] + jQ[k]     •     quantizer step ≈ 2 × full scale / 2ᵇ',
 'Full scale is set by the largest magnitude of the dwell. A symmetric signed quantizer reserves zero. All transforms use the same sampled noise. The threshold counts cells, not independently associated targets.',
 'Inspect the quantized recording at 3 bits.|Compare correlation with and without the matched filter.|Restore the filter and inspect the velocity spectrum at cell 297.',
 'Which stage aligns energy from a coded echo?|Matched filter|Amplitude quantizer|Correlation compensates the known phase history.',noise=-98,clutter=-102,bits=12)
lesson('3.5','Fair waveform trials','paired','Separate the effect of pulse energy from waveform structure.',
 'Two echoes at 5 and 12 µs enter each receiver with identical complex noise. Each uses its own matched replica. The second echo has 30% of the first voltage. Energy and peak are reported in normalized units.',
 'E = Σ |s[n]|² Δt     •     output noise variance ∝ 1/E after amplitude normalization',
 'Equal energy rescales amplitude. Equal span and duration applies only to swept envelopes. For a finite baseband comparison the sample rate is 40 MHz and swept span is limited to 12 MHz. Tone counts and code lengths are fixed. Continuous waves are gated here.',
 'Compare the starting waveforms at equal peak amplitude.|Change to equal energy. Check both energy readouts.|Try Gaussian and polyphase signals at equal duration. Identify sidelobes.',
 'Does equal peak voltage imply equal energy?|Only if the integrated squared envelopes also agree|Always|A longer burst or a shaped envelope changes the integral.',snr=0)
lesson('3.5','Beyond a linear sweep','wave','Identify signal structure in time, spectrum and correlation.',
 'A Gaussian pulse smooths its edges. A polyphase code changes phase at chip boundaries. Multitone sums three carriers. The OFDM example places seven orthogonal tones within one symbol. Seeded noise repeats a known random phase code.',
 'Orthogonal spacing = 1/T     •     hyperbolic FM uses reciprocal instantaneous frequency',
 'The OFDM example is one deterministic symbol with no cyclic prefix. Seeded noise uses 32 random phase chips. The hyperbolic waveform is shifted to complex baseband. Instantaneous frequency is unreliable near amplitude nulls.',
 'Compare Gaussian and rectangular spectra.|Compare Multitone and OFDM in time. Inspect their peak amplitudes.|Compare Hyperbolic FM and Seeded noise correlations. Explain which features repeat.',
 'Why can evenly spaced tones be orthogonal?|Their phase differences complete whole cycles over the symbol|They share identical phase at every sample|Whole relative cycles integrate to zero over one full symbol.',a='Gaussian',view='Spectrum')
lesson('3.6','Phase without a turn counter','phasefold','Distinguish a wrapped phase from physical displacement.',
 'The receiver reads the angle of a rotating complex vector. A full revolution returns both I and Q to their starting values. No mark tells you how many turns occurred.',
 'Δφ = 4πΔR/λ     •     repeating distance = λ/2',
 'Phase unwrapping uses continuity between adjacent samples. Without additional information, changes larger than half a phase cycle per sample can select the wrong branch.',
 'At 24 GHz compare 1 mm with 7.25 mm.|Predict the result of doubling frequency.|Explain why a shorter wavelength gives both finer sensitivity and more wraps.',
 'How far apart are equivalent monostatic phase readings?|Half a wavelength|One full round-trip wavelength of physical travel|The round-trip path changes twice as fast as distance.',f=24)
lesson('3.6','Spatial aliases','samplearray','Find distinct directions producing the same sampled phase.',
 'The phase difference between neighbouring elements is measured modulo a complete turn. If the pitch is large, different arrival directions can yield the same sequence.',
 'Δφ = 2π(d/λ) sin θ',
 'A second direction occurs when the sine difference times normalized spacing is an integer. Half-wavelength spacing avoids interior grating lobes across full steering. The endfire boundaries can coincide.',
 'Inspect half-wavelength spacing.|Increase to 1.2 wavelengths. Find an equal-height peak.|Add more receivers at the same pitch. Does the false peak vanish?',
 'Does a larger element count alone eliminate spatial aliases?|No, spacing sets the repeated directions|Yes, every extra element removes one|Extra elements narrow all coherent lobes, including replicas.')
lesson('3.6','Slope and motion','coupling','Recover signed ramp contributions.',
 'A closing reflector reduces the positive beat on the upward ramp. On the downward ramp it drives the signed beat further negative. Subtracting the two signed readings removes the common Doppler contribution.',
 'f↑ = Sτ − fD     •     f↓ = −Sτ − fD     •     R = c(f↑−f↓)/(4S)',
 'These equations assume each delay is shorter than a ramp. The signed beat convention multiplies transmit by conjugate receive. Changing the convention reverses both signs.',
 'Compare motion toward and away at 8 m/s.|Increase ramp length. Inspect the single-slope error.|Return to Altitude during descent and compare the signed values.',
 'Which term cancels in the signed difference?|Doppler|Delay|The Doppler contribution has the same sign on both ramps.',R=.12,f=24,B=200,v=8)
lesson('3.7','Build a Fourier coefficient','fft','See the FFT as rotating vectors followed by addition.',
 'Each sample is multiplied by a rotating reference for a selected bin. The top trace follows the running sum. An aligned component builds up while unrelated rotations tend to cancel. The lower trace reconstructs the strongest bins.',
 'X[k] = Σ x[n] exp(−j2πkn/N)',
 'A real cosine contains two opposite frequency rotations. A real inverse transform reconstructs the conjugate partners. The reconstruction target includes any applied window. Changing Fourier bin changes the upper vector, while Retained bins controls reconstruction independently.',
 'Try a 3 MHz tone at 12 MS/s. Inspect bin 32.|Move one bin away and compare the final sum.|Try 3.13 MHz. Increase retained bins until the reconstruction improves.',
 'Why does an off-bin tone spread into nearby coefficients?|The finite record does not contain whole cycles|The FFT adds random noise|The truncated sinusoid projects onto several discrete basis vectors.',tone=3,binindex=32,window='Rectangular')
lesson('3.8','Explore a receiver volume','volume','Connect one complex sample to three axes.',
 'The wireframe contains 8 receivers, 16 pulse times and 64 delay cells. Two simulated returns have different directions, delays and phase rates. Drag to orbit. Move the three indices to inspect a sample and change the slice menu to look across an axis pair.',
 'x[a,p,k] ∝ exp(j2π(a d sin θ/λ + p fD / PRF))',
 'The first return occupies delay 23 and the second 44. The spatial and slow-time FFT view uses zero padding and shifted bin indices. Its axes represent spatial frequency and Doppler indices before angle calibration. Padding interpolates the display.',
 'Select cell 23 and inspect Pulse × receiver.|Move the receiver and compare the phase of I/Q.|Select Doppler × angle. Move to cell 44. Find the other spectral peak.',
 'Which coordinate measures the phase slope across the array?|Receiver index|Delay cell|The geometric phase changes with the receiver position.')
lesson('3.9','From samples to probability','stats','Derive three distributions from the same complex noise.',
 'Gaussian I and Q have zero mean and variance one half each. Their magnitude is nonnegative and follows a Rayleigh law. Squaring the magnitude produces exponential noise power.',
 'P = I² + Q²     •     F(x) = Pr(X ≤ x)',
 'The density integrates to one. The empirical CDF counts the fraction of samples at or below each point. Exponential power has mean and variance one for this normalization.',
 'Inspect Gaussian voltage and locate its centre.|Switch to magnitude. Explain the missing negative values.|Choose power and compare the fraction above 1 with exp(−1).',
 'Which value is exponentially distributed here?|Squared magnitude|In-phase voltage|A sum of two squared independent zero-mean Gaussian components gives scaled chi-square power.',cut=1)
lesson('3.9','Fluctuating reflectors','fluctuate','Compare repeated observations of stable and variable scatterers.',
 'A changing object can return less energy on one look than another. This experiment averages pulse powers before thresholding. A deep fade shared across a dwell can persist even after more pulses are collected.',
 'Average power = Σ |z|² / N     •     approximate 95% half-width = 1.96√[p(1−p)/M]',
 'Unit-mean exponential scattering power is sampled once per dwell or once per pulse. This illustrates slow and fast fluctuations. The interval is the normal approximation and is unreliable near zero or one.',
 'Set the scattering to one draw per dwell.|Increase pulse count and repeat with independent pulse draws.|Increase trials. Explain the distinction between model changes and sampling error.',
 'What does increasing trial count directly improve?|Precision of the estimated probability|Signal power per pulse|More trials reduce sampling error without changing the receiver.')

def scenario(ver,title,lab,goal,equation,detail,check,**config):
    c=BRIEFS[title]
    lesson(ver,title,lab,goal,c['scene'],equation,detail,'Read the scene.|Predict a result.|Test the technique.',check,**config)

scenario('4.0','Closest approach','rail','Explain a zero-speed reading from a moving aircraft.','R = √(d² + v²t²)     •     vclosing = −v²t/R','Assume a straight flight path, constant speed and a clock centred on the closest approach.','What vanishes at closest approach?|Range rate|Track speed|The aircraft moves perpendicular to the line of sight.',v=35)
scenario('4.0','Airframe vibration','breath','Recover relative motion smaller than a range cell.','x = λ unwrap(φ−φ₀)/(4π)','A unit moving phasor is added to a real constant background and circular Gaussian noise. The offset subtraction uses the known simulated background.','Why subtract the constant echo?|It moves the centre of rotation|It changes propagation speed|An offset complex circle distorts the measured angle.',f=24,snr=25)
scenario('4.0','Airborne altimetry','altimeter','Compare two estimators of the same arrival.','ΔR = c(τmeas − τref − τextra)/2','The plotted edge is a smooth transition with a decaying tail and independent noise. It is referenced to the known nominal flight-altitude delay.','Which error persists after averaging?|Uncorrected propagation delay|Independent zero-mean voltage noise in an average|A repeatable delay is a systematic offset.')
scenario('4.1','Buried interface','soil','Estimate depth when the wave slows inside a material.','v ≈ c/√εᵣ     •     depth = vτ/2','The pulse envelope is represented by an ideal sinc. Loss is a specified one-way dB rate. Boundary amplitude and frequency dispersion are omitted.','What does using air speed in a slower material do?|Overestimates depth|Underestimates depth|The measured time includes slower travel in the layer.',B=500)
scenario('4.2','Crop canopy','crop','Interpret polarization in a two-component scattering mixture.','T = exp(−2τ)     •     Pco = TΓ²cos²ψ + 0.08(1−T)','Γ is the normal-incidence magnitude reflection coefficient of soil. The cross term uses 0.005TΓ² + 0.045(1−T). These coefficients are illustrative.','Why compare polarization channels?|The components contribute in different proportions|One channel always gives exact moisture|A second mixture can help separate otherwise confounded causes.')
lesson('4.3','Beamforming weights','taper','Trade angular width for lower sidelobes.',
 'Large contributions near the ends of an aperture sharpen a peak but can leave relatively high sidelobes. Tapering reduces the edge contributions and broadens the central lobe.',
 'A(θ) = |Σ wₙ exp(jnΔφ)| / Σ wₙ',
 'The normalized peak stays at unity. Effective count (Σw)²/Σw² expresses the white-noise gain under independent equal sensor noise. The taper uses the interior of a Hann sequence.',
 'Inspect uniform weighting at 16 elements.|Change to Hann and compare sidelobes.|Increase spacing. Check whether taper removes exact aliases.',
 'Why does a taper reduce effective array size?|It gives outer elements smaller weights|It moves the elements inward|Weighting changes the contributions while geometry stays fixed.',elements=16)
scenario('4.4','Airborne beat map','auto','Separate reflectors using delay and motion.','ΔR = c/(2B)     •     Δv = λ/(2NT)','The synthetic frame has 64 ramps with 768 samples each. The fast-time beat contains delay minus Doppler. A positive closing velocity produces positive slow-time phase progression. The display retains the positive half of the beat spectrum.','How can equal-range objects separate here?|Different slow-time phase rates|Identical radial velocities|A second Fourier transform distinguishes different rates of phase rotation.',v=7,B=600,f=77,gap=2)
scenario('4.5','Rain velocity spectrum','weather','Estimate the centre and spread of a distributed echo.','μ = Σ vP / Σ P     •     σ² = Σ (v−μ)²P / Σ P','Each independent look sums 48 equal-amplitude scatterers with random phase. A Hann taper and finite record broaden the observed spectrum.','What remains after averaging many aliased spectra?|A folded distribution|The missing alias order|Averaging reduces variation but cannot restore the missing phase turns.',prf=2,f=3,v=12,spread=2,n=64)
scenario('4.6','Synthetic aperture','sar','Focus two stationary reflectors by compensating path phase.','I(x,y) = |Σ sᵢ(2Rᵢ/c) exp(j4πRᵢ/λ)|','Each pixel uses its exact geometric path and an ideal sinc range response. The centre slice is at 30 m. The displayed cross-range estimate uses a small-angle approximation.','What aligns a stationary point across the aperture?|Compensating the predicted phase at each position|Adding all uncorrected voltages|Phase changes with path length even for a fixed reflector.',B=300,f=3,gap=1)
scenario('4.7','Bistatic timing','bistatic','Read a passive measurement as an ellipse.','cΔτ = |T−P| + |P−R| − |T−R|','In this horizontal slice three aircraft share a common altitude. The transmitting aircraft sits at the origin. The two receivers sit at equal distances on opposite sides. Each measured delay uses the direct broadcast as its timing reference.','Why are there mirror solutions?|All three stations share a line|Both receivers are noiseless|Reflecting the object across that line preserves all three distances.')
scenario('4.8','Two noisy sensors','fusion','Compare uncertainty weighting with equal averaging.','wB = σA²/(σA² + σB²)     •     σf² = wBσB²','The model draws independent Gaussian errors. The weighted estimate minimizes variance under a sum-to-one constraint. Bias applies to the second sensor only.','When can uncertainty weighting fail?|When the precise sensor is biased|Whenever the variances differ|Variance alone does not describe systematic error.',sigma=20)
lesson('4.9','Replay a recording','replay','Distinguish measured samples from truth in a recorded sequence.',
 'The bundled CSV records matched detections from the synthetic sandbox. Samples from different aircraft can be consecutive. A jump between them is not a sudden acceleration. Use Run or the frame control to reveal successive measurements.',
 'e = Rmeasured − Rreference     •     RMS = √mean(e²)',
 'The record includes only associated returns. It cannot measure missed detections or false alarms. Import a CSV using the example header. A reference column is required. Imported values are retained in saved runs.',
 'Inspect early detections before the first jump.|Advance the replay and compare the residual plot with the range chart.|Export or import a recording and document the origin of its reference values.',
 'Can this file establish probability of detection?|No, missed opportunities are absent|Yes, divide matches by recorded rows|A probability estimate needs all eligible opportunities.',frame=1)
# Keep lesson IDs stable by using existing titles as SQLite keys.
cap=next(c for c in LESSONS if c['title'].startswith('Capstone'))
LESSONS.remove(cap)
cap['version']='5.0'
LESSONS.append(cap)
for c in LESSONS:
    story=BRIEFS.get(c['title'])
    if story:
        c['story']=story
        c['steps']=['What is happening?', 'Why is the measurement difficult?',story['predict'],
                    'How does the technique help?', 'What should you see?',story['task']]
        c['idea']=story['scene']


lesson('6.0','Aircraft motion and ground Doppler','ownship','Separate the aircraft’s own motion from a stationary ground return.',
 'The radar sits on the moving aircraft. A fixed ground point looks as though it approaches when the aircraft flies toward it. Use the speed over ground, the angle from the nose and the angle below the horizon to predict that contribution.',
 'vraw = V cos(azimuth) cos(depression)     •     vcorrected = vraw − Vest cos(azimuth) cos(depression)',
 'This example assumes straight, level flight, ground track aligned with the nose, a point-like scatterer and an exact pointing angle. The raw speed is the negative range rate. Subtraction occurs before aliasing in this demonstration. A broad beam spans several different projections.',
 'Predict the speed of fixed ground when looking straight ahead, then compare with the raw curve.|Set Look from nose to 90°. Explain why the measured speed reaches zero even though the aircraft is moving.|Return to 30° and reduce Estimated speed to 90 m/s. Where does the residual come from?',
 'What explains a return from stationary ground with nonzero Doppler?|The moving aircraft changes the path length|The ground must move toward the aircraft|The measured speed depends on relative motion along the sight line. A speed error in the correction leaves an apparent moving return.')
LESSONS.insert(1,LESSONS.pop())
from flight_lessons import SCRIPTS
for item in LESSONS:
    item['flight']=SCRIPTS[item['title']]


