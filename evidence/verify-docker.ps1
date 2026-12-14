# Docker verification of the to-do app (Phase 4).
# Builds the image, runs pytest inside Docker and checks every acceptance
# example (A1-A13) plus persistence, TODO_DATA_FILE and import from the host,
# all inside Docker containers. Every command and its output is logged.
#
# Output:
#   evidence/10-docker-verification-log.txt  (full log of commands and output)
#   evidence/10-docker-verification.md       (PASS/FAIL summary)
#
# Run it with verify-docker.bat (double click) or:
#   powershell -ExecutionPolicy Bypass -File evidence\verify-docker.ps1
# Docker Desktop must be open.

$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Image = 'todo-app'
$LogFile = Join-Path $Root 'evidence\10-docker-verification-log.txt'
$MdFile = Join-Path $Root 'evidence\10-docker-verification.md'
$Results = New-Object System.Collections.ArrayList
$Volumes = New-Object System.Collections.ArrayList
$Utf8 = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText($LogFile, '', $Utf8)

function Log([string]$text) {
    Write-Host $text
    [IO.File]::AppendAllText($LogFile, $text + "`r`n", $Utf8)
}

function Section([string]$title) {
    Log ''
    Log "===== $title ====="
}

function Record([string]$id, [string]$check, [bool]$ok) {
    $status = 'FAIL'
    if ($ok) { $status = 'PASS' }
    [void]$Results.Add([pscustomobject]@{ Id = $id; Check = $check; Status = $status })
    Log "--> $id $status"
}

function New-Vol([string]$name) {
    $vol = "todo-verify-$name"
    & docker volume rm -f $vol 2>&1 | Out-Null
    & docker volume create $vol 2>&1 | Out-Null
    [void]$Volumes.Add($vol)
    return $vol
}

# Runs the app in a fresh container: docker run --rm [extra] -v vol:/app/data todo-app <args>
function Todo([string]$vol, [string[]]$appArgs, [string[]]$extra = @()) {
    Log ("PS> docker run --rm " + (($extra + @('-v', "${vol}:/app/data", $Image) + $appArgs) -join ' '))
    $out = & docker run --rm @extra -v "${vol}:/app/data" $Image @appArgs 2>&1 | ForEach-Object { Out-Line $_ }
    $code = $LASTEXITCODE
    foreach ($line in $out) { Log $line }
    Log "[exit code $code]"
    return [pscustomobject]@{ Out = ($out -join "`n"); Code = $code }
}

# Runs a small Python snippet in the same image, to prepare or inspect files in the volume.
function Py([string]$vol, [string]$code) {
    Log "PS> docker run --rm -v ${vol}:/app/data --entrypoint python $Image -c `"$code`""
    $out = & docker run --rm -v "${vol}:/app/data" --entrypoint python $Image -c $code 2>&1 | ForEach-Object { Out-Line $_ }
    foreach ($line in $out) { Log $line }
    return ($out -join "`n").Trim()
}

# Native stderr lines arrive as ErrorRecords in Windows PowerShell; keep only their text.
function Out-Line($item) {
    if ($item -is [System.Management.Automation.ErrorRecord]) { return "$($item.TargetObject)" }
    return "$item"
}

function Rows([string]$text) {
    return @($text -split "`n" | Where-Object { $_ -match '^\d+\s' })
}

Log "Docker verification - $(Get-Date -Format 'yyyy-MM-dd HH:mm')"

# 0. Docker is running
& docker info 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host ''
    Write-Host 'Docker is not running. Open Docker Desktop, wait until it says it is running, and try again.' -ForegroundColor Red
    exit 1
}
$dockerVersion = (& docker version --format '{{.Server.Version}}' 2>&1 | Out-String).Trim()
$commit = (& git rev-parse --short HEAD 2>&1 | Out-String).Trim()
$branch = (& git rev-parse --abbrev-ref HEAD 2>&1 | Out-String).Trim()
Log "Docker server: $dockerVersion | git: $branch @ $commit"

# 1. Build
Section 'BUILD'
Log "PS> docker build -t $Image ."
$out = & docker build -t $Image . 2>&1 | ForEach-Object { Out-Line $_ }
$code = $LASTEXITCODE
foreach ($line in $out) { Log $line }
Log "[exit code $code]"
Record 'B1' 'docker build -t todo-app . finishes without errors' ($code -eq 0)
if ($code -ne 0) { Log 'Build failed, stopping.'; exit 1 }

