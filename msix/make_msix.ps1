Param(
  [string]$Version = "1.0.0.0",
  [string]$Publisher = "CN=PUT-YOUR-PUBLISHER-HERE",
  [string]$PackageName = "CNDSolutions.PeeTime"
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$buildDir = Join-Path $root "build"
$distDir = Join-Path $root "dist"
$msixRoot = Join-Path $buildDir "msix_root"
$appDir = Join-Path $msixRoot "PeeTime"
$assetsDir = Join-Path $msixRoot "Assets"

Write-Host "[1/5] Limpando diretórios de build..."
Remove-Item $buildDir -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $distDir -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $appDir -Force | Out-Null
New-Item -ItemType Directory -Path $assetsDir -Force | Out-Null

Write-Host "[2/5] Gerando executável com PyInstaller..."
python -m pip install --upgrade pip pyinstaller
pyinstaller --noconfirm --clean --windowed --name PeeTime main.py --add-data "schedule.json;." --add-data "assets;assets"

Write-Host "[3/5] Preparando conteúdo do pacote..."
Copy-Item (Join-Path $distDir "PeeTime\*") $appDir -Recurse -Force

# Placeholders de assets (substitua por logos reais antes de publicar)
$placeholder = Join-Path $root "msix\placeholder.txt"
"Replace with PNG assets: StoreLogo, Square44x44Logo, Square150x150Logo, Wide310x150Logo, Square310x310Logo" | Set-Content $placeholder
Copy-Item $placeholder (Join-Path $assetsDir "StoreLogo.png") -Force
Copy-Item $placeholder (Join-Path $assetsDir "Square44x44Logo.png") -Force
Copy-Item $placeholder (Join-Path $assetsDir "Square150x150Logo.png") -Force
Copy-Item $placeholder (Join-Path $assetsDir "Wide310x150Logo.png") -Force
Copy-Item $placeholder (Join-Path $assetsDir "Square310x310Logo.png") -Force

$manifestTemplate = Join-Path $root "msix\AppxManifest.xml"
$manifestOut = Join-Path $msixRoot "AppxManifest.xml"
(Get-Content $manifestTemplate -Raw).
  Replace("1.0.0.0", $Version).
  Replace("CN=PUT-YOUR-PUBLISHER-HERE", $Publisher).
  Replace("CNDSolutions.PeeTime", $PackageName) | Set-Content $manifestOut -Encoding UTF8

Write-Host "[4/5] Gerando pacote MSIX..."
$msixOut = Join-Path $buildDir "PeeTime_$Version.msix"
makeappx pack /d $msixRoot /p $msixOut /o

Write-Host "[5/5] Concluído: $msixOut"
Write-Host "Próximo passo: assinar com signtool e validar no Partner Center."
