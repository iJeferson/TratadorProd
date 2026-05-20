# Gera executável Windows com PyInstaller
# Uso: .\build.ps1

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

Set-Location $Root

Write-Host "Instalando dependencias..." -ForegroundColor Cyan
python -m pip install -r requirements.txt
python -m pip install pyinstaller

$IconArg = @()
if (Test-Path (Join-Path $Root "icone.ico")) {
    $IconArg = @("--icon", "icone.ico")
    # PyInstaller procura icone junto ao bundle; copia para o pacote se ainda nao estiver
    $pkgIcon = Join-Path $Root "tratador_prod\icone.ico"
    if (-not (Test-Path $pkgIcon)) {
        Copy-Item (Join-Path $Root "icone.ico") $pkgIcon
    }
} else {
    Write-Host "Aviso: icone.ico nao encontrado na raiz; exe sem icone customizado." -ForegroundColor Yellow
}

$DataArgs = @("--add-data", "tratador_prod;tratador_prod")
if (Test-Path (Join-Path $Root "icone.ico")) {
    $DataArgs += @("--add-data", "icone.ico;.")
}

Write-Host "Gerando exe..." -ForegroundColor Cyan
python -m PyInstaller `
    --noconfirm `
    --onefile `
    --windowed `
    --name "TratadorProd" `
    @DataArgs `
    @IconArg `
    --hidden-import dash `
    --hidden-import dash.dependencies `
    --hidden-import plotly `
    --hidden-import flask `
    --hidden-import werkzeug `
    --hidden-import openpyxl `
    --collect-submodules dash `
    --collect-submodules plotly `
    main.py

Write-Host ""
Write-Host "Concluido: dist\TratadorProd.exe" -ForegroundColor Green
