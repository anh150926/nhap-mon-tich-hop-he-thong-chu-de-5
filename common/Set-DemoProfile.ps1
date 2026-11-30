param(
    [ValidateSet('p2p_3app', 'p2p_4app', 'hub_3app', 'hub_4app')]
    [string]$Profile = 'p2p_3app',
    [ValidateRange(1024, 65531)]
    [int]$BasePort = 8000,
    [switch]$Quiet
)

# Dot-source this file in EACH service terminal. No services/DBs are started/reset.
$demoProjectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$demoRuntimePath = [IO.Path]::GetFullPath((Join-Path $demoProjectRoot ('runtime/' + $Profile)))
$profileParts = $Profile.Split('_')
$env:ARCH = $profileParts[0].ToUpperInvariant()
$env:ENABLE_NOTIFICATION = if ($profileParts[1] -eq '4app') { '1' } else { '0' }
$env:DEMO_PROFILE = $Profile
$env:DEMO_DATA_DIR = $demoRuntimePath
$env:RUNTIME_DIR = $demoRuntimePath
$env:SEED_FILE = Join-Path $demoProjectRoot 'data/seed_data.json'
$env:ACADEMIC_SEMESTERS = '2026-1,2026-2'
$env:TARGET_TIMEOUT_SECONDS = '2'
$env:HUB_TARGET_TIMEOUT = '2'
$env:HUB_TIMEOUT_SECONDS = '8'
$demoPorts = @{ HUB = 0; ACADEMIC = 1; LMS = 2; FINANCE = 3; NOTIFICATION = 4 }
foreach ($demoService in $demoPorts.Keys) {
    $demoUrl = 'http://127.0.0.1:' + ($BasePort + $demoPorts[$demoService])
    Set-Item -LiteralPath "Env:${demoService}_URL" -Value $demoUrl
    Set-Item -LiteralPath "Env:${demoService}_BASE_URL" -Value $demoUrl
}
$env:ACADEMIC_DB_PATH = Join-Path $demoRuntimePath 'academic.db'
$env:LMS_DB_PATH = Join-Path $demoRuntimePath 'lms.db'
$env:FINANCE_DB_PATH = Join-Path $demoRuntimePath 'finance.db'
$env:NOTIFICATION_DB_PATH = Join-Path $demoRuntimePath 'notification.db'
# TV3 LOG01 should support this named path when implementing persistent logging.
$env:HUB_LOG_DB_PATH = Join-Path $demoRuntimePath 'hub_logs.db'
if (-not $Quiet) {
    Write-Host "Profile=$Profile ARCH=$env:ARCH ENABLE_NOTIFICATION=$env:ENABLE_NOTIFICATION"
    Write-Host "RUNTIME_DIR=$demoRuntimePath; Hub port=$BasePort; Academic port=$($BasePort + 1)"
}
