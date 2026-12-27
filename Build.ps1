$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Test-Path .buildlib) { $env:PYTHONPATH=(Resolve-Path .buildlib).Path }
$env:PYINSTALLER_CONFIG_DIR="$PSScriptRoot\.pyi"
python -m PyInstaller --noconfirm --windowed --onedir --name EchoLabAirborne --add-data "examples:examples" --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets --exclude-module PyQt5 --exclude-module matplotlib --exclude-module scipy --exclude-module OpenGL --exclude-module IPython --exclude-module pandas --exclude-module pytest academy.py
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
python publish_guides.py
if ( -ne 0) { throw 'Guide generation failed' }
Copy-Item -LiteralPath README.md,ROADMAP.md,GUIDE.md,SCENARIOS.md,BRIEFINGS.md -Destination dist\EchoLabAirborne

Copy-Item -LiteralPath examples -Destination dist\EchoLabAirborne -Recurse -Force
$licenses = New-Item -ItemType Directory -Path 'dist\EchoLabAirborne\Licenses' -Force
Get-ChildItem -Directory .buildlib -Filter '*.dist-info' | ForEach-Object {
    $dest=Join-Path $licenses.FullName $_.Name
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
    Get-ChildItem -LiteralPath $_.FullName -Filter 'LICENSE*' | Copy-Item -Destination $dest -Recurse -Force
}





