<#
.SYNOPSIS
  Start one builder session in its own worktree, at the tier planning set.

.DESCRIPTION
  The fixed steps of a dispatch, so no manager session types them by hand:

    1. read <main checkout>\.claude\dispatch.json (no file, no run)
    2. take the tier's model, effort and turn cap (no tier, no dispatch);
       -TurnCap may only lower the cap, and the cap is advice in the prompt:
       the start command has no turn-limit option
    3. read the prompt file (a double quote in it is refused)
    4. read the deny list from the builders' settings file, and the
       -Profile's rules from the owner's profiles file (unknown: refused)
    5. unless the worktree is there: git fetch origin in the main checkout,
       then make the worktree .claude\worktrees\<Name> on branch
       worktree-<Name>, with no upstream, at refs/remotes/<-Base> (default
       origin/main); a failed fetch or a missing base stops the run before
       anything is made
    6. run one of the project's two setup lists in it: setup by default,
       setupFull with -FullSetup (an empty or missing setupFull is refused
       before step 5), none with -NoSetup, which wins over -FullSetup
    7. start the session in the background
    8. before step 5, read claude agents --json and set aside the ids of
       rows already named <Name>; after step 7, wait up to 30 s (a look
       every 2 s) for a new row (the default list holds live rows only)
       with a pid, a status and the worktree as cwd; if not, stop each new
       row by its short id, wait up to 10 s for it to leave the list, and
       report what the list shows
    9. the memory hold, right after the first read of step 8 and before
       step 5: read the machine's available physical memory in MB (the
       figures come from read-memory.ps1, beside this script) and count
       this project's live builders, the rows of that read whose folder is
       under <main checkout>\.claude\worktrees. The floor for the new
       builder is the list's value at that count: memoryFloors of the
       config (default one value, 7168, so the floor is the same at every
       count). A longer list of the project's own still rises: the first
       value with no live builder, the second with one, and so on; past
       the end, each further builder adds the list's last step. Available memory below the floor, or a
       memory read that fails, refuses the run before anything is made.
       The rate of pages read in and the share of the commit limit in use
       are printed on the same line and decide nothing
   10. the heavy hold, with -Heavy: refuse when as many live builders of the
       projects on the owner's list (and this one) are marked heavy as there
       are heavy places, and name them all. The places are the key
       heavyPlaces of the owner's list of projects, a whole number from 1 to
       3; without the key there is one place, and any other value is refused
       with the file and the value named. The printed heavy: line says how
       many places there are and how many are taken. The mark
       is the file dispatch-mark in the builder's worktree admin folder,
       the folder named by the worktree's own .git file (under the main
       checkout's .git\worktrees, never under a .claude folder). With
       -Apply the script writes it for every dispatch, heavy=yes or no,
       after step 5 and before the setup list, with its own process id; a
       worktree is live when a session row is in it or when that process
       still runs, so a second dispatch sees one that is still setting up.
       A live heavy builder holds only while it is at work: a worktree
       whose rows all say status idle holds nothing, whatever their state
       is, and the printed line names the builder passed over. One row of
       the worktree with any other status, a row with no status, and a
       dispatch still in its setup hold it as before.
       Git deletes the mark with the worktree. A dispatch without -Heavy
       into a worktree where a heavy builder is live leaves its mark as it
       is. A dispatch without -Heavy is never held by a heavy builder.
       The first read of the rows (read-rows.ps1, beside this script) runs
       the config's claude command only for a project on the owner's list,
       so a dry run elsewhere runs nothing from that folder's config

   11. the heavy line, with -Heavy (tools #550): heavy starts go in the order
       they asked. The line is the folder heavy-line beside the owner's list
       of projects, one file (a place) for each start that waits: the
       project, the name, when it first asked, its process id and start
       time, and the time of its last look, in UTC. A place counts while its
       process runs. The order is the time it first asked, then project,
       then name. A start's turn has come when fewer places stand before it
       than heavy places are free; a start with no place has every place
       before it. So a heavy -Apply without -Wait is refused (the line hold)
       while as many wait as places are free, and the refusal names who is
       first. A heavy run of the same project and name is refused while one
       waits. -Wait (only with -Heavy and -Apply): a start that meets the
       memory hold, the heavy hold or the line hold takes a place and looks
       again every 60 seconds; when no hold stands it reads the owner's list,
       the settings file, the ticket, the rows, the memory and the worktree
       afresh (a builder of its name live in the worktree by then refuses
       it), then goes on. A
       place whose process ended holds nobody, but the same project and name
       that asks again with -Wait within 30 minutes of its last look gets its
       old time back; later it starts at the end. A dead place older than
       that is removed by the next heavy -Apply. The run removes its own
       place after the heavy mark is written, and at a refusal, an error and
       the longest wait, 8 hours, which refuses. A file that can't be read
       holds nobody and gets one printed line. A start without -Heavy never
       reads the folder

  -OverrideReason <text>: with a non-empty reason, the memory hold, the
  heavy hold and the line hold do not refuse, and -Wait does not wait. The script prints the figures it read, the word
  override and the reason, and goes on. An empty reason is refused. Every
  other refusal stands. The owner's word for it is the manager's to carry:
  the skill says when it may be passed.

  Dry run by default: steps 1 to 4 are done, steps 8 (the first read), 9
  and 10 are read and judged (the figures and whether an apply run would
  hold are printed, and nothing is refused on memory), every command of
  steps 5 to 8 is printed, and nothing is changed. The dry run does not
  fetch: it prints the base with its commit as of the last fetch. Pass
  -Apply to act.

  The permission mode is dontAsk. No parameter and no config key changes
  it, so a builder is never started in a mode that skips permission checks.

  dispatch.json is the project owner's file, like a settings file: its
  setup commands are run as written. See the README for its keys.

  -Apply acts only in a main checkout the owner has listed in
  <user profile>\.claude\dispatch-projects.json. A config file alone is not
  enough: a session could write one in a folder of its own.

  The builder's own GitHub token (tools #526, step 3 of #191). It applies only
  to a project whose dispatch.json has the key builderToken (repository,
  folder, app); without the key nothing here changes.
    - The settings file the session gets (the builders' file, or the profile's
      baseSettings file) has to hold env.GH_CONFIG_DIR, equal to
      builderToken.folder as a path. Missing or another folder is refused, since
      that builder would act with the owner's login. The env line in a project
      with no builderToken is refused too.
    - With -Apply, after the holds and before anything is made, the script runs
      app_token.py start <main checkout>, beside this script, with a Python 3.8
      or later found as py -3, python or python3 on PATH (a project's .venv is
      not needed: the script uses the standard library only). A missing Python,
      or an exit code other than 0, refuses the start with one line; what the
      script printed is shown only with anything that looks like a key, a JWT
      or a token taken out, and never on success.
    - A dry run makes no token. It says that a start would get one, which
      Python it found, and whether the settings file holds the env line.
  The ticket:
    -Ticket <number or full issue URL>: one GraphQL call reads the issue's
      body, author and last editor, and the login gh is signed in as. The start
      is refused when the author, or the last editor if there is one, is not
      that login with the type User (an App's name can begin with the login, or
      equal it), and when the answer cannot be read. The Tier: and Profile:
      lines found are printed; a -Tier or -Profile that differs gets one line
      and the run goes on. With builderToken, the issue must be in
      builderToken.repository. Without the key -Ticket works the same.
    -NoTicket <reason>: for a job in no plan. The reason is printed. With
      builderToken, -Apply with neither -Ticket nor -NoTicket is refused.

.EXAMPLE
  .\dispatch.ps1 -Name fix-42 -Tier low -PromptFile C:\briefs\fix-42.txt
  .\dispatch.ps1 -Name fix-42 -Tier low -PromptFile C:\briefs\fix-42.txt -Apply
  .\dispatch.ps1 -Name find-7 -Tier medium -PromptFile C:\briefs\find-7.txt -Profile research
  .\dispatch.ps1 -Name big-9 -Tier high -PromptFile C:\briefs\big-9.txt -FullSetup
  .\dispatch.ps1 -Name pbi-3 -Tier medium -PromptFile C:\briefs\pbi-3.txt -Heavy
  .\dispatch.ps1 -Name pbi-3 -Tier medium -PromptFile C:\briefs\pbi-3.txt -Heavy -Wait -Apply
  .\dispatch.ps1 -Name fix-42 -Tier low -PromptFile C:\briefs\fix-42.txt -Apply -OverrideReason 'owner word, one more builder'
  .\dispatch.ps1 -Name fix-42 -Tier low -PromptFile C:\briefs\fix-42.txt -Ticket 526 -Apply
  .\dispatch.ps1 -Name fix-42 -Tier low -PromptFile C:\briefs\fix-42.txt -NoTicket 'owner word, a job in no plan' -Apply
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [string]$Tier,
    [Parameter(Mandatory = $true)][string]$PromptFile,
    [int]$TurnCap,
    [string]$Base = 'origin/main',
    [string]$Profile,
    [string]$Project = (Get-Location).Path,
    [switch]$NoSetup,
    [switch]$FullSetup,
    [switch]$Heavy,
    [switch]$Wait,
    [string]$OverrideReason,
    [string]$Ticket,
    [string]$NoTicket,
    [switch]$Apply
)

$ErrorActionPreference = 'Stop'

# Tier defaults; a project's dispatch.json may override a tier under "tiers".
$tiers = @{
    haiku  = @{ model = 'claude-haiku-5-5'; effort = 'medium'; turnCap = 15 }
    low    = @{ model = 'claude-sonnet-5-5'; effort = 'medium'; turnCap = 30 }
    medium = @{ model = 'claude-sonnet-5-5'; effort = 'high'; turnCap = 80 }
    high   = @{ model = 'claude-opus-5-5'; effort = 'medium'; turnCap = 200 }
}
$mode = 'dontAsk'

