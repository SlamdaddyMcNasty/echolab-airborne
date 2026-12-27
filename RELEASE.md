## EchoLab Airborne 6.0.0

First public release of the offline airborne radar learning lab for Windows x64.

### Start here

Download **EchoLab-Airborne-6.0.0-Windows-x64.zip**, extract the entire folder and run **EchoLabAirborne.exe**. Keep the adjacent `_internal` folder intact. The application includes its Python and Qt runtime.

### Included

- 59 guided lessons with animated 3D briefings, 20 worked scenarios and 237 guided steps
- Step-by-step recommendations for the controls to adjust and the results to inspect
- Aircraft-relative radar sandbox with configurable waveforms, target motion, clutter and noise
- Interactive signal processing, ambiguity surfaces, receiver data volumes and imaging experiments
- Local notebook, repeatable experiments, CSV sweeps and illustrated report exports

Try **Aircraft motion and ground Doppler** to see how a moving aircraft measures stationary terrain. The [guide](https://github.com/SlamdaddyMcNasty/echolab-airborne/blob/v6.0.0/GUIDE.md) explains the lab controls and model assumptions.

### Important details

This is an unsigned portable Windows build. Compare the downloaded ZIP with the attached SHA-256 file using PowerShell `Get-FileHash`. The educational models use synthetic data and have no hardware calibration. Do not use the application for operational flight decisions.

Windows build checks cover 29 automated tests, all 59 lesson transitions and a linked sandbox smoke test.