# 2. Tests inside Docker
Section 'PYTEST IN DOCKER'
Log "PS> docker run --rm --entrypoint pytest $Image"
$out = & docker run --rm --entrypoint pytest $Image 2>&1 | ForEach-Object { Out-Line $_ }
$code = $LASTEXITCODE
foreach ($line in $out) { Log $line }
Log "[exit code $code]"
$summary = ($out | Where-Object { $_ -match '(passed|failed)' } | Select-Object -Last 1)
Record 'T1' "pytest inside Docker passes ($summary)" (($code -eq 0) -and ($summary -match 'passed') -and ($summary -notmatch 'failed'))

# 3. Acceptance examples inside Docker
Section 'A1 create a task'
$v = New-Vol 'main'
$r = Todo $v @('add', '--title', 'Hand in HPI report', '--priority', 'high', '--due', '2026-12-31')
$l = Todo $v @('list')
$row = [string]((Rows $l.Out) | Select-Object -First 1)
Record 'A1' 'add prints 1; list shows pending, high, 2026-12-31 and the title' (($r.Code -eq 0) -and ($r.Out.Trim() -eq '1') -and ($row -match '^1\s') -and $row.Contains('pending') -and $row.Contains('high') -and $row.Contains('2026-12-31') -and $row.Contains('Hand in HPI report'))

Section 'A4 edit only the priority'
$r = Todo $v @('edit', '1', '--priority', 'low')
$l = Todo $v @('list')
$row = [string]((Rows $l.Out) | Select-Object -First 1)
Record 'A4' 'edit 1 --priority low changes only the priority' (($r.Code -eq 0) -and $row.Contains('low') -and $row.Contains('2026-12-31') -and $row.Contains('Hand in HPI report'))

Section 'A5 complete twice'
$r1 = Todo $v @('complete', '1')
$r2 = Todo $v @('complete', '1')
Record 'A5' 'complete 1 marks it completed; a second time says already completed, exit 0' (($r1.Code -eq 0) -and $r1.Out.Contains('marked as completed') -and ($r2.Code -eq 0) -and $r2.Out.Contains('already completed'))

Section 'A7 missing task'
$r = Todo $v @('complete', '99')
Record 'A7' 'complete 99 prints Error: task 99 does not exist, exit 1' (($r.Code -eq 1) -and $r.Out.Contains('Error: task 99 does not exist'))

Section 'A9 export and import into an empty installation'
$r1 = Todo $v @('export', 'data/backup.json')
Py $v "import os; os.remove('/app/data/tasks.json'); print('tasks.json removed')" | Out-Null
$empty = Todo $v @('list')
$r2 = Todo $v @('import', 'data/backup.json')
$l = Todo $v @('list')
$row = [string]((Rows $l.Out) | Select-Object -First 1)
Record 'A9' 'export, empty the store, import: same task comes back' (($r1.Code -eq 0) -and $empty.Out.Contains('No tasks.') -and ($r2.Code -eq 0) -and $r2.Out.Contains('Imported: 1, Rejected: 0.') -and $row.Contains('Hand in HPI report') -and $row.Contains('completed'))

Section 'A2 empty title'
$v2 = New-Vol 'empty'
# Windows PowerShell drops an empty "" argument (see 04-cli.md), so --title= is used.
$r = Todo $v2 @('add', '--title=')
$l = Todo $v2 @('list')
Record 'A2' 'add --title= exits 1, says title is required; list prints No tasks.' (($r.Code -eq 1) -and $r.Out.Contains('title is required') -and $l.Out.Contains('No tasks.'))

Section 'A3 impossible date'
$r = Todo $v2 @('add', '--title', 'Test', '--due', '2026-02-30')
$l = Todo $v2 @('list')
Record 'A3' 'add --due 2026-02-30 exits 1 and creates no task' (($r.Code -eq 1) -and $l.Out.Contains('No tasks.'))

Section 'A12 missing --title'
$r = Todo $v2 @('add')
Record 'A12' 'add without --title exits 2 with a usage message' (($r.Code -eq 2) -and $r.Out.Contains('usage'))

