# What dispatch.ps1 and heavy-place.ps1 share (tools #648): the owner's list, the
# folder of the heavy line, the places in it, the marks of the worktrees and the
# one count of the heavy places taken. Both load this file with a dot, from beside
# themselves. It only defines; it reads and writes nothing when it is loaded.

# The owner's list of main checkouts. The profile folder comes from the system,
# not from an environment variable a session could set.
$listPath = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.claude\dispatch-projects.json'
# The heavy line's folder, beside the list.
$lineDir = Join-Path (Split-Path -Parent $listPath) 'heavy-line'
$utcForm = "yyyy-MM-dd'T'HH:mm:ss.fff'Z'"
$markFile = 'dispatch-mark'

# The owner's list: whether it is there, the projects, heavyPlaces (1 to 3; 1
# without the key). Ok is false, with the reason, when it can't be read or the
# key holds anything else. What a missing or bad list means is each script's own.
function Read-OwnerList {
    $result = [pscustomobject]@{ Ok = $true; Why = ''; Exists = $false; Listed = @(); Places = 1 }
    if (-not (Test-Path -LiteralPath $listPath -PathType Leaf)) { return $result }
    $result.Exists = $true
    try {
        $listFile = Get-Content -LiteralPath $listPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $result.Listed = @($listFile.projects)
    } catch {
        $result.Ok = $false
        $result.Why = "the owner's list of projects is not valid JSON: $listPath"
        return $result
    }
    if ($listFile -and $listFile.PSObject.Properties['heavyPlaces']) {
        $value = $listFile.heavyPlaces
        if (($value -is [int] -or $value -is [long]) -and $value -ge 1 -and $value -le 3) {
            $result.Places = [int]$value
        } else {
            $shown = if ($null -eq $value) { 'null' } else { ConvertTo-Json -InputObject $value -Compress -Depth 2 }
            $result.Ok = $false
            $result.Why = "heavyPlaces in the owner's list of projects must be a whole number from 1 to 3, and it is ${shown}: $listPath"
        }
    }
    return $result
}

