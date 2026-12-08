# Build Coverfold.exe (one portable file) + a release zip with a SHA-256 checksum.
# Run from the repo folder:  powershell -File build.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$ver = (Select-String -Path app.py -Pattern 'APP, VERSION = "Coverfold", "([^"]+)"').Matches[0].Groups[1].Value

python -P assets\make_logo.py
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Coverfold `
  --icon assets\coverfold.ico --add-data "ui;ui" --version-file assets\version_info.txt `
  --hidden-import webview.platforms.edgechromium app.py
if ($LASTEXITCODE) { throw "PyInstaller failed" }

$rel = Join-Path $PSScriptRoot "release"; New-Item -ItemType Directory -Force $rel | Out-Null
$zip = Join-Path $rel "Coverfold-$ver-windows-x64.zip"
if (Test-Path $zip) { attrib -r $zip; Remove-Item $zip }
$stage = Join-Path $env:TEMP "coverfold-stage"; if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory $stage | Out-Null
Copy-Item dist\Coverfold.exe, README.md, LICENSE $stage
Compress-Archive -Path "$stage\*" -DestinationPath $zip
$exeHash = (Get-FileHash dist\Coverfold.exe -Algorithm SHA256).Hash
$zipHash = (Get-FileHash $zip -Algorithm SHA256).Hash
@"
Coverfold $ver - SHA-256 checksums
$zipHash  $(Split-Path $zip -Leaf)
$exeHash  Coverfold.exe

Check on Windows (PowerShell):  Get-FileHash .\Coverfold.exe -Algorithm SHA256
The value must match exactly. If it does not, the file was changed: do not run it.
"@ | Set-Content (Join-Path $rel "Coverfold-$ver-SHA256.txt") -Encoding ascii
"built $zip`n exe $exeHash"
