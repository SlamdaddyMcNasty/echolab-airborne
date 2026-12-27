# EchoLab Airborne 6.0 · Course map

The Windows program in **dist/EchoLabAirborne** has 59 built-in lessons, 20 guided investigations and a separate animated introduction for each lesson. Version 5 remains available as a separate desktop build. Version 6 uses a new local learning record to keep the two curricula apart.

| Lesson range | Topic | Evidence to examine |
|---|---|---|
| 01–05 | Airborne pulse geometry, platform motion, power, transmit timing and resolution | Direct versus horizontal distance, closing rate and separated echoes |
| 06–11 | Waveforms, Doppler, range folding, velocity aliases and ambiguity surfaces | Distinct delays and speeds that produce the same observed samples |
| 12–19 | Sampling, receiver processing, data organization, noise, adaptive detection and background motion | A return’s path from voltage to candidate measurement |
| 20–23 | Airborne antennas, arrays, visibility and tracking | Angular patterns, terrain clearance and measurement uncertainty |
| 24–32 | Flight scenarios and parameter comparisons | Landing pad, relative closure, weather volumes, traffic, sea motion, calibration, descent, deck clearance and drift |
| 33–39 | Experiments, numbered pulses, mathematical tools, receiver stages and waveform comparisons | Evidence from repeated trials and controlled conditions |
| 40–46 | Phase and spatial ambiguity, paired ramps, Fourier reconstruction, receiver volume and statistics | Distinguish geometry, sampling, and random variation |
| 47–57 | Advanced airborne investigations | Closest approach, airframe vibration, altimetry, ice sounding, surface polarization, beamforming, beat maps, rain, imaging, bistatic timing and fusion |
| 58–59 | Recording replay and capstone | Explain one failure and defend a measurement with evidence from two labs |

## Changes since 5.0

- Every lesson has a three-part briefing with a rotatable software-projected scene, adjustable playback, chapter selection, pause, replay and immediate access to the existing plots.
- The guide describes the current reading, compares changed controls with the starting experiment and provides extra context for receiver stages and plot selections.
- Airborne scenarios replace fixed ground, orbital and automotive contexts. The tactical background is limited to the military radar platform.
- The sandbox computes platform-relative geometry and slant velocity, has altitude, heading and speed controls, and includes projected Doppler on stationary surface clutter. Four receiver labs exchange starting configurations with that scene.
- A new ground-Doppler lesson separates actual motion, projected closure and error in the motion correction.

See [GUIDE.md](GUIDE.md) for assumptions and controls. [BRIEFINGS.md](BRIEFINGS.md) contains the lesson introductions. [SCENARIOS.md](SCENARIOS.md) contains the complete worked cases.
