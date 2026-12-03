# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
# Remote half of tests/realwin/console_lock.py: the console (GUI) lock of one LAN test PC, C:\hst-test\console-lock.txt.
# The file holds "<owner> <yyyy-MM-ddTHH:mm:ss>", the same format the older per-agent console-lock.ps1 copies write, so
# both read each other's locks. Every verb prints exactly one line that console_lock.py parses:
#   acquire <owner>  ACQUIRED <owner> <since>                rc 0  created atomically (CreateNew), never overwritten
#                    BUSY <holder> <age-minutes> <since>     rc 3  someone holds it (stale or not: never removed here)
#   release <owner>  RELEASED <owner>                        rc 0
#                    FREE                                    rc 0  nothing to release
#                    NOT-OWNER <holder> <since>              rc 4  held by someone else, left untouched
#   status           FREE | LOCKED <holder> <age-minutes> <since>   rc 0
# <since> is the rest of the file after the owner (other writers may use another date format), or the file time.
# Any other output or exit code means the call failed and the caller must not assume it holds the lock.
param(
    [Parameter(Mandatory = $true)][ValidateSet('acquire', 'release', 'status')][string]$Verb,
    [string]$Owner = ''
)
$ErrorActionPreference = 'Stop'
$lock = 'C:\hst-test\console-lock.txt'

function Read-Holder {
    # Returns @(holder, ageMinutes, since) or $null when there is no lock file.
    try { $item = Get-Item -LiteralPath $lock -EA Stop; $text = [IO.File]::ReadAllText($lock) } catch { return $null }
    $parts = $text.Trim() -split '\s+', 2
    $holder = if ($parts[0]) { $parts[0] } else { '?' }
    $since = if ($parts.Count -ge 2 -and $parts[1]) { $parts[1] } else { $item.LastWriteTime.ToString('s') }
    $age = [int][Math]::Floor(((Get-Date) - $item.LastWriteTime).TotalMinutes)
    return @($holder, $age, $since)
}

if ($Verb -ne 'status' -and $Owner -notmatch '^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$') { 'BAD-OWNER'; exit 2 }
New-Item -ItemType Directory -Force (Split-Path $lock) | Out-Null

switch ($Verb) {
    'status' {
        $h = Read-Holder
        if ($h) { "LOCKED $($h[0]) $($h[1]) $($h[2])" } else { 'FREE' }
        exit 0
    }
    'acquire' {
        $since = Get-Date -Format s
        try {
            $fs = [IO.File]::Open($lock, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        } catch [IO.IOException] {
            $h = Read-Holder
            if ($h) { "BUSY $($h[0]) $($h[1]) $($h[2])" } else { 'BUSY ? 0 ?' }
            exit 3
        }
        try {
            $sw = New-Object IO.StreamWriter($fs)
            $sw.Write("$Owner $since")
            $sw.Close()
        } catch {
            # Created but not written: remove our own empty file so nobody waits on a lock without an owner.
            try { $fs.Dispose() } catch {}
            Remove-Item -LiteralPath $lock -Force -EA SilentlyContinue
            "ERROR $($_.Exception.Message)"; exit 1
        }
        "ACQUIRED $Owner $since"; exit 0
    }
    'release' {
        $h = Read-Holder
        if (-not $h) { 'FREE'; exit 0 }
        if ($h[0] -cne $Owner) { "NOT-OWNER $($h[0]) $($h[2])"; exit 4 }
        Remove-Item -LiteralPath $lock -Force
        "RELEASED $Owner"; exit 0
    }
}