Section 'A6 filter and sort'
$v6 = New-Vol 'sort'
Todo $v6 @('add', '--title', 'Task one', '--priority', 'high') | Out-Null
Todo $v6 @('add', '--title', 'Task two', '--priority', 'low', '--due', '2026-01-10') | Out-Null
Todo $v6 @('add', '--title', 'Task three', '--priority', 'high', '--due', '2026-01-05') | Out-Null
$l = Todo $v6 @('list', '--priority', 'high', '--sort', 'due')
$rows = @(Rows $l.Out)
Record 'A6' 'list --priority high --sort due shows task 3 and then task 1' (($rows.Count -eq 2) -and ($rows[0] -match '^3\s') -and ($rows[1] -match '^1\s'))

Section 'A10 partial import'
$v10 = New-Vol 'import'
Py $v10 "import json; json.dump([{'title':'Read chapter 1'},{'title':'Bad record','priority':'urgent'},{'title':'Revise notes'}], open('/app/data/three.json','w')); print('three.json written')" | Out-Null
$r = Todo $v10 @('import', 'data/three.json')
Record 'A10' 'import of 3 records with 1 bad priority: Imported 2, Rejected 1, reason shown, exit 0' (($r.Code -eq 0) -and $r.Out.Contains('Imported: 2, Rejected: 1.') -and $r.Out.Contains('Record 2') -and $r.Out.Contains('priority'))

Section 'A11 damaged data file'
$v11 = New-Vol 'damaged'
Py $v11 "open('/app/data/tasks.json','w').write('this is not json'); print('tasks.json damaged')" | Out-Null
$hashCode = "import hashlib; print(hashlib.sha256(open('/app/data/tasks.json','rb').read()).hexdigest())"
$before = Py $v11 $hashCode
$r = Todo $v11 @('list')
$after = Py $v11 $hashCode
Record 'A11' 'list with a non-JSON data file shows an error (exit 1) and leaves the file unchanged' (($r.Code -eq 1) -and ($before -eq $after) -and ($before.Length -eq 64))

Section 'A13 text search'
$v13 = New-Vol 'search'
Todo $v13 @('add', '--title', 'Study Python') | Out-Null
Todo $v13 @('add', '--title', 'Buy bread') | Out-Null
$l = Todo $v13 @('list', '--search', 'python')
$rows = @(Rows $l.Out)
Record 'A13' 'list --search python shows Study Python and hides Buy bread' (($rows.Count -eq 1) -and $rows[0].Contains('Study Python'))

# 4. Docker-specific checks
Section 'A8/D1 persistence: remove the container, create another one'
$vp = New-Vol 'persist'
& docker rm -f todo-verify-a todo-verify-b 2>&1 | Out-Null
Log "PS> docker run --name todo-verify-a -v ${vp}:/app/data $Image add --title `"Persistence check`""
$out = & docker run --name todo-verify-a -v "${vp}:/app/data" $Image add --title 'Persistence check' 2>&1 | ForEach-Object { Out-Line $_ }
foreach ($line in $out) { Log $line }
Log 'PS> docker rm todo-verify-a'
& docker rm todo-verify-a 2>&1 | ForEach-Object { Log "$_" }
Log 'PS> docker ps -a --filter name=todo-verify-a'
& docker ps -a --filter name=todo-verify-a 2>&1 | ForEach-Object { Log "$_" }
Log "PS> docker run --name todo-verify-b -v ${vp}:/app/data $Image list"
$out = & docker run --name todo-verify-b -v "${vp}:/app/data" $Image list 2>&1 | ForEach-Object { Out-Line $_ }
foreach ($line in $out) { Log $line }
& docker rm todo-verify-b 2>&1 | Out-Null
Record 'D1' 'task created in container A is listed by a new container B after A is deleted (volume)' ((($out -join "`n").Contains('Persistence check')))

