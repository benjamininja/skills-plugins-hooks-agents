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

  One counter sample takes about 2 s: the paging rate needs two readings.
#>
$ErrorActionPreference = 'Stop'

$figure = [ordered]@{ availableMB = $null; pagesInPerSec = $null; commitPercent = $null }
$paths = [ordered]@{
    availableMB   = '\Memory\Available MBytes'
    pagesInPerSec = '\Memory\Pages Input/sec'
    commitPercent = '\Memory\% Committed Bytes In Use'
}

try {
    $sample = Get-Counter -Counter @($paths.Values) -SampleInterval 1 -MaxSamples 1 -ErrorAction Stop
    foreach ($key in $paths.Keys) {
        $hit = $sample.CounterSamples | Where-Object { $_.Path -like "*$($paths[$key].ToLowerInvariant())" } | Select-Object -First 1
        if ($hit -and $null -ne $hit.CookedValue) { $figure[$key] = [math]::Round([double]$hit.CookedValue, 1) }
    }
} catch {
    # All three stay null: the caller refuses on a missing availableMB and
    # prints "not read" for the other two.
}

$figure | ConvertTo-Json -Compress
