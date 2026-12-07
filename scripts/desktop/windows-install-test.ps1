# PSST (R-2701-UX): Windows install / update / uninstall must never ask for a reboot.
#
#   pwsh scripts/desktop/windows-install-test.ps1 -NewSetup <psst-windows-…-setup.exe> -OutDir <dir>
#        [-OldMsi <psst-windows-…-b42.msi>] [-OldSquirrel <psst-windows-…-b42-setup.exe>]
#
# Runs on a clean Windows runner (web-desktop.yml, job "Windows install test"). Steps:
#   fresh-install   new setup.exe /S with a basic-user (non-admin) token (runas /trustlevel:0x20000)
#   update-running  new setup.exe /S --updated --force-run while psst runs (= the in-app update): psst is closed
#                   and started again
#   uninstall       "Uninstall psst.exe" /S while psst runs
#   from-msi        old per-machine MSI installed + running, then new setup.exe /S --force-run: the MSI is removed
#   from-squirrel   old Squirrel setup.exe installed + running, then new setup.exe /S --force-run
#   final-uninstall
# Every step asserts: exit code not 3010/1641 (and 0), no new PendingFileRenameOperations entries, no
# RebootRequired / RebootPending keys, no "in use" errors in the MSI logs, psst running from the expected place.
# Everything is logged to OutDir (transcript, registry snapshots, MSI and migration logs, results.json).
param(
    [Parameter(Mandatory = $true)][string]$NewSetup,
    [Parameter(Mandatory = $true)][string]$OutDir,
    [string]$OldMsi = "",
    [string]$OldSquirrel = ""
)
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
Start-Transcript -Path (Join-Path $OutDir "transcript.txt") | Out-Null
$Results = [System.Collections.Generic.List[object]]::new()
$Failed = 0
$Work = "C:\psst-it"
New-Item -ItemType Directory -Force -Path $Work | Out-Null
# the basic-user (non-admin) install in step 1 writes its exit code here
& icacls.exe $Work /grant "*S-1-1-0:(OI)(CI)F" | Out-Null
Copy-Item $NewSetup "$Work\new-setup.exe"
$NewSetup = "$Work\new-setup.exe"
$PerUserDir = Join-Path $env:LOCALAPPDATA "Programs\psst"
$MsiDir = Join-Path ${env:ProgramFiles} "psst"
$SquirrelDir = Join-Path $env:LOCALAPPDATA "psst"
$MigrateLog = Join-Path $env:TEMP "psst-install-migrate.log"
$MsiUninstallLog = Join-Path $env:TEMP "psst-msi-uninstall.log"
$UpgradeCode = "{C43E4AE6-6036-5295-8D87-CC089C9A27E3}"

function Say([string]$m) { Write-Host "[$(Get-Date -Format HH:mm:ss)] $m" }

# Start-Process -Wait in PowerShell 7 also waits for every child process (psst started by --force-run would block it):
# wait for the process itself only
function Invoke-Wait([string]$file, [string[]]$argList, [int]$timeoutSec = 600) {
    $p = Start-Process -FilePath $file -ArgumentList $argList -PassThru
    $null = $p.Handle
    if (-not $p.WaitForExit($timeoutSec * 1000)) { throw "$file did not finish within $timeoutSec s" }
    return $p.ExitCode
}

# Runs a command line with a basic-user token (runas /trustlevel:0x20000: Administrators = deny only), like a normal
# user whose admin rights are filtered by UAC. Returns the exit code, or $null if it did not finish.
$script:BasicN = 0
function Invoke-AsBasicUser([string]$cmdline, [int]$timeoutSec = 300) {
    $script:BasicN++
    $cmd = "$Work\basic$($script:BasicN).cmd"; $rc = "$Work\basic$($script:BasicN).rc"
    Set-Content $cmd "@echo off`r`nwhoami /groups > `"$Work\groups$($script:BasicN).txt`"`r`n$cmdline`r`n> `"$rc`" echo %ERRORLEVEL%`r`n" -Encoding ascii
    Say "as basic user: $cmdline"
    & runas.exe /trustlevel:0x20000 $cmd | Out-Host
    if ($LASTEXITCODE -ne 0) { Say "runas exit code $LASTEXITCODE"; return $null }
    for ($i = 0; $i -lt $timeoutSec; $i++) {
        Start-Sleep -Seconds 1
        if (Test-Path $rc) {
            $v = "$(Get-Content $rc -Raw -ErrorAction SilentlyContinue)".Trim()
            if ($v -match '^\d+$') { return [int]$v }
        }
    }
    return $null
}

