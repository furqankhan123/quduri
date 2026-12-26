# Generate marginalia readers for the Quduri matn, one unit per generator run.
# Usage: pwsh scripts/gen_readers.ps1 [-Only 004-tayammum] [-Kitab <arabic name>] [-Quality subscription]
# Resumable: skips a unit whose sources/readers-out/<id>.json exists. Stops at the first usage-limit error.
# Ends with scripts/keep_readers.py (copies to readers/quduri/ and applies FIXES.json).
param([string]$Only = "", [int]$From = 1, [int]$To = 999, [string]$Kitab = "", [string]$Quality = "subscription")
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$gen = "C:\dapps\marginalia-reader-updated"
$out = Join-Path $root "sources\readers-out"
New-Item -ItemType Directory -Force $out | Out-Null
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$log = Join-Path $out "run.log"
$units = Get-Content -Raw -Encoding utf8 (Join-Path $root "sources\matn\units.json") | ConvertFrom-Json
foreach ($u in $units) {
  $id = $u.id
  if ($Only -and $id -ne $Only) { continue }
  $nnn = [int]$id.Substring(0, 3)
  if ($nnn -lt $From -or $nnn -gt $To) { continue }
  if ($Kitab -and $u.kitab -ne $Kitab) { continue }
  if (Test-Path (Join-Path $out "$id.json")) { "skip $id (done)" | Tee-Object -Append $log; continue }
  $ctx = (python (Join-Path $root "scripts\reader_run.py") $id) -join " "
  "=== $id  $(Get-Date -Format s)  $($u.words) words" | Tee-Object -Append $log
  Push-Location $gen
  $lines = node generate.js (Join-Path $root "sources\matn\units\$id.txt") -o (Join-Path $out "$id.html") --quality $Quality --chunk-words 400 --no-clean --no-book-rules --context $ctx --terms (Join-Path $out "$id.terms.json") 2>&1 | ForEach-Object { "$_" }
  $code = $LASTEXITCODE
  Pop-Location
  $lines | Tee-Object -Append $log
  "exit $code  $(Get-Date -Format s)" | Tee-Object -Append $log
  # the generator writes the .json even when checks fail: set it aside so it is neither kept nor skipped as done
  $json = Join-Path $out "$id.json"
  if ($code -ne 0 -and (Test-Path $json)) { Move-Item -Force $json (Join-Path $out "$id.failed.json") }
  if ($code -ne 0 -and ($lines -join "`n") -match "usage/rate limit") {
    "STOPPED: usage limit. Run again after it resets." | Tee-Object -Append $log
    break
  }
}
python (Join-Path $root "scripts\keep_readers.py")
