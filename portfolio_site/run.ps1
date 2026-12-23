$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$portfolioRoot = Split-Path -Parent $projectRoot
$activateScript = Join-Path $projectRoot ".venv\Scripts\Activate.ps1"

if (-not (Test-Path -LiteralPath $activateScript)) {
    throw "Project virtual environment activation script not found: $activateScript"
}

Set-Location -LiteralPath $projectRoot
. $activateScript

python manage.py check
if ($LASTEXITCODE -ne 0) {
    throw "Django system check failed with exit code $LASTEXITCODE."
}

$attempt = 0
while ($attempt -lt 5) {
    $listeners = @(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)
    if ($listeners.Count -eq 0) {
        break
    }

    $processes = @(Get-CimInstance Win32_Process)
    $portfolioPathPattern = [regex]::Escape($portfolioRoot)
    $runservers = @(
        $processes | Where-Object {
            $_.Name -match "^python(w)?\.exe$" -and
            $_.CommandLine -match "(?i)manage\.py\s+runserver" -and
            $_.CommandLine -match $portfolioPathPattern
        }
    )
    $listenerIds = @($listeners | Select-Object -ExpandProperty OwningProcess -Unique)
    $unmanagedListeners = @($listenerIds | Where-Object { $_ -notin $runservers.ProcessId })

    if ($unmanagedListeners.Count -gt 0) {
        throw "Port 8000 is occupied by a process that is not this portfolio's Django server (PID $($unmanagedListeners -join ', ')). Stop it manually, then run .\run.ps1 again."
    }

    $orderedRunservers = foreach ($server in $runservers) {
        $depth = 0
        $parentId = $server.ParentProcessId
        while ($parentId -and $depth -lt 20) {
            $parent = $processes | Where-Object { $_.ProcessId -eq $parentId } | Select-Object -First 1
            if (-not $parent -or $parent.CommandLine -notmatch "(?i)manage\.py\s+runserver") {
                break
            }
            $depth += 1
            $parentId = $parent.ParentProcessId
        }
        [pscustomobject]@{ ProcessId = $server.ProcessId; Depth = $depth }
    }
    $orderedRunservers = @($orderedRunservers | Sort-Object Depth -Descending | Select-Object -Unique -Property ProcessId)

    Start-Sleep -Milliseconds 500
    foreach ($server in $orderedRunservers) {
        if (Get-Process -Id $server.ProcessId -ErrorAction SilentlyContinue) {
            try {
                Stop-Process -Id $server.ProcessId -Force -ErrorAction Stop
                Write-Host "Stopped old portfolio runserver process PID $($server.ProcessId)."
            } catch {
                if (Get-Process -Id $server.ProcessId -ErrorAction SilentlyContinue) {
                    throw
                }
            }
        }
    }

    Start-Sleep -Milliseconds 500
    $attempt += 1
}

$remainingListeners = @(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)
if ($remainingListeners.Count -gt 0) {
    throw "Port 8000 is still occupied after stopping the old portfolio server."
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "OPEN THIS LINK: http://127.0.0.1:8000/  (press Ctrl+F5)" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Starting development server at http://127.0.0.1:8000/" -ForegroundColor Cyan
python manage.py runserver 127.0.0.1:8000
