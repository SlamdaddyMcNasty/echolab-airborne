# EchoLab Airborne 6.0

Open **dist/EchoLabAirborne/EchoLabAirborne.exe** or double-click **Launch.cmd**. Keep the executable beside its _internal folder. The Windows application runs offline. The v5 package and its saved data are separate. The new course starts with its own progress and notebook.

## Learn from the aircraft

Every built-in lesson starts with a 36-second animated briefing. The observing radar is on a military aircraft. Some lessons use a hovering rotorcraft, an airborne survey instrument or an airborne receiver listening to another aircraft. The emphasis throughout is on interpreting the measurement.

1. **Situation** shows what is moving and what the antenna sees. The radar platform is marked in teal. Amber denotes an echo or the reflecting object.
2. **Challenge** explains the source of ambiguity or uncertainty. Consider the question before changing a control.
3. **Read the plots** tells you where to look for evidence in the experiment. Choose **Start experiment** below the briefing text at any time. When the briefing finishes, the arrow on the button moves three times. The lesson waits for your click.

Choose a chapter to jump to it. Pause, drag the time bar, change speed or drag the scene to orbit. The last chapter stays open at the end. **Replay 3D briefing** starts over without changing your controls. Clear **Show before lessons** to go directly to plots. The choice persists locally. **Laboratory** also skips automatic briefings.

These are captioned illustrations of the starting situation. They compress distance, exaggerate separation, slow radio travel and omit real-world detail. They do not animate your edited notebook values. The plots and the sandbox provide the numerical results. A foreground aircraft, rotating phasor, illustrative waveform or moving camera in the briefing is a teaching aid.

## Recommended first flight

- **A pulse in flight**. Follow one trip out and back. The 120 µs travel time describes 36 km of total travel and 18 km of slant range.
- **Aircraft motion and ground Doppler**. A stationary ground patch can have a nonzero Doppler shift. Look 30° off the nose and 30° below the horizon with a platform speed of 100 m/s. The projected closing speed is 75 m/s. The correction subtracts that prediction. Set estimated speed to 90 m/s and the residual becomes +7.5 m/s, even though nothing on the ground moved.
- **Closest approach**. Align the minimum range with the zero crossing of the radial speed. The observing aircraft keeps moving throughout.
- **The misplaced echo**. Watch the next transmission occur before the first echo. Compare true and apparent range, then change PRF.
- **Altitude during descent**. Compare a single frequency ramp with paired slopes. Try the change and explain why a 5 ms ramp gives 115.2 m in one estimate while the paired estimate still gives 120 m.
- **Airborne traffic picture**. A third aircraft observes two nearly aligned returns. Compare chirped and rectangular signals at the same settings.
- **Rain velocity spectrum**. The bulk aircraft contribution is already removed. Examine how velocity spread and aliasing affect the estimated mean.

## Use the guide while experimenting

In **Learn**, the teal **Step focus** box brings the controls for the current step to the top. Follow numbered settings in order and use the hint below them to check the plot. For example, in Altitude during descent, compare ramp durations of 1 and 5 ms. Continue and Back change the focus without altering any parameter values. All other controls remain available below. Laboratory mode, checkpoints and custom exercises retain the standard control order.

**Field guide** or **Scenario guide** opens the current reading, selected processing view where applicable, starting values, explanations, limitations and equations. The step panel gives extra interpretation as you advance. The three depth settings add equations and modeling assumptions. Reference searches descriptions and formulas.

The Scenarios filter collects 20 worked investigations. **Try the change** loads a repeatable alternative from baseline. **Return to baseline** or Reset restores the starting settings. Save a prediction first. Compare the resulting charts and account for the difference. **SCENARIOS.md** contains all 20 worked examples. **BRIEFINGS.md** collects the three illustrated prompts for all 59 lessons as text.

- **Equations** allows substitution, comparison and parameter plotting where supported. Other lessons provide model details.
- **Tools** offers numerical practice, floating chart snapshots, worksheets, light or dark controls, and full screen. The charts keep a dark background.
- Pan and zoom line charts. Move over a plot for coordinates and click to pin a reference. Click again to clear it. Double-click to refit. Coordinates are cursor positions.
- **Notebook** saves settings, charts, imported data and notes locally. Compare and restore runs or export a ZIP of Markdown and PNGs. Sweep exports CSV. The course counts passed checkpoints. Written work is self-assessed. Custom exercises reuse a base lesson. Their briefing text comes from the supplied objective and instructions.
- **Ctrl+L** opens the guide, **Ctrl+E** equations and **Ctrl+B** bookmarks. **Ctrl+Z** and **Ctrl+Y** undo or redo parameter changes. **F11** toggles full screen.
- Save important runs explicitly. Drafts and free edits last for the session. Help shows the folder containing airborne-v6.sqlite. Back up that file with the app closed.

## Airborne sandbox

The **Radar** tab starts with platform altitude, ground speed and heading. A heading of 90° is east. Targets have Earth-referenced initial positions, altitudes and velocities. The default aircraft starts at 1 km altitude and travels east at 100 m/s. Zero speed represents a hover. Elevation may point below the horizon. Range rings sit in the plane of the radar aircraft. The centre symbol and readout describe the observing platform. Target trails and estimated tracks are relative to that moving origin. Radar truth labels show direct slant distance.

**Follow the receiver**, **Slice the data cube**, **Adaptive thresholding** and **One echo through the chain** can open linked sandbox settings. Choose **Send to lab** to return the starting configuration to that lesson. The camera, elapsed time and track history stay in the sandbox. Other lessons use independent focused models.

The sandbox computes relative position and range rate from both velocities. Fixed surface scatterers use an approximate beam-centre projection of platform motion at each reachable range. Their phases repeat by azimuth sector. This is a simplified clutter model with no terrain database, aircraft attitude dynamics, inertial navigation error model or calibrated hardware. The ridge is a fixed screen east of the initial position. The tracker operates in an aircraft-relative slant plane. The footprint and rings are illustrative.

Use Pause and Step for 100 ms dwells. Toggle Truth and Tracks to compare actual objects with candidate detections and estimates. Edit targets at time zero. Restart restores the initial geometry. Editing settings resets accumulated statistics. Save and Open use scenario JSON. Export offers the current profile or recent detection history.

## Where platform motion enters

The sandbox and the dedicated projection example explicitly model aircraft motion. Other demonstrations use supplied relative speed, assume a hover, use a short snapshot or explicitly remove bulk motion. Do not add platform speed again to a relative-speed input. The ideal look-angle example uses ground track aligned with the nose and does not model velocity folding. The weather experiments use residual speeds. The imaging lab uses the specified flight positions for coherent backprojection.

The general waveform designer offers 14 finite baseband choices. Eight families appear in ideal comparisons. The rotating simulator samples rectangular and linear FM pulses. The data-volume example is a separate 8 × 16 × 64 array. Paired waveform trials use a common noise realization, 40 MS/s and at most 12 MHz sweep span. Imaging, vegetation, ice sounding and echo timing are educational approximations.

**Replay a recording** reads examples/scan.csv, a 30-second synthetic log of matched airborne measurements from several aircraft. Changes in target identity can cause jumps. The sequence excludes missed returns. **Import CSV** accepts 2–5,000 finite rows ordered by time with the header below.

```csv
time_s,true_range_km,measured_range_km,speed_mps
```

The charts show range and residual. Speed is retained in the file. A sandbox detection CSV lacks the reference range and is a different format. Notebook export includes any saved imported data.