function Get-RebootState {
    $sm = Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager" -ErrorAction SilentlyContinue
    [pscustomobject]@{
        PendingFileRenameOperations = @($sm.PendingFileRenameOperations | Where-Object { $_ })
        PendingFileRenameOperations2 = @($sm.PendingFileRenameOperations2 | Where-Object { $_ })
        WURebootRequired = Test-Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired"
        CBSRebootPending = Test-Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending"
        UpdateExeVolatile = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Updates" -ErrorAction SilentlyContinue).UpdateExeVolatile
    }
}

function Get-PsstProcesses {
    @(Get-CimInstance Win32_Process -Filter "Name = 'psst.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.ExecutablePath } | ForEach-Object { [pscustomobject]@{ Id = $_.ProcessId; Path = $_.ExecutablePath } })
}

function Stop-Psst {
    Get-Process psst -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}

function Start-Psst([string]$exe) {
    Say "starting $exe"
    Start-Process -FilePath $exe -ArgumentList "--no-update" | Out-Null
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        $p = Get-PsstProcesses | Where-Object { $_.Path -eq $exe }
        if ($p) { Start-Sleep -Seconds 8; Say "running: $($p.Count) psst.exe processes"; return }
    }
    throw "psst did not start from $exe"
}

function Wait-PsstFrom([string]$dir, [int]$seconds = 60) {
    for ($i = 0; $i -lt $seconds; $i++) {
        $p = Get-PsstProcesses | Where-Object { $_.Path.StartsWith($dir, [StringComparison]::OrdinalIgnoreCase) }
        if ($p) { return $p }
        Start-Sleep -Seconds 1
    }
    return @()
}

function Wait-NoProcess([string[]]$names, [int]$seconds = 180) {
    for ($i = 0; $i -lt $seconds; $i++) {
        if (-not (Get-Process -Name $names -ErrorAction SilentlyContinue)) { return $true }
        Start-Sleep -Seconds 1
    }
    return $false
}

function Get-UninstallEntries {
    foreach ($root in "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall",
                      "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                      "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall") {
        Get-ChildItem $root -ErrorAction SilentlyContinue | ForEach-Object {
            $v = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
            if ($v.DisplayName -like "psst*") {
                [pscustomobject]@{ Key = $_.Name; DisplayName = $v.DisplayName; Version = $v.DisplayVersion
                    UninstallString = $v.UninstallString; InstallLocation = $v.InstallLocation }
            }
        }
    }
}

function Get-MsiProducts {
    try { @((New-Object -ComObject WindowsInstaller.Installer).RelatedProducts($UpgradeCode)) } catch { @() }
}

function Test-LogsForLocks([string[]]$files) {
    $hits = @()
    foreach ($f in $files) {
        if (-not (Test-Path $f)) { continue }
        $hits += Select-String -Path $f -Pattern "ReplacedInUseFiles", "is being held in use", "Error 1306",
            "Error 1603", "files in use", "holds file", "reboot is required", "asked for a reboot", "still running" -SimpleMatch |
            ForEach-Object { "$($f | Split-Path -Leaf):$($_.LineNumber): $($_.Line.Trim())" }
    }
    $hits
}

$Baseline = Get-RebootState
$Baseline | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $OutDir "reboot-baseline.json")
Say "baseline: $($Baseline.PendingFileRenameOperations.Count) PendingFileRenameOperations entries, WU RebootRequired=$($Baseline.WURebootRequired), CBS RebootPending=$($Baseline.CBSRebootPending)"

