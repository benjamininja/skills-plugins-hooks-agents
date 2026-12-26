<#
.SYNOPSIS
  Read the machine's memory figures for dispatch.ps1 and print them as one
  JSON line.

.DESCRIPTION
  Prints {"availableMB":n,"pagesInPerSec":n,"commitPercent":n}. A figure the
  machine would not give is null. Only availableMB can hold a dispatch; the
  other two are printed for tuning and decide nothing.

  dispatch.ps1 calls this file by its place beside itself ($PSScriptRoot).
  There is no parameter, config key or environment variable that points it
  elsewhere, so a real run reads the installed plugin's copy and no session
  can feed the script a figure of its own.

  Two reads, so that a failure of the figures that decide nothing never
  costs the one that does: available memory is read in a call of its own,
  and the paging rate and commit share in a second call. If the second
  fails, only those two are null. The second takes about 2 s: the paging
  rate needs two readings.
#>
$ErrorActionPreference = 'Stop'

$figure = [ordered]@{ availableMB = $null; pagesInPerSec = $null; commitPercent = $null }

function Read-Counters([string[]]$Paths) {
    $sample = Get-Counter -Counter $Paths -SampleInterval 1 -MaxSamples 1 -ErrorAction Stop
    foreach ($path in $Paths) {
        $hit = $sample.CounterSamples | Where-Object { $_.Path -like "*$($path.ToLowerInvariant())" } | Select-Object -First 1
        if ($hit -and $null -ne $hit.CookedValue) { [math]::Round([double]$hit.CookedValue, 1) } else { $null }
    }
}

# Read one: available memory, the figure that can hold a dispatch.
try {
    $figure.availableMB = @(Read-Counters @('\Memory\Available MBytes'))[0]
} catch {
    # Stays null: the caller refuses on a missing availableMB.
}

# Read two: the paging rate and the commit share. A failure leaves only
# these two null, and the caller prints "not read" for them.
try {
    $pair = @(Read-Counters @('\Memory\Pages Input/sec', '\Memory\% Committed Bytes In Use'))
    $figure.pagesInPerSec = $pair[0]
    $figure.commitPercent = $pair[1]
} catch {
}

$figure | ConvertTo-Json -Compress
