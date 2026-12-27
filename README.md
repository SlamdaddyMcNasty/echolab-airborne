# EchoLab Airborne

An offline Windows desktop lab for learning how airborne radar measurements work. Watch a 3D flight briefing, predict what the receiver will report, then change the experiment and explain the result.

**[Download EchoLab Airborne 6.0.0 for Windows x64](https://github.com/SlamdaddyMcNasty/echolab-airborne/releases/download/v6.0.0/EchoLab-Airborne-6.0.0-Windows-x64.zip)** · [All releases](https://github.com/SlamdaddyMcNasty/echolab-airborne/releases)

## Start on Windows

1. Download the Windows ZIP from **Releases**. The separate source archives contain the Python project.
2. Extract the entire ZIP into a writable folder. Keep the `_internal` directory next to `EchoLabAirborne.exe`.
3. Run **EchoLabAirborne.exe**. No separate Python installation, account or internet connection is needed.

This first release is unsigned. The release includes a SHA-256 checksum file. You can calculate the ZIP's digest with `Get-FileHash .\EchoLab-Airborne-6.0.0-Windows-x64.zip -Algorithm SHA256` in PowerShell.

![Briefing on the round trip of a radar pulse](docs/briefing.png)

## Try the first experiment

Open **Aircraft motion and ground Doppler**. Set the platform speed to 100 m/s and look 30° off the nose and 30° below the horizon. Even stationary ground shows 75 m/s of apparent closure. Change the estimated speed to 90 m/s and look at the residual. The 7.5 m/s reading comes from a navigation error.

Each of the 59 lessons starts with a short animated briefing. **Start experiment** opens the plots. The **Step focus** panel highlights the controls for each guided step. Laboratory mode gives direct access to all parameters.

![Step focus highlighting the display and Doppler cut controls](docs/step-focus.png)

## Explore the course

- [Start here](GUIDE.md) for keyboard shortcuts, sandbox controls, data storage and model assumptions.
- [Course map](ROADMAP.md) for lesson groups and learning objectives.
- [Briefing transcripts](BRIEFINGS.md) for all 59 lessons.
- [Worked scenarios](SCENARIOS.md) for 20 investigations with baseline readings and changed conditions.

The sandbox uses synthetic measurements. This educational software has no hardware calibration and is unsuitable for operational flight or navigation decisions. Some experiments isolate a single mathematical effect. Four receiver lessons exchange starting settings with the 3D sandbox.

Progress, bookmarks and notebook entries are stored locally. Exported reports can include notes, charts and imported recording data. Review reports before sharing them.

## Run from source

Use Windows with 64-bit Python 3.13 and Tcl/Tk. From the project root in PowerShell, run the following commands.

```powershell
python -m pip install --target .buildlib -r requirements-build.txt
$env:PYTHONPATH = (Resolve-Path .buildlib).Path
python academy.py
```

## Test and package

```powershell
python -m unittest
.\Build.ps1
python package_release.py
```

The UI tests need a desktop session. The build recreates `dist/EchoLabAirborne` and the packaging script writes the Windows ZIP and checksum to `release`. Keep personal files outside the generated directories.

[Third-party notices](notices/README.md) describe the bundled runtime components. See [release notes](RELEASE.md) for the first release.
