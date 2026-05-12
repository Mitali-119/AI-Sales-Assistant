$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot
$PythonPath = Join-Path (Split-Path $Root -Parent) "venv\Scripts\python.exe"

if (-not (Test-Path $PythonPath)) {
    $PythonPath = "python"
}

Write-Host "Starting AI Sales Assistant API..."
$Api = Start-Process `
    -FilePath $PythonPath `
    -ArgumentList "web_api.py" `
    -WorkingDirectory $Root `
    -PassThru

Start-Sleep -Seconds 2

Write-Host "Starting React frontend..."
$Frontend = Start-Process `
    -FilePath "npm.cmd" `
    -ArgumentList "run dev" `
    -WorkingDirectory (Join-Path $Root "frontend") `
    -PassThru

Write-Host ""
Write-Host "Backend:  http://127.0.0.1:8000"
Write-Host "Frontend: http://127.0.0.1:5173"
Write-Host ""
Write-Host "Keep this terminal open. Press Ctrl+C here, then close the spawned processes if needed."

try {
    while ($true) {
        Start-Sleep -Seconds 2
        if ($Api.HasExited) {
            throw "API server stopped unexpectedly."
        }
        if ($Frontend.HasExited) {
            throw "React dev server stopped unexpectedly."
        }
    }
}
finally {
    if (-not $Api.HasExited) {
        Stop-Process -Id $Api.Id -Force
    }
    if (-not $Frontend.HasExited) {
        Stop-Process -Id $Frontend.Id -Force
    }
}