Section 'D2 TODO_DATA_FILE inside Docker'
$vd = New-Vol 'envfile'
$r = Todo $vd @('add', '--title', 'Custom file task') @('-e', 'TODO_DATA_FILE=/app/data/custom.json')
$files = Py $vd "import os; print(sorted(os.listdir('/app/data')))"
$l = Todo $vd @('list') @('-e', 'TODO_DATA_FILE=/app/data/custom.json')
$def = Todo $vd @('list')
Record 'D2' '-e TODO_DATA_FILE=/app/data/custom.json writes custom.json (not tasks.json)' (($r.Code -eq 0) -and $files.Contains('custom.json') -and (-not $files.Contains('tasks.json')) -and $l.Out.Contains('Custom file task') -and $def.Out.Contains('No tasks.'))

Section 'D3 import a JSON file from the host (bind mount)'
$vh = New-Vol 'host'
$hostDir = Join-Path $env:TEMP 'todo-verify-import'
New-Item -ItemType Directory -Force -Path $hostDir | Out-Null
[IO.File]::WriteAllText((Join-Path $hostDir 'tasks-from-host.json'), '[{"title": "Imported from Windows", "priority": "high"}]', $Utf8)
$r = Todo $vh @('import', '/import/tasks-from-host.json') @('-v', "${hostDir}:/import")
$l = Todo $vh @('list')
Record 'D3' 'a file on the Windows host can be imported with -v <folder>:/import' (($r.Code -eq 0) -and $r.Out.Contains('Imported: 1') -and $l.Out.Contains('Imported from Windows'))

Section 'D4 default command'
Log "PS> docker run --rm $Image"
$out = & docker run --rm $Image 2>&1 | ForEach-Object { Out-Line $_ }
$code = $LASTEXITCODE
foreach ($line in $out) { Log $line }
Log "[exit code $code]"
Record 'D4' 'docker run todo-app with no arguments shows the help (CMD --help)' (($code -eq 0) -and (($out -join "`n").Contains('usage')))

Section 'D5 exit codes reach the host'
$r1 = Todo $v2 @('list')
$r2 = Todo $v2 @('complete', '99')
$r3 = Todo $v2 @('wrong-command')
Record 'D5' 'docker run returns the app exit codes 0, 1 and 2 to PowerShell ($LASTEXITCODE)' (($r1.Code -eq 0) -and ($r2.Code -eq 1) -and ($r3.Code -eq 2))

# 5. Clean up
Section 'CLEAN UP'
foreach ($vol in $Volumes) { & docker volume rm -f $vol 2>&1 | Out-Null; Log "removed volume $vol" }
Remove-Item -Recurse -Force $hostDir -ErrorAction SilentlyContinue

# 6. Summary
$pass = @($Results | Where-Object { $_.Status -eq 'PASS' }).Count
$total = $Results.Count
$md = New-Object System.Text.StringBuilder
[void]$md.AppendLine('# Phase 4 - Docker and verification')
[void]$md.AppendLine('')
[void]$md.AppendLine('*Generated automatically by `evidence/verify-docker.ps1`. Run on my PC with Docker Desktop. The full output of every command is in `10-docker-verification-log.txt`.*')
[void]$md.AppendLine('')
[void]$md.AppendLine("- Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm')")
[void]$md.AppendLine("- Docker server: $dockerVersion")
[void]$md.AppendLine("- Code verified: branch ``$branch``, commit ``$commit``")
[void]$md.AppendLine("- Result: **$pass of $total checks passed**")
[void]$md.AppendLine('')
[void]$md.AppendLine('Every check runs inside a container from the `todo-app` image, with a new Docker volume for each scenario, so the results do not depend on Python installed on Windows.')
[void]$md.AppendLine('')
[void]$md.AppendLine('| ID | What was checked | Result |')
[void]$md.AppendLine('|----|------------------|--------|')
foreach ($res in $Results) { [void]$md.AppendLine("| $($res.Id) | $($res.Check) | $($res.Status) |") }
[void]$md.AppendLine('')
[void]$md.AppendLine('B = build, T = tests, A = acceptance examples from `requirements.md`, D = Docker-specific checks.')
[IO.File]::WriteAllText($MdFile, $md.ToString(), $Utf8)

Write-Host ''
if ($pass -eq $total) {
    Write-Host "ALL CHECKS PASSED ($pass/$total)" -ForegroundColor Green
} else {
    Write-Host "$pass/$total checks passed. Look at the FAIL lines in evidence\10-docker-verification-log.txt" -ForegroundColor Yellow
}
Write-Host "Summary: $MdFile"
Write-Host "Log:     $LogFile"
