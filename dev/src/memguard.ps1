# memguard.ps1 [-Limit MB] [-Minutes n]: ends a python process of our own agents (a parent shell names bo3-patcher) that takes more private memory than the limit; one line per case in logs\memguard.log
param([int]$Limit = 1200, [int]$Minutes = 360)
$end = (Get-Date).AddMinutes($Minutes); $log = '@BO3_B@\logs\memguard.log'
while ((Get-Date) -lt $end) {
  foreach ($q in Get-Process -Name python -ErrorAction SilentlyContinue | Where-Object { $_.PrivateMemorySize64 -gt $Limit * 1MB }) {
    $w = Get-CimInstance Win32_Process -Filter "ProcessId=$($q.Id)"; if (-not $w) { continue }
    $own = $w.CommandLine -like '*bo3-patcher*'; $a = $w.ParentProcessId
    for ($i = 0; $i -lt 4 -and -not $own -and $a; $i++) { $u = Get-CimInstance Win32_Process -Filter "ProcessId=$a"; if (-not $u) { break }; $own = $u.CommandLine -like '*bo3-patcher*'; $a = $u.ParentProcessId }
    $t = '{0:HH:mm:ss} {1} MB pid {2} own {3}: {4}' -f (Get-Date), [math]::Round($q.PrivateMemorySize64 / 1MB), $q.Id, $own, ($w.CommandLine -replace '^.*python.exe"?\s*', '')
    if ($own) { try { Stop-Process -Id $q.Id -Force -Confirm:$false -ErrorAction Stop; $t += '  ENDED' } catch { $t += '  could not be ended' } }
    Add-Content -Path $log -Value $t -Encoding utf8; Write-Output $t
  }
  Start-Sleep -Seconds 12
}
