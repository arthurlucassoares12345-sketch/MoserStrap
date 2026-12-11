$ErrorActionPreference = "Stop"

Write-Host "Preparando MoserStrap para Windows..."

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python no Windows nao foi encontrado. Instale Python 3 com a opcao Add Python to PATH."
}

py -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install pyinstaller
& .\.venv\Scripts\python.exe -m PyInstaller moserstrap.spec --noconfirm --clean

Write-Host ""
Write-Host "Executavel criado em: $PWD\dist\MoserStrap.exe"
