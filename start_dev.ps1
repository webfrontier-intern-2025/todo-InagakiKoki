Param()

Write-Host "Creating virtual environment .venv if missing..."
if (-not (Test-Path -Path .venv)) {
    python -m venv .venv
}

Write-Host "Activating virtual environment..."
. .venv\Scripts\Activate.ps1

Write-Host "Installing dependencies (first run may take a while)..."
pip install --upgrade pip
pip install -r requirements.txt

Write-Host "Starting development server (uvicorn) on http://127.0.0.1:8000"
uvicorn app.main:app --reload
