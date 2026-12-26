<#
.SYNOPSIS
  Print the session rows (claude agents --json) for dispatch.ps1's first read.

.DESCRIPTION
  Runs <Claude> agents --json and prints its output. With no -Claude it runs
  nothing and fails: dispatch.ps1 passes the config's claude command only for
  a project on the owner's list, so a dry run in any other folder never runs a
  program that folder's config names.

  dispatch.ps1 calls this file by its place beside itself ($PSScriptRoot).
  Nothing points it elsewhere.
#>
param([string]$Claude)

$ErrorActionPreference = 'Stop'
if (-not $Claude) {
    throw "not read: this project is not on the owner's list, so no command of its config was run"
}
$text = & $Claude agents --json
if ($LASTEXITCODE -ne 0) { throw "claude agents --json exited $LASTEXITCODE" }
$text