# The mark this run wrote (step 5a), or $null. Close-Mark ends the run's claim
# on it: it drops the process lines, keeps heavy= and name=, so a run that has
# ended no longer counts as in flight even when the window it ran in stays open
# (there $PID is the window's process, not this run's). It runs on every refusal,
# on an uncaught error (the trap below) and at the end of a good run.
$script:ownMark = $null
function Close-Mark {
    if (-not $script:ownMark) { return }
    $path = $script:ownMark
    $script:ownMark = $null
    try {
        $kept = @(Get-Content -LiteralPath $path -Encoding UTF8 | Where-Object { "$_" -match '^(heavy|name)=' })
        Set-Content -LiteralPath $path -Value $kept -Encoding ascii
    } catch {
        # A mark that cannot be closed stays; its writer's end or the worktree's removal clears it.
    }
}

# The heavy line (tools #550): this run's place, or $null, and the lock it holds
# while it waits. The times: a look every 60 s, a turn kept 30 minutes after its
# process ends, and 8 hours as the longest wait.
$lineLookSeconds = 60
$lineKeepSeconds = 1800
$lineLongestSeconds = 28800
$script:ownPlace = $null
$script:placeLock = $null
# The go lock (N1): one file in the folder of the line, held with no sharing by
# the one heavy start that is between its last look and its mark.
$script:goLock = $null
$script:placeAsked = $null
$script:placeStarted = 0
$utcForm = "yyyy-MM-dd'T'HH:mm:ss.fff'Z'"

function Format-Utc([datetime]$Moment) {
    return $Moment.ToUniversalTime().ToString($utcForm, [Globalization.CultureInfo]::InvariantCulture)
}