function Check-Step([string]$name, [int]$exitCode, [string[]]$problems, [string[]]$logs = @()) {
    $now = Get-RebootState
    $newPfro = @($now.PendingFileRenameOperations | Where-Object { $Baseline.PendingFileRenameOperations -notcontains $_ })
    $newPfro2 = @($now.PendingFileRenameOperations2 | Where-Object { $Baseline.PendingFileRenameOperations2 -notcontains $_ })
    $p = [System.Collections.Generic.List[string]]::new()
    foreach ($x in $problems) { if ($x) { $p.Add($x) } }
    if ($exitCode -eq 3010 -or $exitCode -eq 1641) { $p.Add("exit code $exitCode = reboot requested") }
    elseif ($exitCode -ne 0) { $p.Add("exit code $exitCode") }
    if ($newPfro.Count -gt 0) { $p.Add("new PendingFileRenameOperations: $($newPfro -join ' | ')") }
    if ($newPfro2.Count -gt 0) { $p.Add("new PendingFileRenameOperations2: $($newPfro2 -join ' | ')") }
    if ($now.WURebootRequired -and -not $Baseline.WURebootRequired) { $p.Add("WindowsUpdate RebootRequired key appeared") }
    if ($now.CBSRebootPending -and -not $Baseline.CBSRebootPending) { $p.Add("CBS RebootPending key appeared") }
    if ($now.UpdateExeVolatile -and -not $Baseline.UpdateExeVolatile) { $p.Add("UpdateExeVolatile appeared") }
    foreach ($h in (Test-LogsForLocks $logs)) { $p.Add("log: $h") }
    $r = [pscustomobject]@{
        step = $name; exitCode = $exitCode; ok = ($p.Count -eq 0); problems = @($p)
        pendingFileRenameOperations = $now.PendingFileRenameOperations.Count
        newPendingFileRenameOperations = $newPfro.Count
        rebootRequiredKey = $now.WURebootRequired; rebootPendingKey = $now.CBSRebootPending
        uninstallEntries = @(Get-UninstallEntries); psstProcesses = @(Get-PsstProcesses)
    }
    $Results.Add($r)
    $r | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $OutDir "step-$name.json")
    if ($r.ok) { Say "STEP ${name}: OK (exit $exitCode, no reboot request)" }
    else { $script:Failed++; Say "STEP ${name}: FAILED"; $p | ForEach-Object { Say "   - $_" } }
}

function Save-Log([string]$src, [string]$name) {
    if (Test-Path $src) { Copy-Item $src (Join-Path $OutDir $name) -Force; Remove-Item $src -Force }
}

function Run-NewSetup([string[]]$argList) {
    Say "running new-setup.exe $($argList -join ' ')"
    $code = Invoke-Wait $NewSetup $argList
    Say "new-setup.exe exit code $code"
    return $code
}