function Test-Listed($Listed, [string]$Main) {
    @($Listed | Where-Object { $_ -and ("$_" -replace '/', '\').TrimEnd('\') -ieq $Main }).Count -gt 0
}

function Format-Utc([datetime]$Moment) {
    return $Moment.ToUniversalTime().ToString($utcForm, [Globalization.CultureInfo]::InvariantCulture)
}

function ConvertFrom-Utc([string]$Text) {
    $styles = [Globalization.DateTimeStyles]::AssumeUniversal -bor [Globalization.DateTimeStyles]::AdjustToUniversal
    $moment = [datetime]::MinValue
    if ([DateTime]::TryParseExact($Text, $utcForm, [Globalization.CultureInfo]::InvariantCulture, $styles, [ref]$moment)) {
        return $moment
    }
    return $null
}

function Format-Span([int]$Seconds) {
    if ($Seconds -ge 3600 -and $Seconds % 3600 -eq 0) { return "$($Seconds / 3600) hours" }
    if ($Seconds -ge 60 -and $Seconds % 60 -eq 0) { return "$($Seconds / 60) minutes" }
    return "$Seconds seconds"
}

# One spelling of a folder: slashes one way, no doubled or trailing slash, no case.
function Get-DirKey([string]$Path) {
    $q = $Path -replace '/', '\'
    $lead = ''
    if ($q.StartsWith('\\')) { $lead = '\\'; $q = $q.Substring(2) }
    return ($lead + ($q -replace '\\+', '\').TrimEnd('\')).ToLowerInvariant()
}

function Get-Folder([string]$Path) {
    ($Path -replace '/', '\').TrimEnd('\')
}

# Whether a process runs: its id and its start time both match.
function Test-Running([long]$ProcId, [string]$Started) {
    if ($ProcId -le 0 -or $ProcId -gt [int]::MaxValue) { return $false }
    $proc = Get-Process -Id ([int]$ProcId) -ErrorAction SilentlyContinue
    if (-not $proc) { return $false }
    try { return ($proc.StartTime.ToFileTimeUtc().ToString() -eq $Started) } catch { return $false }
}

# The top of the builder worktree a folder is in, under <root>\.claude\worktrees,
# or $null when the folder is not in one.
function Get-WorktreeTop([string]$Cwd, [string]$Root) {
    $prefix = (Get-Folder $Root) + '\.claude\worktrees\'
    $folder = Get-Folder $Cwd
    if ($folder.Length -le $prefix.Length -or -not $folder.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { return $null }
    return $prefix + $folder.Substring($prefix.Length).Split('\')[0]
}

# The worktree's own admin folder (<main>\.git\worktrees\<id>), named by the
# one line of the worktree's .git file. Git removes it with the worktree.
function Get-AdminDir([string]$Top) {
    $dotGit = Join-Path $Top '.git'
    if (-not (Test-Path -LiteralPath $dotGit -PathType Leaf)) { return $null }
    try {
        $line = @(Get-Content -LiteralPath $dotGit -TotalCount 1 -Encoding UTF8)[0]
    } catch {
        return $null
    }
    if ("$line" -notmatch '^gitdir:\s*(.+?)\s*$') { return $null }
    $dir = $Matches[1] -replace '/', '\'
    if (-not [IO.Path]::IsPathRooted($dir)) { $dir = Join-Path $Top $dir }
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { return $null }
    return $dir
}

# The mark: a file of four lines in the admin folder, written by dispatch.ps1 for
# every -Apply dispatch (heavy=yes|no, name, the script's process id and start
# time). A worktree counts as live when a session row is in it, or when the
# process that wrote its mark still runs: that covers the setup list, before
# the session has a row. A dead writer with no row is not live, so a stale
# mark holds nothing.
function Read-Mark([string]$Admin) {
    $path = Join-Path $Admin $markFile
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { return $null }
    $fields = @{}
    try {
        foreach ($line in (Get-Content -LiteralPath $path -Encoding UTF8)) {
            if ("$line" -match '^(\w+)=(.*)$') { $fields[$Matches[1]] = $Matches[2].Trim() }
        }
    } catch {
        return $null
    }
    $inFlight = $false
    if ($fields['pid'] -match '^\d+$' -and $fields['started'] -match '^\d+$') {
        $inFlight = Test-Running ([long]$fields['pid']) $fields['started']
    }
    return [pscustomobject]@{ Heavy = ($fields['heavy'] -eq 'yes'); InFlight = $inFlight; Name = "$($fields['name'])" }
}

# A file is written whole: to a file of its own, then moved over the old one, so a
# reader never meets half of it. UTF-8 with no byte-order mark. Five tries, 100 ms
# apart, while another run has it open.
function Write-WholeFile([string]$Path, [string]$Text) {
    $spare = "$Path.$PID.tmp"
    for ($try = 0; $try -lt 5; $try++) {
        try {
            [IO.File]::WriteAllText($spare, $Text, (New-Object Text.UTF8Encoding($false)))
            if ([IO.File]::Exists($Path)) {
                [IO.File]::Replace($spare, $Path, [NullString]::Value)
            } else {
                [IO.File]::Move($spare, $Path)
            }
            return $true
        } catch {
            Start-Sleep -Milliseconds 100
        }
    }
    try { [IO.File]::Delete($spare) } catch { }
    return $false
}

# A place is removed with up to five tries, 100 ms apart, as it is written:
# another run may have it open for a read at that moment (M7).
function Remove-PlaceFile([string]$Path) {
    for ($try = 0; $try -lt 5; $try++) {
        try {
            [IO.File]::Delete($Path)
            return
        } catch {
            Start-Sleep -Milliseconds 100
        }
    }
    # A place that cannot be removed holds nobody once its process ends.
}

# One place, or $null when there is no file. A file that can't be read, or lacks
# a field, is Broken: it holds nobody. A place is Live while its process runs
# (id and start time both match). Two kinds: a start's (no kind line), and a test
# run's (kind=run, with its label and held=yes once it holds a place). A held one
# names the test process; a run that waits, the script that waits.
function Read-Place([string]$Path) {
    if (-not [IO.File]::Exists($Path)) { return $null }
    $text = $null
    for ($try = 0; $try -lt 3 -and $null -eq $text; $try++) {
        try { $text = [IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8) } catch { Start-Sleep -Milliseconds 100 }
    }
    $broken = [pscustomobject]@{ File = $Path; Broken = $true; Live = $false }
    if ($null -eq $text) { return $broken }
    $f = @{}
    foreach ($line in ($text -split "`r?`n")) {
        if ($line -match '^(\w+)=(.*)$') { $f[$Matches[1]] = $Matches[2].Trim() }
    }
    $asked = ConvertFrom-Utc "$($f['asked'])"
    $look = ConvertFrom-Utc "$($f['look'])"
    if (-not $f['project'] -or "$($f['name'])" -notmatch '^[a-z0-9][a-z0-9-]{0,62}$' -or $null -eq $asked -or
        $null -eq $look -or "$($f['pid'])" -notmatch '^\d{1,10}$' -or "$($f['started'])" -notmatch '^\d{1,20}$') {
        return $broken
    }
    $isRun = $f.ContainsKey('kind')
    if ($isRun -and ($f['kind'] -ne 'run' -or $f['held'] -notin @('yes', 'no'))) { return $broken }
    $procId = [long]$f['pid']
    return [pscustomobject]@{
        File = $Path; Broken = $false; Live = (Test-Running $procId $f['started']); Project = $f['project']; Name = $f['name']
        Asked = $asked; Look = $look; Pid = $procId; Run = $isRun; Held = ($isRun -and $f['held'] -eq 'yes')
        Label = "$($f['label'])"
    }
}

# Every place in the folder. With -Prune a dead test run's place is removed at
# once (it gives no turn back), and a dead start's place whose last look is older
# than KeepSeconds (none when it is below 0). Each is read twice, so a place just
# taken again is left.
function Read-Line([bool]$Prune, [int]$KeepSeconds) {
    $places = @()
    if (-not [IO.Directory]::Exists($lineDir)) { return $places }
    $gone = {
        param($p)
        $p -and -not $p.Broken -and -not $p.Live -and
            ($p.Run -or ($KeepSeconds -ge 0 -and ([DateTime]::UtcNow - $p.Look).TotalSeconds -gt $KeepSeconds))
    }
    foreach ($file in @([IO.Directory]::GetFiles($lineDir, '*.place') | Where-Object { $_.EndsWith('.place') })) {
        $place = Read-Place $file
        if ($null -eq $place) { continue }
        if ($Prune -and (& $gone $place) -and (& $gone (Read-Place $file))) {
            Remove-PlaceFile $file
            continue
        }
        $places += $place
    }
    return $places
}

# The order of the line: the time first asked, then project, then name.
function Compare-Place($A, $B) {
    $order = $A.Asked.CompareTo($B.Asked)
    if ($order -eq 0) { $order = [string]::Compare($A.Project, $B.Project, [StringComparison]::OrdinalIgnoreCase) }
    if ($order -eq 0) { $order = [string]::CompareOrdinal($A.Name, $B.Name) }
    return $order
}

function Sort-Line($Places) {
    $sorted = New-Object System.Collections.ArrayList
    foreach ($place in @($Places | Where-Object { $_ })) {
        $at = 0
        while ($at -lt $sorted.Count -and (Compare-Place $sorted[$at] $place) -le 0) { $at++ }
        $sorted.Insert($at, $place)
    }
    return $sorted.ToArray()
}

# The projects whose builders count: the owner's list, and this one.
function Get-Roots($Listed, [string]$Main) {
    return @(@($Listed | Where-Object { $_ } | ForEach-Object { Get-Folder "$_" }) + $Main | Select-Object -Unique)
}

# Every worktree of every project read, and its mark, before the rows.
function Read-Tops($Roots) {
    $tops = @{}
    foreach ($root in $Roots) {
        $dir = (Get-Folder $root) + '\.claude\worktrees'
        if (Test-Path -LiteralPath $dir -PathType Container) {
            foreach ($d in @(Get-ChildItem -LiteralPath $dir -Directory -ErrorAction SilentlyContinue)) {
                $admin = Get-AdminDir $d.FullName
                $tops[$d.FullName.ToLowerInvariant()] = [pscustomobject]@{
                    Top = $d.FullName; Root = $root; Rows = @(); Admin = $admin; Read = $true
                    Mark = $(if ($admin) { Read-Mark $admin } else { $null })
                }
            }
        }
    }
    return $tops
}

# The one count (tools #648), after the rows: the heavy builders at work and the
# idle ones, the live rows whose worktree names no admin folder, and this
# project's dispatches still in their setup. A builder holds a place only while
# it is at work: a worktree whose rows are all idle does not, whatever their
# state says. A row with no status or an unknown one, and a dispatch still in
# its setup, hold. The test runs that hold a place are counted beside these.
function Measure-Heavy($Tops, $Roots, $LiveRows, [string]$Main) {
    foreach ($row in $LiveRows) {
        foreach ($root in $Roots) {
            $top = Get-WorktreeTop ([string]$row.cwd) $root
            if (-not $top) { continue }
            $key = $top.ToLowerInvariant()
            if (-not $Tops.ContainsKey($key)) {
                $Tops[$key] = [pscustomobject]@{ Top = $top; Root = $root; Rows = @(); Admin = $null; Read = $false; Mark = $null }
            }
            $Tops[$key].Rows += $row
            break
        }
    }
    $live = @()
    $idle = @()
    $unread = 0
    $starting = 0
    foreach ($entry in $Tops.Values) {
        if (-not $entry.Read) {
            $entry.Admin = Get-AdminDir $entry.Top
            $entry.Mark = if ($entry.Admin) { Read-Mark $entry.Admin } else { $null }
        }
        $mark = $entry.Mark
        if ($entry.Rows.Count -gt 0 -and -not $entry.Admin) { $unread++ }
        $running = $mark -and $mark.InFlight
        if ($running -and $entry.Rows.Count -eq 0 -and (Get-Folder $entry.Root) -ieq $Main) { $starting++ }
        if ($mark -and $mark.Heavy -and ($entry.Rows.Count -gt 0 -or $running)) {
            $who = if ($entry.Rows.Count -gt 0) { [string]$entry.Rows[0].name } else { $mark.Name }
            $atWork = $running -or @($entry.Rows | Where-Object { "$($_.status)" -ine 'idle' }).Count -gt 0
            if ($atWork) {
                $live += [pscustomobject]@{ Name = $who; Top = $entry.Top }
            } else {
                $idle += [pscustomobject]@{ Name = $who; Top = $entry.Top }
            }
        }
    }
    return [pscustomobject]@{ Live = @($live | Sort-Object Name); Idle = $idle; Unread = $unread; Starting = $starting }
}

# How a test run that holds a place is named in a line.
function Format-Run($Place) {
    $label = if ($Place.Label) { $Place.Label } else { $Place.Name }
    return "the test run $label (process $($Place.Pid), $($Place.Project))"
}
