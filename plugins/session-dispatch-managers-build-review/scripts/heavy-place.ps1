<#
.SYNOPSIS
  Take a heavy place for one test run, and end when it is held (tools #648).

.DESCRIPTION
  A builder's browser test run calls this script before its browser starts, by
  the path in the variable CLAUDE_HEAVY_PLACE, from its own working folder. It
  gives the id of the test process and a short label, waits for its turn, and
  ends when the place is held. Nothing is given back: the place counts while
  that process runs (id and start time both match), so a run that ends, fails
  or is killed frees it by ending.

    1. The worktree is found from the working folder upwards. A worktree whose
       dispatch mark says heavy=yes holds a place for its builder's whole time:
       the run goes on at once and writes nothing.
    2. The places are heavyPlaces of the owner's list of projects. Taken are the
       test runs that hold one and the builders started with -Heavy that are at
       work, counted as dispatch.ps1 -Heavy counts them (heavy-shared.ps1).
    3. The run writes its place in the folder heavy-line beside the owner's list,
       named by its test process, and stands in the one first-come line with the
       heavy starts. It looks every 10 seconds. When fewer wait before it than
       places are free, it takes the go lock of dispatch.ps1, judges once more
       under it, writes held=yes and lets go.
    4. The longest wait is 30 minutes. Then the script prints one line and exits
       1. A test process that ends while it waits ends the wait, with no place.
    5. A fault of the script stops no test: no list, a list or a config that
       can't be read, a project not on the list, a folder of the line that can't
       be made, rows that can't be read, a process that does not run, any error.
       One line, its place removed, exit 0, and the test goes on.

  A held place whose process has ended holds nobody, gives no turn back, and is
  removed by the next run of either script. Exit 0: held, or go on; exit 1: the
  longest wait.

.EXAMPLE
  powershell -NoProfile -File $env:CLAUDE_HEAVY_PLACE -ProcessId 4242 -Label 'playwright'
#>
[CmdletBinding()]
param(
    [long]$ProcessId,
    [string]$Label
)

$ErrorActionPreference = 'Stop'
$runLookSeconds = 10
$runLongestSeconds = 1800
$script:ownPlace = $null
$script:goLock = $null

# Lets the go lock go and removes this run's own place, if it has one that waits.
function Close-Own {
    if ($script:goLock) {
        try { $script:goLock.Dispose() } catch { }
        $script:goLock = $null
    }
    $path = $script:ownPlace
    $script:ownPlace = $null
    if ($path) {
        for ($try = 0; $try -lt 5; $try++) {
            try { [IO.File]::Delete($path); break } catch { Start-Sleep -Milliseconds 100 }
        }
    }
}

# The one gate of every fault: one line, the place gone, and the test goes on.
function Fault([string]$Why) {
    Close-Own
    Write-Output "heavy-place: $Why; the test goes on without a heavy place"
    exit 0
}
trap { Fault "the script met an error ($($_.Exception.Message))" }

. (Join-Path $PSScriptRoot 'heavy-shared.ps1')

$test = if ($ProcessId -gt 0 -and $ProcessId -le [int]::MaxValue) { Get-Process -Id ([int]$ProcessId) -ErrorAction SilentlyContinue }
if (-not $test) { Fault "the process $ProcessId does not run" }
$testStarted = $test.StartTime.ToFileTimeUtc().ToString()
$name = ("$Label" -replace '[^A-Za-z0-9 ._-]', '').Trim()
if ($name.Length -gt 60) { $name = $name.Substring(0, 60) }
if (-not $name) { $name = 'test run' }

# 1. The worktree, from the working folder upwards.
$here = Get-Folder (Get-Location).ProviderPath
$top = $null
$dir = $here
while ($dir) {
    if (Test-Path -LiteralPath (Join-Path $dir '.git')) { $top = $dir; break }
    $parent = Split-Path -Parent $dir
    if (-not $parent -or $parent -eq $dir) { break }
    $dir = $parent
}
if (-not $top) { Fault "the folder $here is in no git checkout" }
if (Test-Path -LiteralPath (Join-Path $top '.git') -PathType Container) {
    $main = $top
} else {
    $admin = Get-AdminDir $top
    if (-not $admin) { Fault "the .git file of $top names no admin folder" }
    $gitDir = Split-Path -Parent (Split-Path -Parent $admin)
    if ((Split-Path -Leaf (Split-Path -Parent $admin)) -ine 'worktrees' -or (Split-Path -Leaf $gitDir) -ine '.git') {
        Fault "the admin folder of $top is not under a main checkout's .git\worktrees"
    }
    $main = Get-Folder (Split-Path -Parent $gitDir)
    $mark = Read-Mark $admin
    if ($mark -and $mark.Heavy) {
        Write-Output "heavy-place: the builder of $top holds a heavy place for its whole time (heavy=yes in its mark), so this run goes on at once"
        exit 0
    }
}

# 2. The owner's list, the project's config and the folder of the line.
$owner = Read-OwnerList
if (-not $owner.Exists) { Fault "the owner's list of projects is not there ($listPath)" }
if (-not $owner.Ok) { Fault $owner.Why }
if (-not (Test-Listed $owner.Listed $main)) { Fault "the project $main is not on the owner's list ($listPath)" }
$places = $owner.Places
$roots = Get-Roots $owner.Listed $main
$configPath = Join-Path $main '.claude\dispatch.json'
try {
    $config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Fault "the config file can't be read ($configPath)"
}
$claude = 'claude'
$found = $config.PSObject.Properties['claude']
if ($found -and $found.Value -and "$($found.Value)") { $claude = "$($found.Value)" }
try {
    [void][IO.Directory]::CreateDirectory($lineDir)
} catch {
    Fault "the folder of the line can't be made ($lineDir)"
}

# 3. This run's place: it waits under the script's own process, and is held under
# the test process.
$placePath = Join-Path $lineDir "run-$ProcessId-$testStarted.place"
$asked = [DateTime]::UtcNow
$selfStarted = (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString()
function Write-Run([switch]$Held) {
    $owned = if ($Held) { "pid=$ProcessId", "started=$testStarted" } else { "pid=$PID", "started=$selfStarted" }
    $text = (@("project=$main", "name=run-$ProcessId", 'kind=run', "label=$name", "held=$(if ($Held) { 'yes' } else { 'no' })",
            "asked=$(Format-Utc $asked)") + $owned + @("look=$(Format-Utc ([DateTime]::UtcNow))")) -join "`n"
    return (Write-WholeFile $placePath ($text + "`n"))
}
if (-not (Write-Run)) { Fault "its place could not be written in $lineDir" }
$script:ownPlace = $placePath

# One judge: the line, then the marks, then the rows, then the count. A builder
# counts only with a heavy mark, so the rows are read only when a worktree has
# one, and once in a look: the go lock orders the places and the marks, not the
# rows (a read of the CLI's list takes seconds).
$brokenSaid = @{}
$rows = $null
$judge = {
    $all = @(Read-Line $true -1)
    foreach ($bad in @($all | Where-Object { $_.Broken })) {
        if (-not $brokenSaid.ContainsKey($bad.File)) {
            $brokenSaid[$bad.File] = $true
            Write-Output "heavy-place: a place could not be read and holds nobody: $($bad.File)"
        }
    }
    $held = @($all | Where-Object { -not $_.Broken -and $_.Live -and $_.Held })
    $waiting = @(Sort-Line @($all | Where-Object { -not $_.Broken -and $_.Live -and -not $_.Held }))
    $mine = $waiting | Where-Object { $_.File -ieq $placePath } | Select-Object -First 1
    # @() around the whole: an if unrolls one place to a bare object, which has no Count in Windows PowerShell
    $ahead = @(if ($mine) { $waiting | Where-Object { $_.File -ine $placePath -and (Compare-Place $_ $mine) -lt 0 } } else { $waiting })
    $tops = Read-Tops $roots
    if ($null -eq $rows -and @($tops.Values | Where-Object { $_.Mark -and $_.Mark.Heavy }).Count -gt 0) {
        $rowsText = $null
        try { $rowsText = (& (Join-Path $PSScriptRoot 'read-rows.ps1') -Claude $claude) -join "`n" } catch { }
        if ("$rowsText".Trim()) { try { $rows = @($rowsText | ConvertFrom-Json | ForEach-Object { $_ }) } catch { $rows = $null } }
        if ($null -eq $rows) { Fault 'the session rows could not be read' }
    }
    $count = Measure-Heavy $tops $roots @($rows | Where-Object { $_ -and $_.state -ne 'stopped' -and $_.cwd }) $main
    $taken = $count.Live.Count + $held.Count
    $turn = $ahead.Count -lt [math]::Max(0, $places - $taken)
}

# The one gate to a held place: a look whose judge finds its turn takes the go
# lock (a start between its last look and its mark holds it; this run tries for
# up to 5 seconds), judges once more under it, and writes held=yes only there.
$tryGo = {
    $gotPlace = $false
    for ($try = 0; $try -lt 50 -and -not $script:goLock; $try++) {
        try {
            $script:goLock = New-Object -TypeName IO.FileStream -ArgumentList (Join-Path $lineDir 'go.lock'), ([IO.FileMode]::OpenOrCreate),
                ([IO.FileAccess]::ReadWrite), ([IO.FileShare]::None), 4096, ([IO.FileOptions]::DeleteOnClose)
        } catch {
            $script:goLock = $null
            Start-Sleep -Milliseconds 100
        }
    }
    if ($script:goLock) {
        . $judge
        if ($turn) {
            if (-not (Write-Run -Held)) { Fault "its place could not be written in $lineDir" }
            $script:ownPlace = $null
            $gotPlace = $true
        }
        $script:goLock.Dispose()
        $script:goLock = $null
    }
}

$waitFrom = [DateTime]::UtcNow
$number = 0
while ($true) {
    if (-not (Test-Running $ProcessId $testStarted)) {
        Close-Own
        Write-Output "heavy-place: the process $ProcessId ended while it waited, so no place was taken"
        exit 0
    }
    $rows = $null
    $gotPlace = $false
    . $judge
    if ($turn) { . $tryGo }
    if ($gotPlace) {
        $after = [math]::Round(([DateTime]::UtcNow - $waitFrom).TotalSeconds, 1)
        Write-Output "heavy-place: the test run $name (process $ProcessId) holds a heavy place now, after $after s, while that process runs"
        exit 0
    }
    if ($ahead.Count + 1 -ne $number) {
        $first = $number -eq 0
        $number = $ahead.Count + 1
        if ($first) {
            Write-Output "heavy-place: waits for a heavy place: number $number of $($waiting.Count) in the line; places $places, taken $taken"
        } else {
            Write-Output "heavy-place: number $number of $($waiting.Count) in the line now"
        }
    }
    if (([DateTime]::UtcNow - $waitFrom).TotalSeconds -ge $runLongestSeconds) {
        Close-Own
        [Console]::Error.WriteLine("heavy-place: this run waited $(Format-Span $runLongestSeconds), the longest wait, for a heavy place, and its turn did not come; the run stops")
        exit 1
    }
    Start-Sleep -Seconds $runLookSeconds
    if (-not (Write-Run)) { Fault "its place could not be written in $lineDir" }
}
