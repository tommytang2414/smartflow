# New task only. No existing research job, user right, power policy or account changes.
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$python = 'C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe'
$windowless = Join-Path (Split-Path $python) 'pythonw.exe'
$name = 'SmartFlowPaperPairs'
$homeDir = Join-Path $project 'data\research-prototype\performance'
$releaseId = (git -C $project rev-parse HEAD).Trim()
if ($releaseId -notmatch '^[0-9a-f]{40}$') {throw 'Commit required'}
$release = Join-Path $homeDir "releases\$releaseId"
if ((Get-TimeZone).Id -ne 'China Standard Time') {throw 'Check HKT first'}
if (-not (Test-Path -LiteralPath $windowless)) {throw 'Missing windowless Python'}
if (Get-ScheduledTask | Where-Object { $_.TaskName -eq $name }) {throw 'Existing study task. Do not overwrite.'}
$launcher = Join-Path $release 'ops\launch_paper.py'
$manifest = (Get-FileHash -LiteralPath (Join-Path $release 'paper-release.json') -Algorithm SHA256).Hash.ToLowerInvariant()
& $python -I -B -X utf8 $launcher verify $manifest
if ($LASTEXITCODE -ne 0) {throw 'Release verification failed'}
$owner = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $owner -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$triggers = @((New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddHours(14).AddMinutes(20))),
              (New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddHours(20).AddMinutes(40))))
$arguments = '-I -B -X utf8 "' + $launcher + '" run ' + $manifest
$action = New-ScheduledTaskAction -Execute $windowless -Argument $arguments -WorkingDirectory $release
$setup = Join-Path $homeDir 'Setup SmartFlow Paper.cmd'
$lines = @('@echo off', 'setlocal', ('"' + $python + '" -I -B -X utf8 "' + $launcher + '" setup ' + $manifest), 'pause')
if (Test-Path -LiteralPath $setup) {throw 'Existing local setup launcher. Inspect first.'}
$receipt = Join-Path $release 'installation.json'
if (Test-Path -LiteralPath $receipt) {throw 'Existing installation receipt. Inspect first.'}
$before = [ordered]@{at=(Get-Date -Format o); task=$name; before='absent'; release=$releaseId; manifest=$manifest; slots_hkt=@('14:20','20:40'); rollback='Disable-ScheduledTask -TaskName SmartFlowPaperPairs'}
$before | ConvertTo-Json | Set-Content -LiteralPath $receipt -Encoding UTF8
$lines | Set-Content -LiteralPath $setup -Encoding ASCII
Register-ScheduledTask -TaskName $name -Action $action -Trigger $triggers -Settings $settings -Principal $principal -Description 'SmartFlow personal paper study. Matched 30 pairs, no broker, free Basic daily data only.' | Out-Null
$task = Get-ScheduledTask -TaskName $name
if ($task.Actions.Count -ne 1 -or $task.Actions.Execute -ne $windowless -or $task.Actions.Arguments -ne $arguments -or $task.Principal.RunLevel -ne 'Limited' -or $task.Triggers.Count -ne 2) {throw 'Readback mismatch'}
Export-ScheduledTask -TaskName $name | Set-Content -LiteralPath (Join-Path $release 'task.xml') -Encoding UTF8
$task | Select-Object TaskName,State