function Uninstall-New([string]$name) {
    $problems = @()
    $un = Join-Path $PerUserDir "Uninstall psst.exe"
    if (-not (Test-Path $un)) { Check-Step $name 0 @("$un missing"); return }
    # a normal user uninstalls with a filtered token; psst is running (started by that user)
    Stop-Psst
    Invoke-AsBasicUser "start `"`" `"$(Join-Path $PerUserDir 'psst.exe')`" --no-update" 60 | Out-Null
    if (-not (Wait-PsstFrom $PerUserDir 30)) { $problems += "could not start psst as basic user" } else { Start-Sleep -Seconds 8 }
    Say "running '$un' /S as basic user (psst running: $(@(Get-PsstProcesses).Count) processes)"
    $code = Invoke-AsBasicUser "`"$un`" /S" 120
    if ($null -eq $code) { $problems += "basic-user uninstall did not report an exit code"; $code = -1 }
    # the NSIS uninstaller copies itself to %TEMP% (Un_A.exe) and returns at once: wait for that copy
    Start-Sleep -Seconds 2
    if (-not (Wait-NoProcess @("Un_A", "Un_B", "Au_") 180)) { $problems += "uninstaller still running after 180 s" }
    for ($i = 0; $i -lt 30 -and (Test-Path (Join-Path $PerUserDir "psst.exe")); $i++) { Start-Sleep -Seconds 1 }
    if (Test-Path (Join-Path $PerUserDir "psst.exe")) { $problems += "psst.exe still in $PerUserDir" }
    if (Get-PsstProcesses) { $problems += "psst still running after uninstall" }
    if (Get-UninstallEntries | Where-Object { $_.UninstallString -like "*Uninstall psst.exe*" }) { $problems += "uninstall entry still present" }
    $lnk = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\psst.lnk"
    if (Test-Path $lnk) { $problems += "Start menu shortcut left: $lnk" }
    Check-Step $name $code $problems
}

# ---------------------------------------------------------------- installer facts
$fs = [System.IO.File]::OpenRead($NewSetup)
$buf = New-Object byte[] (4MB)
$n = $fs.Read($buf, 0, $buf.Length); $fs.Close()
$text = [System.Text.Encoding]::ASCII.GetString($buf, 0, $n)
$level = [regex]::Match($text, 'requestedExecutionLevel\s+level="([^"]+)"').Groups[1].Value
Say "installer manifest requestedExecutionLevel: '$level' (asInvoker = no admin rights requested)"
$sig = Get-AuthenticodeSignature $NewSetup
Say "installer signature: $($sig.Status) $($sig.SignerCertificate.Subject)"
$facts = [ordered]@{ requestedExecutionLevel = $level; signature = "$($sig.Status)"; signer = "$($sig.SignerCertificate.Subject)"
    file = (Get-Item $NewSetup).VersionInfo | Select-Object ProductName, ProductVersion, FileVersion, CompanyName }
$facts | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $OutDir "installer-facts.json")
$buf = $null; $text = $null

try {
    # ------------------------------------------------------------ 1. fresh install, basic-user token
    $problems = @()
    if ($level -ne "asInvoker") { $problems += "installer requests '$level' instead of asInvoker" }
    $code = Invoke-AsBasicUser "`"$NewSetup`" /S" 300
    $groups = "$Work\groups$($script:BasicN).txt"
    if (Test-Path $groups) {
        Copy-Item $groups (Join-Path $OutDir "fresh-install-whoami-groups.txt")
        $admin = Select-String -Path $groups -Pattern "BUILTIN\\Administrators" | Select-Object -First 1
        Say "basic-user token, Administrators group: $($admin.Line)"
        if ($admin -and $admin.Line -notmatch "deny only|Group used for deny only") { $problems += "runas token still has Administrators enabled" }
    }
    if ($null -eq $code) {
        $problems += "basic-user install did not finish"
        $code = Run-NewSetup @("/S")
    }
    $exe = Join-Path $PerUserDir "psst.exe"
    if (-not (Test-Path $exe)) { $problems += "psst.exe not in $PerUserDir" }
    if (Test-Path $MsiDir) { $problems += "something was installed to $MsiDir" }
    if (-not (Get-UninstallEntries | Where-Object { $_.Key -like "HKEY_CURRENT_USER*" -and $_.UninstallString -like "*Uninstall psst.exe*" })) {
        $problems += "no per-user (HKCU) uninstall entry"
    }
    Say "installed: $((Get-Item $exe -ErrorAction SilentlyContinue).VersionInfo.FileVersion) in $PerUserDir"
    Save-Log $MigrateLog "fresh-install-migrate.log"
    Check-Step "fresh-install" $code $problems

    # ------------------------------------------------------------ 2. in-app update while psst runs
    Start-Psst $exe
    $before = @(Get-PsstProcesses | ForEach-Object Id)
    $code = Run-NewSetup @("/S", "--updated", "--force-run")
    $problems = @()
    $still = @(Get-PsstProcesses | Where-Object { $before -contains $_.Id })
    if ($still.Count) { $problems += "old psst processes still running: $($still.Id -join ',')" }
    $after = Wait-PsstFrom $PerUserDir 60
    if (-not $after) { $problems += "psst was not started again after the update" }
    else { Say "psst restarted: pids $(@($after.Id) -join ',')" }
    Save-Log $MigrateLog "update-running-migrate.log"
    Check-Step "update-running" $code $problems

    # ------------------------------------------------------------ 3. uninstall while psst runs
    Uninstall-New "uninstall"
    if (-not (Test-Path (Join-Path $env:APPDATA "psst"))) { Say "note: %APPDATA%\psst does not exist (app data)" }
    else { Say "%APPDATA%\psst (chats, keys) kept after uninstall: OK" }

    # ------------------------------------------------------------ 4. update from the old per-machine MSI
    if ($OldMsi) {
        Copy-Item $OldMsi "$Work\old.msi"
        Say "installing old MSI (per-machine, as admin like the users did)"
        $c = Invoke-Wait "msiexec.exe" @("/i", "$Work\old.msi", "/qn", "/l*v", "`"$OutDir\from-msi-old-install.log`"")
        Say "old MSI install exit code $c"
        $oldExe = Join-Path $MsiDir "psst.exe"
        if ($c -ne 0 -or -not (Test-Path $oldExe)) { throw "old MSI did not install (exit $c)" }
        Check-Step "old-msi-install(setup)" $c @() @("$OutDir\from-msi-old-install.log")
        Start-Psst $oldExe
        $code = Run-NewSetup @("/S", "--force-run")
        $problems = @()
        Save-Log $MigrateLog "from-msi-migrate.log"
        Save-Log $MsiUninstallLog "from-msi-msiexec-uninstall.log"
        $mig = Join-Path $OutDir "from-msi-migrate.log"
        if (Test-Path $mig) {
            Get-Content $mig | ForEach-Object { Say "  migrate: $_" }
            $m = Select-String -Path $mig -Pattern "msiexec exit code (\d+)" | Select-Object -Last 1
            if (-not $m) { $problems += "migration did not run msiexec" }
            elseif ([int]$m.Matches[0].Groups[1].Value -ne 0) { $problems += "msiexec /x exit code $($m.Matches[0].Groups[1].Value)" }
        } else { $problems += "no migration log" }
        if (Get-MsiProducts) { $problems += "old MSI still installed: $(Get-MsiProducts)" }
        if (Test-Path $oldExe) { $problems += "$oldExe still exists" }
        if (Get-PsstProcesses | Where-Object { $_.Path -like "$MsiDir*" }) { $problems += "old psst still running" }
        if (-not (Wait-PsstFrom $PerUserDir 60)) { $problems += "new psst not started after the update" }
        if (-not (Test-Path (Join-Path $PerUserDir "psst.exe"))) { $problems += "new psst not installed" }
        Check-Step "from-msi" $code $problems @("$OutDir\from-msi-msiexec-uninstall.log", $mig)
        Uninstall-New "from-msi-uninstall"
    }

    # ------------------------------------------------------------ 5. update from the old Squirrel setup.exe
    if ($OldSquirrel) {
        Copy-Item $OldSquirrel "$Work\old-squirrel-setup.exe"
        Say "installing old Squirrel setup.exe --silent"
        $c = Invoke-Wait "$Work\old-squirrel-setup.exe" @("--silent")
        Say "Squirrel setup exit code $c"
        $oldExe = Get-ChildItem $SquirrelDir -Recurse -Filter psst.exe -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match "\\app-[^\\]+\\psst\.exe$" } | Select-Object -First 1
        if (-not $oldExe) { throw "old Squirrel install not found in $SquirrelDir" }
        Check-Step "old-squirrel-install(setup)" $c @()
        if (-not (Get-PsstProcesses | Where-Object { $_.Path -eq $oldExe.FullName })) { Start-Psst $oldExe.FullName }
        $code = Run-NewSetup @("/S", "--force-run")
        $problems = @()
        Save-Log $MigrateLog "from-squirrel-migrate.log"
        $mig = Join-Path $OutDir "from-squirrel-migrate.log"
        if (Test-Path $mig) { Get-Content $mig | ForEach-Object { Say "  migrate: $_" } } else { $problems += "no migration log" }
        if (Get-PsstProcesses | Where-Object { $_.Path -like "$SquirrelDir\*" }) { $problems += "old Squirrel psst still running" }
        if (Get-ChildItem $SquirrelDir -Recurse -Filter psst.exe -ErrorAction SilentlyContinue) { $problems += "old Squirrel psst.exe still in $SquirrelDir" }
        if (-not (Wait-PsstFrom $PerUserDir 60)) { $problems += "new psst not started after the update" }
        Check-Step "from-squirrel" $code $problems @($mig)
    }

    # ------------------------------------------------------------ 6. final uninstall
    if (Test-Path (Join-Path $PerUserDir "Uninstall psst.exe")) { Uninstall-New "final-uninstall" }
} catch {
    $Failed++
    Say "ERROR: $_"
    $Results.Add([pscustomobject]@{ step = "error"; ok = $false; problems = @("$_") })
} finally {
    Stop-Psst
    $Results | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $OutDir "results.json")
    $md = @("### Windows install test (no reboot)", "", "| step | exit | new PFRO | RebootRequired | RebootPending | result |", "|---|---|---|---|---|---|")
    foreach ($r in $Results) {
        $md += "| $($r.step) | $($r.exitCode) | $($r.newPendingFileRenameOperations) | $($r.rebootRequiredKey) | $($r.rebootPendingKey) | $(if ($r.ok) { 'OK' } else { 'FAIL: ' + (($r.problems -join '; ') -replace '\|', '/') }) |"
    }
    $md -join "`n" | Set-Content (Join-Path $OutDir "summary.md")
    if ($env:GITHUB_STEP_SUMMARY) { $md -join "`n" | Add-Content $env:GITHUB_STEP_SUMMARY }
    Stop-Transcript | Out-Null
}
if ($Failed) { Write-Host "::error::Windows install test: $Failed step(s) failed"; exit 1 }
Write-Host "Windows install test: all steps OK, no reboot requested"
exit 0
