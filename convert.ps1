# Run ai_kucharka.convert with the .venv environment and output files
# Additional arguments are passed to it, e.g. .\convert.ps1 --config configs\company123.toml ZAK001
$arguments = @("-u", "-m", "ai_kucharka.convert") + ($args | ForEach-Object { "`"$_`"" })
Start-Process -WindowStyle Hidden `
  -WorkingDirectory $PSScriptRoot `
  -FilePath ".venv/Scripts/python.exe" `
  -ArgumentList $arguments `
  -RedirectStandardOutput "output.log" `
  -RedirectStandardError "error.log"

# Get-Process python | Stop-Process -Force