# A place is written whole: to a file of its own, then moved over the place, so a
# reader never meets half of it. UTF-8 with no byte-order mark. A dead place
# (Close-Place -Keep) names no process, and keeps its time for 30 minutes.
function Write-Place([string]$Path, [datetime]$Asked, [switch]$Dead) {
    $procId = if ($Dead) { 0 } else { $PID }
    $started = if ($Dead) { 0 } else { $script:placeStarted }
    $text = (@("project=$main", "name=$Name", "asked=$(Format-Utc $Asked)", "pid=$procId", "started=$started",
            "look=$(Format-Utc ([DateTime]::UtcNow))") -join "`n") + "`n"
    $spare = "$Path.$PID.tmp"
    for ($try = 0; $try -lt 5; $try++) {
        try {
            [IO.File]::WriteAllText($spare, $text, (New-Object Text.UTF8Encoding($false)))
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

# A place is removed with up to five tries, 100 ms apart, as Write-Place writes
# it: another run may have it open for a read at that moment (M7).
function Remove-PlaceFile([string]$Path) {
    for ($try = 0; $try -lt 5; $try++) {
        try {
            [IO.File]::Delete($Path)
            return
        } catch {
            Start-Sleep -Milliseconds 100
        }
    }
    # A place that cannot be removed holds nobody once this process ends.
}

# Ends this run's place: removed, or with -Keep (a stop) left as a dead place.
function Close-Place([switch]$Keep) {
    $path = $script:ownPlace
    $script:ownPlace = $null
    if ($path) {
        if ($Keep) {
            try { [void](Write-Place $path $script:placeAsked -Dead) } catch { }
        } else {
            Remove-PlaceFile $path
        }
    }
    if ($script:placeLock) {
        try { $script:placeLock.Dispose() } catch { }
        $script:placeLock = $null
    }
    Close-Go
}

# Lets the go lock go; the file is deleted on close. The system lets it go too
# when the process ends.
function Close-Go {
    if ($script:goLock) {
        try { $script:goLock.Dispose() } catch { }
        $script:goLock = $null
    }
}
trap { Close-Mark; Close-Place; break }

function Refuse([string]$Why) {
    Close-Mark
    Close-Place
    [Console]::Error.WriteLine("dispatch refused: $Why")
    exit 2
}

function Show([string[]]$Command) {
    # One printed line per command, each argument on show as it is passed.
    ($Command | ForEach-Object { if ($_ -match '[\s"]') { "'$_'" } else { $_ } }) -join ' '
}

if ($Name -notmatch '^[a-z0-9][a-z0-9-]{0,62}$') {
    Refuse "the name must be lower-case letters, digits and hyphens: $Name"
}
if ($Wait -and -not ($Heavy -and $Apply)) {
    Refuse '-Wait takes a place in the heavy line, so it is passed with both -Heavy and -Apply'
}
if ($PSBoundParameters.ContainsKey('OverrideReason') -and -not "$OverrideReason".Trim()) {
    Refuse '-OverrideReason is empty. An override is passed with its reason, one line of text'
}
$overridden = [bool]"$OverrideReason".Trim()
$ticketGiven = $PSBoundParameters.ContainsKey('Ticket')
$noTicketGiven = $PSBoundParameters.ContainsKey('NoTicket')
if ($ticketGiven -and -not "$Ticket".Trim()) {
    Refuse '-Ticket is empty. Pass an issue number or a full issue URL'
}
if ($noTicketGiven -and -not "$NoTicket".Trim()) {
    Refuse '-NoTicket is empty. A job in no plan is passed with its reason, one line of text'
}
if ($ticketGiven -and $noTicketGiven) {
    Refuse '-Ticket and -NoTicket were both passed. A dispatch is for one ticket, or for a job in no plan, not both'
}

# 1. The main checkout and its config.
$common = (& git -C $Project rev-parse --path-format=absolute --git-common-dir 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $common) { Refuse "not a git checkout: $Project" }
$main = (Split-Path -Parent ($common -replace '/', '\')).TrimEnd('\')

# The worktree's base: a remote-tracking branch of origin, never a bare value
# that could pass for a flag of git.
if ($Base -cnotmatch '^origin/[A-Za-z0-9_][A-Za-z0-9._/-]*$' -or $Base.Contains('..') -or $Base.EndsWith('/') -or $Base.EndsWith('.lock')) {
    Refuse "-Base must be origin/<branch>, with the branch of an open PR or main: $Base"
}

$configPath = Join-Path $main '.claude\dispatch.json'
if (-not (Test-Path -LiteralPath $configPath -PathType Leaf)) {
    Refuse "no config file. The project owner creates $configPath from the plugin's templates\dispatch.json"
}
try {
    $config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Refuse "the config file is not valid JSON: $configPath"
}

function Setting([string]$Key, $Default) {
    $found = $config.PSObject.Properties[$Key]
    if ($null -eq $found -or $null -eq $found.Value -or "$($found.Value)" -eq '') { return $Default }
    return $found.Value
}

$agent = Setting 'agent' $null
$settingsRel = Setting 'buildersSettings' $null
$claude = Setting 'claude' 'claude'
$readLine = [string](Setting 'readLine' '')
if (-not $agent) { Refuse 'the config file names no agent' }
if (-not $settingsRel) { Refuse 'the config file names no buildersSettings file' }
if ($readLine.Contains('"')) { Refuse 'the readLine of the config file holds a double quote' }

# The floors of the memory hold, in MB, by the count of this project's live
# builders. The script's own default is one value, 7168, so the floor is the
# same at every count; the config may give a longer list under memoryFloors,
# and that one still rises with each live builder. The script only reads the
# config, never writes it.
$floors = @(Setting 'memoryFloors' @(7168))
foreach ($floor in $floors) {
    if ($floor -is [bool] -or $floor -isnot [ValueType] -or [double]$floor -le 0) {
        Refuse "memoryFloors in the config file must be a list of numbers of MB above zero: $floor"
    }
}
$floors = @($floors | ForEach-Object { [double]$_ })

# The setup list: setup by default, setupFull with -FullSetup, none with
# -NoSetup, which wins. In both lists a line that is empty after a trim is
# not a line: it is dropped before the list is printed or run. An empty
# setupFull is refused here, before anything is made.
function SetupList([string]$Key) {
    return @(Setting $Key @() | Where-Object { "$_".Trim() -ne '' })
}

if ($NoSetup) {
    $setupName = ''
    $setup = @()
} elseif ($FullSetup) {
    $setupName = 'setupFull'
    $setup = @(SetupList 'setupFull')
    if ($setup.Count -eq 0) {
        Refuse '-FullSetup was passed, but the config file has no setupFull list or it is empty. The owner fills setupFull in the config, or the dispatch runs without -FullSetup'
    }
} else {
    $setupName = 'setup'
    $setup = @(SetupList 'setup')
}

# 2. The tier.
if (-not $Tier) { Refuse 'no tier, no dispatch. Planning sets the tier; pass it with -Tier' }
$Tier = $Tier.ToLowerInvariant()
if (-not $tiers.ContainsKey($Tier)) { Refuse "the tier must be haiku, low, medium or high: $Tier" }
$chosen = $tiers[$Tier].Clone()
$over = Setting 'tiers' $null
if ($over -and $over.PSObject.Properties[$Tier]) {
    foreach ($key in 'model', 'effort', 'turnCap') {
        $value = $over.$Tier.PSObject.Properties[$key]
        if ($value -and $value.Value) { $chosen[$key] = $value.Value }
    }
}
$tierCap = [int]$chosen.turnCap
if ($PSBoundParameters.ContainsKey('TurnCap')) {
    # The flag only lowers the tier's cap; raising one is the owner's, in dispatch.json.
    if ($TurnCap -le 0) { Refuse "-TurnCap must be above zero: $TurnCap" }
    if ($TurnCap -gt $tierCap) {
        Refuse "-TurnCap $TurnCap is above the $Tier tier's cap of $tierCap. The flag only lowers a cap; the owner raises one under tiers in the config file"
    }
    $chosen.turnCap = $TurnCap
}

# 3. The prompt.
if (-not (Test-Path -LiteralPath $PromptFile -PathType Leaf)) { Refuse "no prompt file: $PromptFile" }
$brief = (Get-Content -LiteralPath $PromptFile -Raw -Encoding UTF8).Trim()
if (-not $brief) { Refuse "the prompt file is empty: $PromptFile" }
if ($brief.Contains('"')) {
    Refuse 'the prompt file holds a double quote. PowerShell cuts the prompt off at the first one; reword it'
}
$prompt = (@($readLine, $brief, "Or stop after $($chosen.turnCap) turns.") | Where-Object { $_ }) -join "`n`n"

# 4. The deny list, from the one place it is kept.
$settingsPath = Join-Path $main $settingsRel
if (-not (Test-Path -LiteralPath $settingsPath -PathType Leaf)) {
    Refuse "no builders' settings file: $settingsPath"
}
try {
    $deny = @((Get-Content -LiteralPath $settingsPath -Raw -Encoding UTF8 | ConvertFrom-Json).permissions.deny)
} catch {
    Refuse "the builders' settings file is not valid JSON: $settingsPath"
}
$deny = @($deny | Where-Object { $_ })
if ($deny.Count -eq 0) { Refuse "the builders' settings file has no deny rule: $settingsPath" }

# 4a. The profile, from the owner's profiles file. It only adds: its allows
# go on --allowedTools, its denies after the shared ones on --disallowedTools.
$profileAllow = @()
$profileDeny = @()
$sharedSettingsPath = $null
if ($Profile) {
    if ($Profile -cnotmatch '^[a-z0-9][a-z0-9-]{0,62}$') {
        Refuse "the profile name must be lower-case letters, digits and hyphens: $Profile"
    }
    $profilesRel = Setting 'buildersProfiles' $null
    if (-not $profilesRel) { Refuse 'a profile was named, but the config file names no buildersProfiles file' }
    $profilesPath = Join-Path $main $profilesRel
    if (-not (Test-Path -LiteralPath $profilesPath -PathType Leaf)) { Refuse "no profiles file: $profilesPath" }
    try {
        $profiles = (Get-Content -LiteralPath $profilesPath -Raw -Encoding UTF8 | ConvertFrom-Json).profiles
    } catch {
        Refuse "the profiles file is not valid JSON: $profilesPath"
    }
    $known = @()
    if ($profiles) { $known = @($profiles.PSObject.Properties | Where-Object { -not $_.Name.StartsWith('//') }) }
    $found = $known | Where-Object { $_.Name -ceq $Profile } | Select-Object -First 1
    if (-not $found) {
        $names = if ($known.Count) { ($known | ForEach-Object { $_.Name }) -join ', ' } else { 'none' }
        Refuse "unknown profile: $Profile. The profiles file has: $names"
    }
    $profileAllow = @(@($found.Value.allow) | Where-Object { $_ })
    $profileDeny = @(@($found.Value.deny) | Where-Object { $_ })
    $baseRel = $found.Value.PSObject.Properties['baseSettings']
    if ($profileAllow.Count + $profileDeny.Count -eq 0 -and -not ($baseRel -and "$($baseRel.Value)")) {
        Refuse "the profile $Profile has no rule and no baseSettings file"
    }
    foreach ($rule in $profileAllow + $profileDeny) {
        if ($rule -isnot [string]) { Refuse "a rule of the profile $Profile is not a string: $rule" }
        if ($rule.Contains('"')) { Refuse "a rule of the profile $Profile holds a double quote: $rule" }
        if ($rule.EndsWith('\')) { Refuse "a rule of the profile $Profile ends in a backslash: $rule" }
    }

    # A base file takes the shared file's place on --settings, so it must
    # hold every shared deny itself; the shared denies are passed on as well.
    if ($baseRel -and "$($baseRel.Value)") {
        $basePath = Join-Path $main "$($baseRel.Value)"
        if (-not (Test-Path -LiteralPath $basePath -PathType Leaf)) {
            Refuse "no base settings file for the profile ${Profile}: $basePath"
        }
        try {
            $baseDeny = @((Get-Content -LiteralPath $basePath -Raw -Encoding UTF8 | ConvertFrom-Json).permissions.deny)
        } catch {
            Refuse "the base settings file of the profile $Profile is not valid JSON: $basePath"
        }
        $missing = @($deny | Where-Object { $baseDeny -cnotcontains $_ })
        if ($missing.Count) {
            Refuse "the base settings file of the profile $Profile lacks $($missing.Count) shared deny rules, first: $($missing[0])"
        }
        $sharedSettingsPath = $settingsPath
        $settingsPath = $basePath
    }
}

# No value may pass for a flag of the CLI: a leading hyphen is refused.
$values = @{ agent = $agent; model = $chosen.model; effort = $chosen.effort; prompt = $prompt }
foreach ($key in $values.Keys) {
    if ("$($values[$key])".TrimStart().StartsWith('-')) { Refuse "the $key starts with a hyphen" }
}
foreach ($rule in $deny + $profileDeny) {
    if ("$rule".TrimStart().StartsWith('-')) { Refuse "a deny rule starts with a hyphen: $rule" }
}
foreach ($rule in $profileAllow) {
    if ("$rule".TrimStart().StartsWith('-')) { Refuse "an allow rule starts with a hyphen: $rule" }
}

# 4b. The builder's own GitHub token and the ticket (tools #526). Everything in
# this block is read and judged in both modes and makes nothing; a project with
# no builderToken and no -Ticket passes through it unchanged.
$extraLines = @()
$tokenProp = $config.PSObject.Properties['builderToken']
$hasToken = $null -ne $tokenProp
$tokenFolder = $null
$tokenRepository = $null
if ($hasToken) {
    $bt = $tokenProp.Value
    if ($null -eq $bt -or $bt -isnot [pscustomobject]) {
        Refuse "builderToken in the config file must be an object with repository and folder. The owner fixes $configPath"
    }
    $folderProp = $bt.PSObject.Properties['folder']
    if ($null -eq $folderProp -or $folderProp.Value -isnot [string] -or $folderProp.Value -notmatch '^([A-Za-z]:[\\/]|\\\\)') {
        Refuse 'builderToken.folder in the config file must be a full path'
    }
    $tokenFolder = [string]$folderProp.Value
    $repoProp = $bt.PSObject.Properties['repository']
    if ($null -eq $repoProp -or $repoProp.Value -isnot [string] -or $repoProp.Value -cnotmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$') {
        Refuse 'builderToken.repository in the config file must be owner/name'
    }
    $tokenRepository = [string]$repoProp.Value
}

# One spelling of a folder: slashes one way, no doubled or trailing slash, no case.
function Get-DirKey([string]$Path) {
    $q = $Path -replace '/', '\'
    $lead = ''
    if ($q.StartsWith('\\')) { $lead = '\\'; $q = $q.Substring(2) }
    return ($lead + ($q -replace '\\+', '\').TrimEnd('\')).ToLowerInvariant()
}

# A. The settings file the session gets must say which GitHub login it acts with.
# A script block, run in this scope with a dot, so that a start that has waited
# in the heavy line judges the file again.
$readSettings = {
try {
    $sessionSettings = Get-Content -LiteralPath $settingsPath -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Refuse "the settings file the session gets is not valid JSON: $settingsPath"
}
$ghDirSet = $false
$ghDir = $null
$envProp = $sessionSettings.PSObject.Properties['env']
if ($envProp -and $envProp.Value -is [pscustomobject]) {
    $ghProp = $envProp.Value.PSObject.Properties['GH_CONFIG_DIR']
    if ($ghProp) { $ghDirSet = $true; $ghDir = $ghProp.Value }
}
if ($hasToken) {
    if (-not $ghDirSet) {
        Refuse "builderToken is set, but $settingsPath has no env.GH_CONFIG_DIR, so a builder started from it would act with the owner's login. The owner adds env.GH_CONFIG_DIR, equal to builderToken.folder, to that file"
    }
    if ($ghDir -isnot [string] -or -not $ghDir.Trim() -or (Get-DirKey $ghDir) -ne (Get-DirKey $tokenFolder)) {
        Refuse "env.GH_CONFIG_DIR in $settingsPath is not the folder builderToken.folder names, so a builder started from it would act with the wrong login. The owner makes the two equal"
    }
    # gh takes GH_TOKEN, then GITHUB_TOKEN, before the hosts file of that folder.
    # One set in the session's settings file, or in the shell that starts the
    # builder (a child takes its parent's environment, and nothing here shows
    # that the start drops it), would have the builder act with that token.
    # Only the name is ever shown.
    foreach ($tokenVar in @('GH_TOKEN', 'GITHUB_TOKEN')) {
        if ($envProp.Value.PSObject.Properties[$tokenVar]) {
            Refuse "builderToken is set, but $settingsPath has env.$tokenVar, which gh takes before the folder builderToken.folder names, so a builder started from it would act with that token. The owner takes env.$tokenVar out of that file"
        }
        $inShell = Get-Item -LiteralPath "Env:$tokenVar" -ErrorAction SilentlyContinue
        if ($inShell -and $inShell.Value) {
            Refuse "builderToken is set, but $tokenVar is set in the shell that starts the builder, and gh takes it before the folder builderToken.folder names, so the builder may act with that token. The owner clears $tokenVar in that shell and runs the dispatch again"
        }
    }
    $extraLines += "token:     a start would get one: -Apply runs app_token.py start $main after the holds and before anything is made; a dry run makes none"
    $extraLines += "env:       env.GH_CONFIG_DIR in $settingsPath matches builderToken.folder; no GH_TOKEN or GITHUB_TOKEN in that file or in this shell"
} elseif ($ghDirSet) {
    Refuse "$settingsPath has env.GH_CONFIG_DIR, but the config file has no builderToken, so the token would not be made for it. The owner adds builderToken to the config file, or takes the env line out"
}
}
. $readSettings

# The Python for app_token.py: py -3, python, then python3, the first that runs
# a one-line version check as 3.8 or later. app_token.py uses the standard
# library alone, so any such interpreter does for every project; no project's
# .venv and no plugin .venv is needed. The Microsoft Store stub does not pass.
function Find-Python {
    $old = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        foreach ($candidate in @(@{ Name = 'py'; Pre = @('-3') }, @{ Name = 'python'; Pre = @() }, @{ Name = 'python3'; Pre = @() })) {
            $found = Get-Command $candidate.Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if (-not $found) { continue }
            try {
                $null = & $found.Source @($candidate.Pre) '-c' 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>&1
            } catch {
                continue
            }
            if ($LASTEXITCODE -eq 0) {
                return [pscustomobject]@{ Command = $found.Source; Pre = @($candidate.Pre); Label = (@($found.Source) + $candidate.Pre) -join ' ' }
            }
        }
    } finally {
        $ErrorActionPreference = $old
    }
    return $null
}

# Anything that looks like a key, a JWT or a token comes out of text taken from
# another program before it is shown.
function Remove-Secrets([string]$Text) {
    foreach ($pattern in @(
            '(?s)-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\z)',
            'eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]*',
            '(?:gh[pousr]_|github_pat_)[A-Za-z0-9_.\-]{8,}',
            '(?=[A-Za-z0-9+/=_-]*[A-Z])(?=[A-Za-z0-9+/=_-]*[a-z])(?=[A-Za-z0-9+/=_-]*[0-9])[A-Za-z0-9+/=_-]{40,}')) {
        $Text = [regex]::Replace($Text, $pattern, '***')
    }
    # the line ends stay, so the caller can still take the last lines
    return ($Text -replace '[\x00-\x09\x0b-\x1f\x7f]+', ' ')
}

$python = $null
if ($hasToken) {
    $python = Find-Python
    if ($python) {
        $extraLines += "python:    $($python.Label) runs app_token.py"
    } else {
        $extraLines += 'python:    no Python 3.8 or later was found as py -3, python or python3 on PATH; an apply run would be refused'
    }
}

# B. The ticket: one GraphQL call for the body, the author and the last editor,
# and for the login gh is signed in as. A script block, run in this scope with a
# dot, so that a start that has waited in the heavy line reads it again.
$readTicket = {
    $ref = "$Ticket".Trim()
    $ticketOwner = $null
    $ticketName = $null
    if ($ref -match '^([1-9][0-9]{0,8})$') {
        $ticketNumber = [int]$Matches[1]
    } elseif ($ref -cmatch '^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/issues/([1-9][0-9]{0,8})$') {
        $ticketOwner = $Matches[1]
        $ticketName = $Matches[2]
        $ticketNumber = [int]$Matches[3]
    } else {
        Refuse "-Ticket must be an issue number or a full issue URL (https://github.com/<owner>/<name>/issues/<number>): $ref"
    }
    if ($hasToken) {
        if ($ticketOwner -and "$ticketOwner/$ticketName" -ine $tokenRepository) {
            Refuse "-Ticket names an issue of another repository than builderToken.repository ($tokenRepository)"
        }
        $ticketOwner, $ticketName = $tokenRepository.Split('/')
    } elseif (-not $ticketOwner) {
        # git prints an error line when there is no origin; with Stop set, Windows
        # PowerShell 5.1 can end the run on that line before the plain refusal below.
        $origin = ''
        $originExit = 1
        $old = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $origin = (& git -C $main remote get-url origin 2>$null)
            $originExit = $LASTEXITCODE
        } catch {
            $originExit = 128
        } finally {
            $ErrorActionPreference = $old
        }
        if ($originExit -ne 0 -or "$origin" -notmatch '^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$') {
            Refuse '-Ticket with a number needs the repository, and the origin of the main checkout is not a github.com address. Pass the full issue URL'
        }
        $ticketOwner = $Matches[1]
        $ticketName = $Matches[2]
    }
    $query = 'query($owner: String!, $name: String!, $number: Int!) { viewer { login } repository(owner: $owner, name: $name) { issue(number: $number) { body author { login __typename } editor { login __typename } lastEditedAt } } }'
    $unreadable = "the ticket #$ticketNumber could not be read, so nothing was started"
    $text = ''
    $ghExit = 1
    $old = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $text = (@(& gh api graphql -f "query=$query" -f "owner=$ticketOwner" -f "name=$ticketName" -F "number=$ticketNumber" 2>$null | ForEach-Object { "$_" }) -join "`n")
        $ghExit = $LASTEXITCODE
    } catch {
        $ghExit = 127
    } finally {
        $ErrorActionPreference = $old
    }
    if ($ghExit -ne 0) { Refuse "$unreadable (gh exited $ghExit)" }
    try {
        $answer = $text | ConvertFrom-Json
    } catch {
        Refuse "$unreadable (gh printed no JSON)"
    }
    $viewer = $null
    $issue = $null
    if ($answer -and $answer.PSObject.Properties['data'] -and $answer.data -and -not $answer.PSObject.Properties['errors']) {
        $viewerProp = $answer.data.PSObject.Properties['viewer']
        if ($viewerProp -and $viewerProp.Value) { $viewer = $viewerProp.Value.login }
        $repoNode = $answer.data.PSObject.Properties['repository']
        if ($repoNode -and $repoNode.Value) { $issue = $repoNode.Value.PSObject.Properties['issue'].Value }
    }
    if ($viewer -isnot [string] -or -not $viewer -or $null -eq $issue -or
        -not $issue.PSObject.Properties['body'] -or $issue.body -isnot [string] -or
        -not $issue.PSObject.Properties['author'] -or -not $issue.PSObject.Properties['editor'] -or
        -not $issue.PSObject.Properties['lastEditedAt'] -or
        ($null -ne $issue.lastEditedAt -and $issue.lastEditedAt -isnot [string] -and $issue.lastEditedAt -isnot [datetime])) {
        Refuse "$unreadable (the answer lacked a part)"
    }
    function Test-Own($Actor) {
        return $null -ne $Actor -and $Actor.login -is [string] -and $Actor.login -ieq $viewer -and $Actor.__typename -ceq 'User'
    }
    if (-not (Test-Own $issue.author)) {
        Refuse "the ticket #$ticketNumber's author is not the login gh is signed in as, or is not a user account (an App's name can begin with the login or equal it), so it is not the owner's text"
    }
    if ($null -ne $issue.editor -and -not (Test-Own $issue.editor)) {
        Refuse "the ticket #$ticketNumber's last editor is not the login gh is signed in as, or is not a user account, so its body may not be the owner's text"
    }
    # No editor and an edit time: GitHub gives a null editor for an account that no
    # longer exists, so a null editor alone does not mean the body was never edited.
    if ($null -eq $issue.editor -and $null -ne $issue.lastEditedAt) {
        Refuse "the ticket #$ticketNumber's body was edited, but its last editor can't be named (an account that no longer exists), so it may not be the owner's text"
    }
    $extraLines += "ticket:    #$ticketNumber, its author and last editor are the login gh is signed in as"
    $tierFound = [regex]::Match($issue.body, '(?im)^Tier:[ \t]*([A-Za-z]+)')
    $profileFound = [regex]::Match($issue.body, '(?im)^Profile:[ \t]*([A-Za-z0-9-]+)')
    $extraLines += if ($tierFound.Success) { "ticket:    Tier: $($tierFound.Groups[1].Value)" } else { 'ticket:    no Tier: line in the body' }
    $extraLines += if ($profileFound.Success) { "ticket:    Profile: $($profileFound.Groups[1].Value)" } else { 'ticket:    no Profile: line in the body' }
    if ($tierFound.Success -and $tierFound.Groups[1].Value -ine $Tier) {
        $extraLines += "ticket:    -Tier $Tier differs from the ticket's Tier: $($tierFound.Groups[1].Value); going on, a stage can set a higher tier"
    }
    $profileNow = if ($Profile) { $Profile } else { 'none' }
    if ($profileFound.Success -and $profileFound.Groups[1].Value -ine $profileNow) {
        $extraLines += "ticket:    -Profile $profileNow differs from the ticket's Profile: $($profileFound.Groups[1].Value); going on"
    }
}
if ($ticketGiven) {
    . $readTicket
} elseif ($noTicketGiven) {
    $extraLines += "no ticket: $("$NoTicket".Trim())"
} elseif ($hasToken) {
    if ($Apply) {
        Refuse '-Apply in a project with builderToken needs -Ticket <number or full issue URL>, or -NoTicket <reason> for a job in no plan'
    }
    $extraLines += "ticket:    none given: an apply run would be refused. Pass -Ticket <number or URL>, or -NoTicket '<reason>' for a job in no plan"
}

$worktree = Join-Path $main ".claude\worktrees\$Name"
$branch = "worktree-$Name"
$hasWorktree = Test-Path -LiteralPath $worktree -PathType Container

# The base is read and used by its full ref name: a short name would find a
# local branch or tag called origin/<x> before the remote-tracking ref.
$baseRef = "refs/remotes/$Base"
$baseCommit = (& git -C $main rev-parse --verify --quiet "${baseRef}^{commit}" 2>$null)
if ($LASTEXITCODE -ne 0) { $baseCommit = '' }
$fetch = @('git', '-C', $main, 'fetch', '--quiet', 'origin')
# The one worktree command: the dry run prints this array and -Apply runs it.
$addWorktree = @('git', '-C', $main, 'worktree', 'add', ".claude/worktrees/$Name", '-b', $branch, '--no-track', $baseRef)
$start = @(
    $claude, '--bg', '-w', $Name, '--name', $Name,
    '--model', $chosen.model, '--effort', $chosen.effort,
    '--permission-mode', $mode, '--settings', $settingsPath,
    '--plugin-dir', (Split-Path -Parent $PSScriptRoot),
    '--agent', $agent, $prompt
)
if ($profileAllow.Count) { $start += @('--allowedTools') + $profileAllow }
$start += @('--disallowedTools') + $deny + $profileDeny
$check = @($claude, 'agents', '--json')
$waitSeconds = 30
$lookSeconds = 2
$stopWaitSeconds = 10

Write-Output "name:      $Name"
Write-Output "tier:      $Tier ($($chosen.model), effort $($chosen.effort), turn cap $($chosen.turnCap))"
Write-Output "main:      $main"
Write-Output "worktree:  $worktree$(if ($hasWorktree) { ' (already there)' })"
if ($hasWorktree) {
    Write-Output "base:      $Base (the worktree is already there; it is left as it is)"
} elseif ($baseCommit) {
    Write-Output "base:      $Base at $baseCommit (as of the last fetch; -Apply fetches first)"
} else {
    Write-Output "base:      $Base (not found yet; -Apply fetches first and refuses if it is still not there)"
}
if ($sharedSettingsPath) {
    Write-Output "settings:  $settingsPath (the profile's base file, in place of $sharedSettingsPath; it holds all $($deny.Count) shared deny rules)"
} else {
    Write-Output "settings:  $settingsPath ($($deny.Count) deny rules)"
}
if ($Profile) {
    Write-Output "profile:   $Profile ($($profileAllow.Count) allow, $($profileDeny.Count) deny; the shared deny rules still apply)"
    foreach ($rule in $profileAllow) { Write-Output "  allow:   $rule" }
    foreach ($rule in $profileDeny) { Write-Output "  deny:    $rule" }
} else {
    Write-Output 'profile:   none'
}
Write-Output "mode:      $mode"
if ($NoSetup) {
    Write-Output 'setup:     none (-NoSetup)'
} else {
    $setupBy = if ($FullSetup) { ', by -FullSetup' } else { '' }
    $setupLines = if ($setup.Count -eq 1) { '1 line' } else { "$($setup.Count) lines" }
    Write-Output "setup:     $setupName ($setupLines$setupBy)"
}
foreach ($line in $extraLines) { Write-Output $line }

# The owner's list of main checkouts where -Apply may act. The profile
# folder comes from the system, not from an environment variable a
# session could set.
$listPath = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.claude\dispatch-projects.json'
# The heavy line's folder, beside the list. Only a run with -Heavy reads it.
$lineDir = Join-Path (Split-Path -Parent $listPath) 'heavy-line'
# A script block, run in this scope with a dot, so that a start that waits in
# the heavy line reads the list again at each look.
$readList = {
$listed = @()
$heavyPlaces = 1
if (Test-Path -LiteralPath $listPath -PathType Leaf) {
    $listFile = $null
    try {
        $listFile = Get-Content -LiteralPath $listPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $listed = @($listFile.projects)
    } catch {
        Refuse "the owner's list of projects is not valid JSON: $listPath"
    }
    # heavyPlaces: how many heavy builders may be at work at once. Optional;
    # without the key it is 1. Only a JSON whole number from 1 to 3 is read.
    if ($listFile -and $listFile.PSObject.Properties['heavyPlaces']) {
        $value = $listFile.heavyPlaces
        if (($value -is [int] -or $value -is [long]) -and $value -ge 1 -and $value -le 3) {
            $heavyPlaces = [int]$value
        } else {
            $shown = if ($null -eq $value) { 'null' } else { ConvertTo-Json -InputObject $value -Compress -Depth 2 }
            Refuse "heavyPlaces in the owner's list of projects must be a whole number from 1 to 3, and it is ${shown}: $listPath"
        }
    }
}
$isListed = @($listed | Where-Object { $_ -and ("$_" -replace '/', '\').TrimEnd('\') -ieq $main }).Count -gt 0
}
. $readList
Write-Output "apply:     $(if ($isListed) { 'this project is on the list' } else { 'would be refused, this project is not on the list' }) ($listPath)"

if ($Apply -and -not $isListed) {
    Refuse "this project is not on the owner's list. The owner adds $main to $listPath"
}

function ConvertTo-RowResult([string]$Text) {
    if (-not $Text.Trim()) {
        return [pscustomobject]@{ Ok = $false; Why = 'claude agents --json printed nothing'; Rows = @(); All = @() }
    }
    $parsed = $Text | ConvertFrom-Json
    $parsed = @($parsed | ForEach-Object { $_ })
    $rows = @($parsed | Where-Object { $_.name -eq $Name })
    return [pscustomobject]@{ Ok = $true; Why = ''; Rows = $rows; All = $parsed }
}
function Get-Rows {
    $listArgs = $check[1..($check.Count - 1)]
    try {
        $text = (& $claude @listArgs) -join "`n"
        if ($LASTEXITCODE -ne 0) {
            return [pscustomobject]@{ Ok = $false; Why = "claude agents --json exited $LASTEXITCODE"; Rows = @(); All = @() }
        }
        return ConvertTo-RowResult $text
    } catch {
        return [pscustomobject]@{ Ok = $false; Why = "claude agents --json could not be read: $($_.Exception.Message)"; Rows = @(); All = @() }
    }
}
# The first read of the rows, from the reader beside this script (no
# parameter, key or variable names another). It is given the config's claude
# command only for a project on the owner's list: a dry run in any other
# folder runs nothing from that folder's config.
function Get-FirstRows([string]$Command) {
    try {
        $text = (& (Join-Path $PSScriptRoot 'read-rows.ps1') -Claude $Command) -join "`n"
        return ConvertTo-RowResult $text
    } catch {
        return [pscustomobject]@{ Ok = $false; Why = "claude agents --json could not be read: $($_.Exception.Message)"; Rows = @(); All = @() }
    }
}
function Get-ShortId($row) {
    if ($row.id) { return [string]$row.id }
    if ($row.sessionId -and ([string]$row.sessionId).Length -ge 8) { return ([string]$row.sessionId).Substring(0, 8) }
    return ''
}
function Get-Folder([string]$Path) {
    ($Path -replace '/', '\').TrimEnd('\')
}
function Test-Home($row) {
    $row -and $row.pid -and $null -ne $row.status -and $row.state -ne 'stopped' -and
        (Get-Folder ([string]$row.cwd)) -ieq (Get-Folder $worktree)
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

# The mark: a file of four lines in the admin folder, written by this script for
# every -Apply dispatch (heavy=yes|no, name, the script's process id and start
# time). A worktree counts as live when a session row is in it, or when the
# process that wrote its mark still runs: that covers the setup list, before
# the session has a row. A dead writer with no row is not live, so a stale
# mark holds nothing.
$markFile = 'dispatch-mark'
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
        $proc = Get-Process -Id ([int]$fields['pid']) -ErrorAction SilentlyContinue
        if ($proc) {
            try { $inFlight = ($proc.StartTime.ToFileTimeUtc().ToString() -eq $fields['started']) } catch { $inFlight = $false }
        }
    }
    return [pscustomobject]@{ Heavy = ($fields['heavy'] -eq 'yes'); InFlight = $inFlight; Name = "$($fields['name'])" }
}

# The heavy line. A place's file is named for the name and the main checkout, so
# one project and name has one place.
function Get-PlaceFile {
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $hash = $sha.ComputeHash([Text.Encoding]::UTF8.GetBytes((Get-DirKey $main)))
    } finally {
        $sha.Dispose()
    }
    return "$Name--" + [BitConverter]::ToString($hash).Replace('-', '').ToLowerInvariant().Substring(0, 12) + '.place'
}

function ConvertFrom-Utc([string]$Text) {
    $styles = [Globalization.DateTimeStyles]::AssumeUniversal -bor [Globalization.DateTimeStyles]::AdjustToUniversal
    $moment = [datetime]::MinValue
    if ([DateTime]::TryParseExact($Text, $utcForm, [Globalization.CultureInfo]::InvariantCulture, $styles, [ref]$moment)) {
        return $moment
    }
    return $null
}

# One place, or $null when there is no file. A file that can't be read, or lacks
# a field, is Broken: it holds nobody. A place is Live while its process runs
# (id and start time both match).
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
    $procId = [long]$f['pid']
    $live = $false
    if ($procId -gt 0 -and $procId -le [int]::MaxValue) {
        $proc = Get-Process -Id ([int]$procId) -ErrorAction SilentlyContinue
        if ($proc) {
            try { $live = ($proc.StartTime.ToFileTimeUtc().ToString() -eq $f['started']) } catch { $live = $false }
        }
    }
    return [pscustomobject]@{
        File = $Path; Broken = $false; Live = $live; Project = $f['project']; Name = $f['name']
        Asked = $asked; Look = $look; Pid = $procId
    }
}

# Every place in the folder. With -Apply a dead place whose last look is older
# than the time a turn is kept is removed (read twice, so a place just taken
# again is left).
function Read-Line([bool]$Prune) {
    $places = @()
    if (-not [IO.Directory]::Exists($lineDir)) { return $places }
    foreach ($file in @([IO.Directory]::GetFiles($lineDir, '*.place') | Where-Object { $_.EndsWith('.place') })) {
        $place = Read-Place $file
        if ($null -eq $place) { continue }
        if ($Prune -and -not $place.Broken -and -not $place.Live -and
            ([DateTime]::UtcNow - $place.Look).TotalSeconds -gt $lineKeepSeconds) {
            $again = Read-Place $file
            if ($again -and -not $again.Broken -and -not $again.Live -and
                ([DateTime]::UtcNow - $again.Look).TotalSeconds -gt $lineKeepSeconds) {
                try { [IO.File]::Delete($file) } catch { }
                continue
            }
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

function Format-Span([int]$Seconds) {
    if ($Seconds -ge 3600 -and $Seconds % 3600 -eq 0) { return "$($Seconds / 3600) hours" }
    return "$Seconds seconds"
}

# The machine's memory, from the reader beside this script. No parameter,
# config key or environment variable points it elsewhere.
function Read-Memory {
    try {
        $text = (& (Join-Path $PSScriptRoot 'read-memory.ps1')) -join "`n"
        $figure = $text | ConvertFrom-Json
        $available = $figure.availableMB
        if ($null -eq $available -or $available -isnot [ValueType] -or $available -is [bool]) {
            return [pscustomobject]@{ Ok = $false; Why = 'the memory reader gave no figure for available memory'; Available = $null; Pages = $figure.pagesInPerSec; Commit = $figure.commitPercent }
        }
        return [pscustomobject]@{ Ok = $true; Why = ''; Available = [double]$available; Pages = $figure.pagesInPerSec; Commit = $figure.commitPercent }
    } catch {
        return [pscustomobject]@{ Ok = $false; Why = "the memory could not be read: $($_.Exception.Message)"; Available = $null; Pages = $null; Commit = $null }
    }
}

# The floor for the next builder, by the count of this project's live
# builders: the list's value at that count; past its end, each further
# builder adds the list's last step.
function Get-Floor([int]$Count) {
    $n = $floors.Count
    if ($Count -lt $n) { return $floors[$Count] }
    $step = if ($n -ge 2) { $floors[$n - 1] - $floors[$n - 2] } else { 0 }
    return $floors[$n - 1] + ($Count - $n + 1) * $step
}

function Format-Builders([int]$Count) {
    "$Count live builder$(if ($Count -ne 1) { 's' })"
}

# The first read of the rows, then everything the holds judge, in both modes. A
# script block, run in this scope with a dot, so that a start that waits in the
# heavy line judges all of it again at each look.
$brokenSaid = @{}
$judge = {
# Read in the order a start hands over (tools #550, M1): its place in the line,
# then its mark, then its row. A start that moves on between two reads is then
# seen in one of them; one seen twice costs one more look. Left open: the instant
# in which Close-Mark rewrites a mark, read as empty, so not heavy (N3).
$lineLive = @()
$lineAhead = @()
if ($Heavy) {
    $allPlaces = @(Read-Line ([bool]$Apply))
    foreach ($bad in @($allPlaces | Where-Object { $_.Broken })) {
        if (-not $brokenSaid.ContainsKey($bad.File)) {
            $brokenSaid[$bad.File] = $true
            Write-Output "line:      a place could not be read and holds nobody: $($bad.File)"
        }
    }
    $lineLive = @(Sort-Line @($allPlaces | Where-Object { -not $_.Broken -and $_.Live }))
    $mineNow = $null
    if ($script:ownPlace) { $mineNow = $lineLive | Where-Object { $_.File -ieq $script:ownPlace } | Select-Object -First 1 }
    if ($mineNow) {
        $lineAhead = @($lineLive | Where-Object { $_.File -ine $script:ownPlace -and (Compare-Place $_ $mineNow) -lt 0 })
    } else {
        $lineAhead = @($lineLive)
    }
}

# Every worktree of every project read, and its mark, before the rows.
$roots = @(@($listed | Where-Object { $_ } | ForEach-Object { Get-Folder "$_" }) + $main | Select-Object -Unique)
$tops = @{}
foreach ($root in $roots) {
    $dir = (Get-Folder $root) + '\.claude\worktrees'
    if (Test-Path -LiteralPath $dir -PathType Container) {
        foreach ($d in @(Get-ChildItem -LiteralPath $dir -Directory -ErrorAction SilentlyContinue)) {
            $tops[$d.FullName.ToLowerInvariant()] = [pscustomobject]@{ Top = $d.FullName; Root = $root; Rows = @() }
        }
    }
}
$marksRead = @{}
foreach ($key in @($tops.Keys)) {
    $admin = Get-AdminDir $tops[$key].Top
    $marksRead[$key] = [pscustomobject]@{ Admin = $admin; Mark = $(if ($admin) { Read-Mark $admin } else { $null }) }
}

$first = Get-FirstRows $(if ($isListed) { $claude } else { '' })
$memory = Read-Memory
$liveRows = @($first.All | Where-Object { $_.state -ne 'stopped' -and $_.cwd })
$mine = @($liveRows | Where-Object { Get-WorktreeTop ([string]$_.cwd) $main })

# Worktrees with a live row, and those a dispatch is still setting up (a mark
# whose writer runs).
foreach ($row in $liveRows) {
    foreach ($root in $roots) {
        $top = Get-WorktreeTop ([string]$row.cwd) $root
        if (-not $top) { continue }
        $key = $top.ToLowerInvariant()
        if (-not $tops.ContainsKey($key)) { $tops[$key] = [pscustomobject]@{ Top = $top; Root = $root; Rows = @() } }
        $tops[$key].Rows += $row
        break
    }
}
$heavyLive = @()
$heavyIdle = @()
$markUnread = 0
$starting = 0
foreach ($entry in $tops.Values) {
    $known = $marksRead[$entry.Top.ToLowerInvariant()]
    if ($known) {
        $admin = $known.Admin
        $mark = $known.Mark
    } else {
        $admin = Get-AdminDir $entry.Top
        $mark = if ($admin) { Read-Mark $admin } else { $null }
    }
    if ($entry.Rows.Count -gt 0 -and -not $admin) { $markUnread++ }
    $running = $mark -and $mark.InFlight
    if ($running -and $entry.Rows.Count -eq 0 -and (Get-Folder $entry.Root) -ieq $main) { $starting++ }
    if ($mark -and $mark.Heavy -and ($entry.Rows.Count -gt 0 -or $running)) {
        $who = if ($entry.Rows.Count -gt 0) { [string]$entry.Rows[0].name } else { $mark.Name }
        # A builder holds the slot only while it is at work: a worktree whose
        # rows are all idle does not, whatever their state says. A row with no
        # status or an unknown one, and a dispatch still in its setup, hold.
        $atWork = $running -or @($entry.Rows | Where-Object { "$($_.status)" -ine 'idle' }).Count -gt 0
        if ($atWork) {
            $heavyLive += [pscustomobject]@{ Name = $who; Top = $entry.Top }
        } else {
            $heavyIdle += [pscustomobject]@{ Name = $who; Top = $entry.Top }
        }
    }
}
$heavyLive = @($heavyLive | Sort-Object Name)
$liveCount = $mine.Count + $starting
$worktreeAdmin = if ($hasWorktree) { Get-AdminDir $worktree } else { $null }

$holds = @()
$floor = $null
$figureText = if ($memory.Ok) { "available $([int][math]::Round($memory.Available)) MB" } else { "available memory not read ($($memory.Why))" }
if ($first.Ok) {
    $floor = [int][math]::Round((Get-Floor $liveCount))
    if (-not $memory.Ok) {
        $holds += "memory hold: $($memory.Why), so the floor of $floor MB for a project with $(Format-Builders $liveCount) could not be checked"
    } elseif ($memory.Available -lt $floor) {
        $holds += "memory hold: available memory is $([int][math]::Round($memory.Available)) MB, below the floor of $floor MB for a project with $(Format-Builders $liveCount)"
    }
    if ($Heavy -and $heavyLive.Count -ge $heavyPlaces) {
        $heavyNames = @($heavyLive | ForEach-Object { "$($_.Name) ($($_.Top))" }) -join ', '
        if ($heavyLive.Count -eq 1) {
            $holds += "heavy hold: the builder $heavyNames is live and marked heavy"
        } else {
            $holds += "heavy hold: the builders $heavyNames are live and marked heavy; $($heavyLive.Count) of $heavyPlaces heavy places are taken"
        }
    }
    # The line hold: somebody waits before this start, and as many as places
    # are free (none, when all are full), so it is not its turn (M5).
    $free = [math]::Max(0, $heavyPlaces - $heavyLive.Count)
    if ($Heavy -and $lineAhead.Count -gt 0 -and $lineAhead.Count -ge $free) {
        $up = $lineAhead[0]
        $verb = if ($lineAhead.Count -eq 1) { 'waits' } else { 'wait' }
        $hint = if ($Wait) { '' } else { '; -Wait takes a place in the line, and the start goes when its turn comes' }
        $holds += "line hold: $($lineAhead.Count) $verb for a heavy place before this start, $free free; first $($up.Name) of $($up.Project) since $(Format-Utc $up.Asked)$hint"
    }
}
}

# The go lock (tools #550, N1). A heavy -Apply whose look finds no hold opens it
# and judges once more under it; it holds it until its mark is written. Heavy
# starts so go one at a time from their last look to their mark: one that has
# an old turn back can't pass beside one let through that has no mark yet. A
# start that finds it taken meets the go hold.
$tryGo = {
    $gotGo = $false
    try {
        [void][IO.Directory]::CreateDirectory($lineDir)
        $script:goLock = New-Object -TypeName IO.FileStream -ArgumentList (Join-Path $lineDir 'go.lock'), ([IO.FileMode]::OpenOrCreate),
            ([IO.FileAccess]::ReadWrite), ([IO.FileShare]::None), 4096, ([IO.FileOptions]::DeleteOnClose)
        $gotGo = $true
    } catch {
        $script:goLock = $null
    }
    if ($gotGo) {
        . $judge
        if (-not ($first.Ok -and $holds.Count -eq 0)) { Close-Go }
        # Rows not read under the lock judge nothing: that is a hold too, so a
        # start with -Wait takes a place and waits, and one without is refused (N4).
        if (-not $first.Ok) { $holds += "rows hold: the session rows could not be read under the go lock ($($first.Why))" }
    } else {
        $goHint = if ($Wait) { '' } else { '; -Wait takes a place in the line, and the start goes when its turn comes' }
        $holds += "go hold: another heavy start is between its last look and its mark, or the folder of the line can't be written ($lineDir)$goHint"
    }
}
# One look of a start that waits: the judge, then the go lock when no hold stands.
$look = {
    . $judge
    if ($first.Ok -and $holds.Count -eq 0) { . $tryGo }
}
. $judge
$pagesText = if ($null -ne $memory.Pages -and $memory.Pages -is [ValueType]) { "pages read in $($memory.Pages) /s" } else { 'pages read in not read' }
$commitText = if ($null -ne $memory.Commit -and $memory.Commit -is [ValueType]) { "commit in use $($memory.Commit) %" } else { 'commit in use not read' }
$floorText = if ($first.Ok) { "floor $floor MB (this project has $(Format-Builders $liveCount))" } else { 'floor not known (the session rows were not read)' }
Write-Output "memory:    $figureText, $floorText, $pagesText, $commitText"
if ($Heavy) {
    if (-not $first.Ok) {
        Write-Output "heavy:     this dispatch is heavy (-Heavy); who is at work is not known"
    } elseif ($heavyLive.Count -ge $heavyPlaces) {
        $heldBy = @($heavyLive | ForEach-Object { "$($_.Name) in $($_.Top)" }) -join ', '
        Write-Output "heavy:     this dispatch is heavy (-Heavy); held by $heldBy"
    } elseif ($heavyLive.Count -gt 0) {
        $atWorkNow = @($heavyLive | ForEach-Object { "$($_.Name) in $($_.Top)" }) -join ', '
        Write-Output "heavy:     this dispatch is heavy (-Heavy); a heavy place is free; at work: $atWorkNow"
    } elseif ($heavyIdle.Count -gt 0) {
        Write-Output "heavy:     this dispatch is heavy (-Heavy); no heavy builder of the $($roots.Count) project(s) read is at work"
    } else {
        Write-Output "heavy:     this dispatch is heavy (-Heavy); no live builder of the $($roots.Count) project(s) read is marked heavy"
    }
} else {
    Write-Output 'heavy:     this dispatch is not heavy; only the floor can hold it'
}
if ($Heavy) {
    $takenText = if ($first.Ok) { "$($heavyLive.Count)" } else { 'not known (the session rows were not read)' }
    Write-Output "heavy:     places: $heavyPlaces, taken: $takenText"
    foreach ($passed in $heavyIdle) {
        Write-Output "heavy:     passed over: the builder $($passed.Name) ($($passed.Top)) is marked heavy and idle, so it holds no slot"
    }
}
if ($markUnread -gt 0) {
    Write-Output "heavy:     $markUnread live builder(s) in a listed project had no readable .git file and count as not heavy"
}
if (-not $Apply) {
    if ($Heavy) {
        if ($lineLive.Count -eq 0) {
            Write-Output 'line:      nobody waits for a heavy place'
        } else {
            $waiting = @($lineLive | ForEach-Object { "$($_.Name) ($($_.Project)) since $(Format-Utc $_.Asked)" }) -join '; '
            Write-Output "line:      $($lineLive.Count) wait for a heavy place, in order: $waiting"
        }
    }
    $verdict = if (-not $first.Ok) { "not known: the session rows could not be read ($($first.Why)), so an apply run would refuse" }
        elseif ($holds.Count -eq 0) { 'an apply run would pass the memory and heavy holds' }
        elseif ($overridden) { "an apply run would HOLD ($($holds -join '; ')) and the override would let it pass" }
        else { "an apply run would HOLD: $($holds -join '; ')" }
    Write-Output "hold:      $verdict"
    if ($overridden) { Write-Output "override:  $OverrideReason" }
}

if (-not $Apply) {
    Write-Output ''
    Write-Output 'DRY RUN. Nothing was changed. These would run, in this order:'
    Write-Output "  [first; if it cannot be read, nothing is started. Rows already named $Name are set aside] $(Show $check)"
    if (-not $hasWorktree) {
        Write-Output "  [then, in this order; if either fails, nothing is started] $(Show $fetch)"
        Write-Output "  $(Show $addWorktree)"
    }
    if ($NoSetup) {
        Write-Output '  (no setup: -NoSetup)'
    } else {
        foreach ($command in $setup) { Write-Output "  [in the worktree] $command" }
    }
    Write-Output "  [in $main] $(Show $start)"
    Write-Output "  [every $lookSeconds s, up to $waitSeconds s, until a new row named $Name has a pid, a status and the worktree as cwd] $(Show $check)"
    Write-Output "  [if none does, for each new row] $(Show @($claude, 'stop', '<short-id>'))"
    Write-Output "  [then every $lookSeconds s, up to $stopWaitSeconds s, until the row is gone] $(Show $check)"
    Write-Output ''
    Write-Output 'Pass -Apply to act.'
    exit 0
}

if ($Heavy -and $hasWorktree -and -not $worktreeAdmin) {
    # The mark can only be kept in the worktree's admin folder, and the one
    # already there names none: nothing is made on a guess.
    Refuse "-Heavy was passed, but the worktree $worktree names no admin folder in its .git file, so the heavy mark cannot be kept. Nothing was made"
}

if (-not $first.Ok) { Refuse "nothing was started: $($first.Why)" }

# The heavy line. One project and name has one place: a second run of it is
# refused while one waits.
if ($Heavy) {
    $placePath = Join-Path $lineDir (Get-PlaceFile)
    $twin = @($lineLive | Where-Object { $_.File -ieq $placePath -and $_.Pid -ne $PID })
    if ($twin.Count) {
        Refuse "a run for $Name of this project already waits in the heavy line (process $($twin[0].Pid)). Nothing was made"
    }
}

# -Wait: a start that meets a hold takes a place in the line and looks again,
# until no hold stands. The memory hold keeps the place too. With an override
# nothing waits.
# The place is covered from here to the mark by one finally: a stop (Ctrl-C)
# anywhere in between leaves a dead place, as a killed run does, never a live one.
try {
if ($Heavy -and -not $overridden -and $holds.Count -eq 0) { . $tryGo }
if ($Wait -and $holds.Count -gt 0 -and -not $overridden) {
    try {
        [void][IO.Directory]::CreateDirectory($lineDir)
        # Held open while the run waits; the system lets it go when the process ends.
        $script:placeLock = New-Object -TypeName IO.FileStream -ArgumentList "$placePath.lock", ([IO.FileMode]::OpenOrCreate),
            ([IO.FileAccess]::ReadWrite), ([IO.FileShare]::None), 4096, ([IO.FileOptions]::DeleteOnClose)
    } catch {
        Refuse "a run for $Name of this project already waits in the heavy line, or its folder can't be written ($lineDir). Nothing was made"
    }
    $script:placeStarted = (Get-Process -Id $PID).StartTime.ToFileTimeUtc()
    $script:placeAsked = [DateTime]::UtcNow
    $back = ''
    $old = Read-Place $placePath
    if ($old -and -not $old.Broken -and -not $old.Live -and ([DateTime]::UtcNow - $old.Look).TotalSeconds -le $lineKeepSeconds) {
        $script:placeAsked = $old.Asked
        $back = '; its old turn back'
    }
    if (-not (Write-Place $placePath $script:placeAsked)) {
        Refuse "the place in the heavy line could not be written in $lineDir. Nothing was made"
    }
    $script:ownPlace = $placePath
    $waitFrom = [DateTime]::UtcNow
    . $look
    $number = $lineAhead.Count + 1
    Write-Output "line:      waits for a heavy place: number $number of $($lineLive.Count) in the line, since $(Format-Utc $script:placeAsked)$back"
    # A look whose rows can't be read counts as a look that found a hold: the
    # place is kept, and the longest wait still bounds it (M6).
    $unreadSaid = $false
    while ($true) {
        if ($first.Ok -and $holds.Count -eq 0) { break }
        if (-not $first.Ok -and -not $unreadSaid) {
            $unreadSaid = $true
            Write-Output "line:      the session rows could not be read at a look ($($first.Why)); the place is kept and the next look reads them again"
        }
        if ($first.Ok) { $unreadSaid = $false }
        if ($lineAhead.Count + 1 -ne $number) {
            $number = $lineAhead.Count + 1
            Write-Output "line:      number $number of $($lineLive.Count) in the line now"
        }
        if (([DateTime]::UtcNow - $waitFrom).TotalSeconds -ge $lineLongestSeconds) {
            $stillHeld = if ($first.Ok) { $holds -join '; ' } else { "the session rows could not be read: $($first.Why)" }
            Refuse "this start waited $(Format-Span $lineLongestSeconds), the longest wait, for a heavy place, and its turn did not come ($stillHeld). Nothing was made"
        }
        Start-Sleep -Seconds $lineLookSeconds
        [void](Write-Place $placePath $script:placeAsked)
        . $readList
        if (-not $isListed) { Refuse "this project is not on the owner's list any more ($listPath). Nothing was made" }
        . $look
    }

    # Its turn: what was judged before the wait is judged afresh before anything
    # is made. The rows, the memory and the list were read at the last look.
    $extraLines = @()
    . $readSettings
    if ($ticketGiven) { . $readTicket }
    $hasWorktree = Test-Path -LiteralPath $worktree -PathType Container
    $worktreeAdmin = if ($hasWorktree) { Get-AdminDir $worktree } else { $null }
    if ($hasWorktree -and -not $worktreeAdmin) {
        Refuse "-Heavy was passed, but the worktree $worktree names no admin folder in its .git file, so the heavy mark cannot be kept. Nothing was made"
    }
    # A builder of this name started in the worktree during the wait (a row in
    # it, or a dispatch of it still running) is not joined by a second one.
    if ($hasWorktree) {
        $rowsHere = @($first.All | Where-Object {
            $_.state -ne 'stopped' -and $_.cwd -and (Get-WorktreeTop ([string]$_.cwd) $main) -ieq (Get-Folder $worktree)
        })
        $markHere = if ($worktreeAdmin) { Read-Mark $worktreeAdmin } else { $null }
        if ($rowsHere.Count -gt 0 -or ($markHere -and $markHere.InFlight)) {
            Refuse "a builder named $Name runs in $worktree now, so a second one is not started. Nothing was made"
        }
    }
    Write-Output "line:      its turn has come after $([math]::Round(([DateTime]::UtcNow - $waitFrom).TotalMinutes, 1)) min; going on"
}

# One gate before anything is made, whatever the path and the override (N4):
# rows that were not read at the last judge judged nothing.
if (-not $first.Ok) { Refuse "the session rows could not be read at the last look ($($first.Why)). Nothing was made" }

# The memory hold, the heavy hold and the line hold. The verdict was computed
# above, from the first read of the rows (or the last look of a start that
# waited) and before anything is fetched or made. An override with a reason
# lets them pass; every other refusal stands.
if ($holds.Count -gt 0) {
    if ($overridden) {
        Write-Output "override:  $OverrideReason"
        Write-Output "override:  the hold did not refuse: $($holds -join '; ')"
    } else {
        Refuse "$($holds -join '; '). Nothing was made"
    }
} elseif ($overridden) {
    Write-Output "override:  $OverrideReason"
    Write-Output 'override:  no hold stood, so nothing was overridden'
}

# The builder's token, after the holds and before anything is made. What
# app_token.py prints is never passed on as it is: on a failure its last lines
# are shown with every key, JWT and token taken out, and on success none.
if ($hasToken) {
    $tokenScript = Join-Path $PSScriptRoot 'app_token.py'
    if (-not $python) {
        Refuse 'no Python 3.8 or later was found as py -3, python or python3 on PATH, so the builder token cannot be started. Nothing was made'
    }
    if (-not (Test-Path -LiteralPath $tokenScript -PathType Leaf)) {
        Refuse "app_token.py is not beside this script ($tokenScript), so the builder token cannot be started. Nothing was made"
    }
    $tokenArgs = @($python.Pre) + @($tokenScript, 'start', $main)
    $tokenOut = @()
    $tokenExit = 1
    $old = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $tokenOut = @(& $python.Command @tokenArgs 2>&1 | ForEach-Object { "$_" })
        $tokenExit = $LASTEXITCODE
    } catch {
        $tokenOut = @('the script could not be run')
        $tokenExit = 127
    } finally {
        $ErrorActionPreference = $old
    }
    if ($tokenExit -ne 0) {
        # the whole text goes through at once: a key of several lines matches no pattern line by line
        $clean = Remove-Secrets ($tokenOut -join "`n")
        $shown = @($clean -split "`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ } | Select-Object -Last 3) -join ' / '
        if ($shown.Length -gt 400) { $shown = $shown.Substring(0, 400) }
        Refuse "the builder's token was not made (app_token.py start, exit $tokenExit): $shown. Nothing was made"
    }
    Write-Output 'token:     started (app_token.py start, exit 0); its output is not shown'
}
$before = @($first.Rows | ForEach-Object { Get-ShortId $_ })

# 5. The base, fetched now, then the worktree at it. A base that cannot be
# fetched or found stops the run before anything is made.
# A worktree already there does not use the base, so it is not fetched for.
if (-not $hasWorktree) {
    $fetchArgs = $fetch[1..($fetch.Count - 1)]
    & git @fetchArgs
    if ($LASTEXITCODE -ne 0) { Refuse "git fetch origin failed in $main (exit $LASTEXITCODE); nothing was started" }
    $baseCommit = (& git -C $main rev-parse --verify --quiet "${baseRef}^{commit}" 2>$null)
    if ($LASTEXITCODE -ne 0 -or -not $baseCommit) { Refuse "the base $Base does not exist after the fetch; nothing was started" }
    Write-Output "base:      $Base at $baseCommit (fetched)"
    $addArgs = $addWorktree[1..($addWorktree.Count - 1)]
    & git @addArgs
    if ($LASTEXITCODE -ne 0) { Refuse "git could not make the worktree $worktree" }
}

# 5a. The mark: a file in the worktree's own admin folder, written only here,
# never under .claude, and removed by git with the worktree. It is written
# before the setup list runs, and it names this process, so a second dispatch
# sees this one while it sets up. A live heavy mark is never taken down: a
# dispatch without -Heavy into a worktree where a heavy builder runs, or is
# being set up, leaves the mark as it is.
$admin = Get-AdminDir $worktree
if ($Heavy -and -not $admin) {
    Refuse "the worktree $worktree names no admin folder in its .git file, so the heavy mark cannot be kept; the session was not started"
}
if ($admin) {
    $existing = Read-Mark $admin
    $liveHere = @($first.All | Where-Object {
        $_.state -ne 'stopped' -and $_.cwd -and (Get-WorktreeTop ([string]$_.cwd) $main) -ieq (Get-Folder $worktree)
    }).Count -gt 0
    if (-not $Heavy -and $existing -and $existing.Heavy -and ($liveHere -or $existing.InFlight)) {
        Write-Output 'heavy:     the heavy mark of this worktree is live and is left as it is'
    } else {
        $started = (Get-Process -Id $PID).StartTime.ToFileTimeUtc()
        $markLines = @("heavy=$(if ($Heavy) { 'yes' } else { 'no' })", "name=$Name", "pid=$PID", "started=$started")
        Set-Content -LiteralPath (Join-Path $admin $markFile) -Value $markLines -Encoding ascii
        $script:ownMark = Join-Path $admin $markFile
        Write-Output "mark:      $(if ($Heavy) { 'heavy' } else { 'not heavy' }), written in $admin"
    }
} else {
    Write-Output 'mark:      the worktree names no admin folder in its .git file, so this dispatch is not recorded'
}
# The mark holds the heavy place now, so this run's place in the line goes, and
# so does a dead place of this name that a start without a hold never took over
# (M4): its old turn is used up.
Close-Place
if ($Heavy) {
    $left = Read-Place $placePath
    if ($left -and -not $left.Live) { Remove-PlaceFile $placePath }
}
} catch {
    # An error removes the place; only a stop leaves it dead (M3).
    Close-Place
    throw
} finally {
    # Only a stop reaches here with a place still open: it is left dead. The go
    # lock goes whatever the place, also for a direct start that has none (N5).
    if ($script:ownPlace) { Close-Place -Keep }
    Close-Go
}

# 6. Setup.
if (-not $NoSetup) {
    Push-Location -LiteralPath $worktree
    try {
        foreach ($command in $setup) {
            Write-Output "setup: $command"
            & powershell.exe -NoProfile -NonInteractive -Command $command
            if ($LASTEXITCODE -ne 0) { Refuse "a setup command failed (exit $LASTEXITCODE): $command" }
        }
    } finally {
        Pop-Location
    }
}

# 7. Start, from the main checkout.
Push-Location -LiteralPath $main
try {
    $rest = $start[1..($start.Count - 1)]
    & $claude @rest
    if ($LASTEXITCODE -ne 0) { Refuse "the session did not start (exit $LASTEXITCODE)" }
} finally {
    Pop-Location
}

# 8. Check the pid and the folder, on rows that were not there before the start.
$fresh = @()
$unread = ''
$session = $null
$deadline = (Get-Date).AddSeconds($waitSeconds)
while ($true) {
    $now = Get-Rows
    if ($now.Ok) {
        $unread = ''
        $fresh = @($now.Rows | Where-Object { $before -notcontains (Get-ShortId $_) })
        $session = $fresh | Where-Object { Test-Home $_ } | Select-Object -First 1
    } else {
        $unread = $now.Why
    }
    if ($session -or (Get-Date) -ge $deadline) { break }
    Start-Sleep -Seconds $lookSeconds
}

if (-not $session) {
    $lastLook = if ($unread) { " The last look failed: $unread." } else { '' }
    if ($fresh.Count -eq 0) {
        Refuse "no new session row named $Name after $waitSeconds seconds.$lastLook The start succeeded, so a session may be running and nothing was stopped. Read claude agents --json --all and stop it by its short id (the start printed it above) with claude stop <id>"
    }
    $seen = ($fresh | ForEach-Object {
        "id $(Get-ShortId $_), cwd $($_.cwd), state $($_.state), status $($_.status), pid $($_.pid)"
    }) -join '; '
    $results = @()
    foreach ($row in $fresh) {
        $shortId = Get-ShortId $row
        if (-not $shortId) {
            $results += "a row with pid $($row.pid) has no id and no sessionId, so it was not stopped: stop it by hand"
            continue
        }
        & $claude stop $shortId
        $stopExit = $LASTEXITCODE
        $stopDeadline = (Get-Date).AddSeconds($stopWaitSeconds)
        while ($true) {
            $after = Get-Rows
            $left = @()
            if ($after.Ok) { $left = @($after.Rows | Where-Object { (Get-ShortId $_) -eq $shortId }) }
            if (($after.Ok -and $left.Count -eq 0) -or (Get-Date) -ge $stopDeadline) { break }
            Start-Sleep -Seconds $lookSeconds
        }
        $stopWas = if ($stopExit -eq 0) { "claude stop $shortId exited 0" } else { "claude stop $shortId failed (exit $stopExit)" }
        if (-not $after.Ok) {
            $results += "$stopWas, and the list could not be read after it ($($after.Why)): look, and stop it by hand if it runs"
        } elseif ($left.Count -gt 0) {
            $results += "$stopWas, and the row is still listed (state $($left[0].state), status $($left[0].status)): stop it by hand if it runs"
        } elseif ($stopExit -eq 0) {
            $results += "stopped (id $shortId) and gone"
        } else {
            $results += "$stopWas, and the row is not listed: it is gone (exit 1 with No job matching above means it was already gone)"
        }
    }
    Refuse "the session is not running in its worktree after $waitSeconds seconds ($seen).$lastLook $($results -join '; '). Look before a second try"
}

# The session has a row in its worktree: the row now says it is live, and this
# run's claim on the mark ends.
Close-Mark
$copies = @($fresh | Where-Object { (Get-ShortId $_) -ne (Get-ShortId $session) })
Write-Output ''
if ($copies.Count) {
    Write-Output "warning:   $($copies.Count) other new row(s) named ${Name}: id $((($copies | ForEach-Object { Get-ShortId $_ }) -join ', ')). Look; stop a copy with claude stop <id>"
}
Write-Output "started:   $Name, pid $($session.pid), session $($session.sessionId)"
Write-Output "watch:     $(Show $check)"
