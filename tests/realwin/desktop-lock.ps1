# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
# Mutex for a Windows console desktop shared by UI-audit workers of several projects (one console session per PC).
# Usage: desktop-lock.ps1 acquire <owner> | release <owner> | status [<owner>] | refresh <owner> | break <owner> <reason...>
#   acquire  rc 0 "ACQUIRED <owner>"; rc 3 "BUSY <holder> <since>" or "BUSY YIELD to <waiters>". Atomic (CreateNew).
#            Never removes a lock: one not refreshed for 2 hours is reported on a "STALE ..." line before BUSY.
#   release  rc 0 "RELEASED" or "NOT-OWNER" (someone else's lock is left alone); also removes waiting-<owner>.
#   status   rc 0 "LOCKED <holder> <since>" or "FREE", then the last refresh and the waiting-* markers.
#   refresh  rc 0 "REFRESHED <owner>": the holder touches the lock; call it at least every 10 minutes while a run
#            lasts. rc 4 "NOT-OWNER <holder> <since>" or "FREE" for anyone else, nothing is changed.
#   break    rc 0 "BROKEN <holder> <since>" (or "FREE"): removes the lock whoever holds it and appends
#            "<time> <caller> <broken holder and since> <reason>" (tab separated) to lock-breaks.log. Only when the
#            holder has surely stopped. rc 2 without a reason.
# Fairness: a worker that finds the lock busy leaves a waiting-<owner> marker; while another worker's marker is
# fresher than 10 minutes, acquire refuses (YIELD) so the waiting side gets the next turn instead of being starved.
# Markers older than 1 day are removed by acquire.
# The lock lives in C:\hst-test\ui-audit; -LockDir or HST_DESKTOP_LOCK_DIR move it (tests only).
param(
    [Parameter(Mandatory = $true, Position = 0)][ValidateSet('acquire', 'release', 'status', 'refresh', 'break')]
    [string]$Verb,
    [Parameter(Position = 1)][string]$Owner = '',
    [Parameter(Position = 2, ValueFromRemainingArguments = $true)][string[]]$Reason = @(),
    [string]$LockDir = ''
)
$ErrorActionPreference = 'Stop'
$StaleMinutes = 120
$dir = if ($LockDir) { $LockDir } elseif ($env:HST_DESKTOP_LOCK_DIR) { $env:HST_DESKTOP_LOCK_DIR } else { 'C:\hst-test\ui-audit' }
New-Item -ItemType Directory -Force $dir | Out-Null
$lock = Join-Path $dir 'desktop.lock'
$marker = Join-Path $dir "waiting-$Owner"

function Read-Lock {
    # @{ Text = '<holder> <since>'; Holder; Minutes since the last write (acquire or refresh); Item } or $null.
    try { $item = Get-Item -LiteralPath $lock -EA Stop; $text = [IO.File]::ReadAllText($lock).Trim() } catch { return $null }
    @{ Text = $text; Holder = ($text -split '\s+', 2)[0]; Item = $item
       Minutes = [int][Math]::Floor(((Get-Date) - $item.LastWriteTime).TotalMinutes) }
}
function Waiters { Get-ChildItem -LiteralPath $dir -Filter 'waiting-*' -EA SilentlyContinue }
function Fresh-Waiters { Waiters | ? { $_.Name -ne "waiting-$Owner" -and ((Get-Date) - $_.LastWriteTime).TotalMinutes -lt 10 } }
function Stale-Line($l) {
    if ($l -and $l.Minutes -ge $StaleMinutes) {
        "STALE desktop lock of $($l.Holder) ($($l.Text)) not refreshed for $($l.Minutes) min; not removed. " +
        "Ask $($l.Holder); only if it has surely stopped: desktop-lock.ps1 break <you> <reason>"
    }
}

if ($Verb -ne 'status' -and $Owner -notmatch '^\S+$') { 'BAD-OWNER'; exit 2 }

switch ($Verb) {
    'status' {
        $l = Read-Lock
        if ($l) { "LOCKED $($l.Text)"; "last refresh $($l.Item.LastWriteTime.ToString('s')) ($($l.Minutes) min ago)"; Stale-Line $l }
        else { 'FREE' }
        Waiters | % { "$($_.Name) since $($_.LastWriteTime)" }
        exit 0
    }
    'acquire' {
        Waiters | ? { ((Get-Date) - $_.LastWriteTime).TotalDays -gt 1 } | Remove-Item -Force -EA SilentlyContinue
        Stale-Line (Read-Lock)
        $w = Fresh-Waiters
        if ($w -and -not (Test-Path -LiteralPath $marker)) { "BUSY YIELD to " + ($w.Name -join ','); exit 3 }
        try { $fs = [IO.File]::Open($lock, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None) }
        catch [IO.IOException] {
            if (Test-Path -LiteralPath $marker) { (Get-Item -LiteralPath $marker).LastWriteTime = Get-Date }
            else { Set-Content -LiteralPath $marker (Get-Date -Format s) }
            $l = Read-Lock
            "BUSY " + $(if ($l) { $l.Text } else { '?' }); exit 3
        }
        try { $sw = New-Object IO.StreamWriter($fs); $sw.Write("$Owner $(Get-Date -Format s)"); $sw.Close() }
        catch {
            # Created but not written: remove our own empty file so nobody waits on a lock without an owner.
            try { $fs.Dispose() } catch {}
            Remove-Item -LiteralPath $lock -Force -EA SilentlyContinue
            "ERROR $($_.Exception.Message)"; exit 1
        }
        Remove-Item -LiteralPath $marker -Force -EA SilentlyContinue
        "ACQUIRED $Owner"; exit 0
    }
    'release' {
        Remove-Item -LiteralPath $marker -Force -EA SilentlyContinue
        $l = Read-Lock
        if ($l -and $l.Holder -eq $Owner) { Remove-Item -LiteralPath $lock -Force; 'RELEASED' } else { 'NOT-OWNER' }
        exit 0
    }
    'refresh' {
        $l = Read-Lock
        if (-not $l) { 'FREE'; exit 4 }
        if ($l.Holder -ne $Owner) { "NOT-OWNER $($l.Text)"; exit 4 }
        $l.Item.LastWriteTime = Get-Date
        "REFRESHED $Owner"; exit 0
    }
    'break' {
        $why = ($Reason -join ' ').Trim()
        if (-not $why) { 'BAD-REASON: break needs a reason'; exit 2 }
        # Rename first so the lock that is logged is exactly the one removed, even if its holder releases meanwhile.
        $moved = Join-Path $dir ("desktop.lock.broken-" + [guid]::NewGuid().ToString('N'))
        try { [IO.File]::Move($lock, $moved) } catch [IO.FileNotFoundException] { 'FREE'; exit 0 }
        $text = [IO.File]::ReadAllText($moved).Trim()
        Remove-Item -LiteralPath $moved -Force
        $line = (Get-Date -Format s), $Owner, $text, ($why -replace '[\t\r\n]+', ' ') -join "`t"
        Add-Content -LiteralPath (Join-Path $dir 'lock-breaks.log') -Value $line
        "BROKEN $text"; exit 0
    }
}
