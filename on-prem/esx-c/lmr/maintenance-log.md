# LMR Maintenance Log

## 2026-04-18 - Runbook Created

Scope:

- Created ESX-C starter runbook structure.
- Inspected repository documentation and local SSH alias configuration only.
- No connection to `LMR` was made during this entry.
- No VMware, Windows, GPO, firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data changes were made.

Findings:

- Repo already had Windows remote-admin guidance in `docs/windows-ssh.md` and `docs/ssh-config.md`.
- Repo already had ESX-D and ESX-E on-prem runbook patterns under `on-prem/`.
- Local SSH config resolves `win-lmr` to `192.168.1.8` as local `Administrateur`.
- Local SSH config resolves `winad-lmr` to `192.168.1.8` as `format\Administrateur`.
- Both aliases use `~/.ssh/windows-admin_ed25519`.
- Role, domain membership, service state, firewall scope, update state, event logs, and disk state are not yet verified.

Next safe checks:

- Verify `win-lmr` with read-only `hostname` and `whoami`.
- Verify `winad-lmr` only after confirming current local access and domain membership expectations.
- Record role, hostname, domain membership, IP, SSH alias state, WinRM state, firewall scope, updates, services, event logs, and disk state before changes.

## 2026-04-18 - Pre-Update Discovery

Scope:

- Performed read-only preflight before installing Windows updates.
- No reboot, snapshot, migration, power, firewall, SSH, WinRM, GPO, or data changes were made during discovery.

Findings:

- `win-lmr` authenticated key-only and returned hostname `LMR`, identity `lmr\administrateur`.
- `winad-lmr` authenticated key-only and returned hostname `LMR`, identity `format\administrateur`.
- OS: Windows Server 2022 Standard, version `10.0.20348`.
- Domain: `format.lu`.
- Domain role: `MemberServer`.
- Domain secure channel was healthy; `nltest /sc_query:format.lu` succeeded against `\\PDC.format.lu`.
- Services: `sshd` was `Running`/`Automatic`; `WinRM` was `Stopped`/`Disabled`.
- `winrm enumerate winrm/config/listener` failed because WinRM was not running.
- Remote-admin firewall address filters for the expected SSH/WinRM rules were scoped to `192.168.1.73` and `192.168.113.2`.
- Disk health reported healthy volumes; `C:` had about 31 GB free of about 128 GB and `D:` had about 963 GB free of about 1.1 TB.
- Recent hotfixes showed March 2026 security updates installed.
- Last 7 days event count: `System=0`, `Application=63` warnings/errors.
- Pending Windows Update inventory showed 4 software updates:
  - Security Update for SQL Server 2019 RTM GDR (`KB5084817`)
  - Windows Malicious Software Removal Tool x64 v5.140 (`KB890830`)
  - 2026-04 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1 (`KB5084071`)
  - 2026-04 cumulative update for Microsoft server operating system version 21H2 (`KB5082142`)

Blast radius:

- `LMR` is confirmed as a domain-joined Windows member server, but application role is still not verified.
- The pending SQL Server 2019 security update implies SQL Server is installed or update-applicable on this host; treat as potentially application-critical.
- Installing OS and SQL updates may require a later reboot or service restart even though the update search reported `Reboot=False` before installation.
- Do not reboot without an explicit maintenance window because production role and user impact are not yet documented.

## 2026-04-18 - Windows Updates Installed, Reboot Pending

Scope:

- Installed pending software updates using the Windows Update COM API from a temporary `NT AUTHORITY\SYSTEM` scheduled task.
- No reboot was performed.
- No VMware, GPO, firewall, SSH, WinRM, power, snapshot, migration, or data changes were made.
- Temporary scheduled task `FormatOps-WindowsUpdate-NoReboot` was deleted after completion.
- Temporary installer script `C:\ProgramData\FormatOps\Install-WindowsUpdates-NoReboot.ps1` was removed after completion.
- Installer log was left on the server at `C:\ProgramData\FormatOps\Logs\windows-update-20260418-lmr.log`.

Result:

- Updates ran as `NT AUTHORITY\SYSTEM`.
- Download result: `2` (succeeded).
- Install result: `2` (succeeded).
- `RebootRequired=True`.
- Installed successfully with per-update `hresult=0x00000000`:
  - Security Update for SQL Server 2019 RTM GDR (`KB5084817`)
  - Windows Malicious Software Removal Tool x64 v5.140 (`KB890830`)
  - 2026-04 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1 (`KB5084071`)
  - 2026-04 cumulative update for Microsoft server operating system version 21H2 (`KB5082142`)

Post-checks:

- `LMR` remained reachable over SSH after install.
- Domain secure channel remained healthy.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Windows Update search still listed `KB5082142` as pending, consistent with the reboot-required state.
- Registry reboot check: `HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired` exists.

Next:

- Schedule an explicit reboot window for `LMR` before considering the cumulative update complete.
- After reboot, verify application role, SQL Server state if applicable, domain secure channel, event logs, disk state, and Windows Update pending count.

## 2026-04-18 - Reboot Completed After Updates

Scope:

- Rebooted `LMR` with explicit approval after successful update installation.
- No VMware, GPO, firewall, SSH, WinRM, snapshot, migration, or data changes were made.

Result:

- Reboot completed successfully.
- Post-reboot boot time: 2026-04-18 22:31:04.
- `LMR` remained reachable over SSH as `lmr\administrateur`.
- Windows Update pending count after reboot: `0`.
- Registry reboot check after reboot: `False`.
- Domain secure channel remained healthy.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.

Next:

- Verify application role and SQL Server state if applicable.
- Review post-reboot event logs during the next application-specific health check.

## 2026-05-03 - Planned Shutdown For ESX-C Host Maintenance

Scope:

- Operator indicated `LMR` would be shut down as part of a coordinated three-VM
  ESX-C host-maintenance window.
- This entry records the approved maintenance context only.
- No live verification command was run from this thread at the time of
  documentation.

Findings:

- `LMR` had already completed its April 2026 Windows update and reboot cycle in
  the earlier entries above.
- The planned shutdown is for ESX-C host maintenance, not for additional guest
  OS patching.

Notes:

- Shutdown action was operator-performed/planned outside this thread.
- Any later power-on verification should confirm SSH reachability, domain
  secure channel, and SQL/application service state again after the ESX-C host
  work.

## 2026-05-16 - Twice-Monthly Maintenance Attempt Blocked While VM Offline

Scope:

- Started the next twice-monthly ESX-C maintenance pass.
- Limited this entry to non-mutating reachability checks because the VMs were
  expected to have been shut down for ESX-C host maintenance.
- No VMware, Windows, GPO, firewall, SSH, WinRM, update, reboot, snapshot,
  migration, power, or data changes were made from this thread.

Findings:

- `nc -vz -G 5 192.168.1.8 22` timed out.
- `nc -vz -G 5 192.168.1.8 5985` timed out.
- `LMR` was not reachable yet for guest-level maintenance verification.

Result:

- Twice-monthly guest maintenance for `LMR` could not proceed because the VM
  was still offline or otherwise unreachable during the ESX-C host-maintenance
  window.

Next:

- Re-run the normal `LMR` post-power-on verification after ESX-C host work is
  complete and guest network reachability returns.

## 2026-05-16 - Post-Power-On Verification After ESX-C Host Maintenance

Scope:

- Re-tried the twice-monthly ESX-C maintenance pass after VPN reachability was
  restored and the guest came back online.
- Limited this entry to post-power-on verification and Windows Update
  discovery.
- No VMware, Windows, GPO, firewall, SSH, WinRM, update, reboot, snapshot,
  migration, power, or data changes were made from this thread.

Findings:

- `LMR` responded on SSH again as `lmr\administrateur`.
- Last boot time observed: `2026-05-03 16:55:55`.
- Domain secure channel still tested healthy.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Current observed free space:
  - `C:` about `27.0 GB` free of `119.4 GB`
  - `D:` about `895.8 GB` free of `1024 GB`
- Windows Update COM search from the SSH session failed with `0x80240032`.
- Windows Update operational log still showed background scans finding
  available software updates on 2026-05-16:
  - repeated `found 3 updates`
  - repeated `found 1 updates`
- Reboot indicators were mostly clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=True`
- Recent warnings/errors remained mostly baseline-type noise, especially VMware
  virtual TPM `1803`, `DCOM 10016`, and recurring `AutoEnrollment 64`
  application warnings.

Result:

- `LMR` came back cleanly after ESX-C host maintenance and remained generally
  consistent with its earlier baseline.
- Guest patch installation did not proceed yet in this entry because the
  remote, non-interactive Windows Update enumeration path was not giving a
  trustworthy update list.

## 2026-05-16 - Windows Update Install Started, Servicing Still Running

Scope:

- Started Windows Update installation on `LMR` using a temporary
  `NT AUTHORITY\\SYSTEM` scheduled task after the post-power-on checks.
- No reboot was performed in this entry.
- No VMware, GPO, firewall, SSH, WinRM, snapshot, migration, power, or data
  changes were made.

Findings:

- SYSTEM-side update inventory/logging captured this currently available update
  set:
  - Security update for SQL Server 2019 RTM GDR (`KB5090408`)
  - Windows Malicious Software Removal Tool x64 v5.141 (`KB890830`)
  - 2026-05 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1
    (`KB5088862`)
  - 2026-05 cumulative update for Microsoft server operating system version
    21H2 (`KB5087545`)
- Download phase reported `DownloadResult=2` (succeeded).
- `TrustedInstaller` and `TiWorker` remained active for an extended period
  after the task launch, indicating Windows servicing was still in progress.
- `Get-ScheduledTaskInfo` for `FormatOps-WU-Install-20260516` continued to show
  `LastTaskResult=267009` (`0x41301`, task still running).
- During servicing, Windows Update operational events shifted from repeated
  `found 3 updates` / `found 1 updates` to `found 1 updates` / `found 1
  updates`.
- Reboot indicators during the in-progress state were:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=True`
  - `PendingFileRenameOperations=False`
- `Get-HotFix` did not yet show the May 2026 update KBs at the time of this
  snapshot.

Result:

- Update installation was started successfully on `LMR`, but it had not reached
  a final completed state within this maintenance window snapshot.
- `LMR` should be treated as mid-servicing until a later verification confirms
  task completion or a reboot-finalized post-install state.

## 2026-05-17 - Manual Update Install And Reboot Verified

Scope:

- Operator reported manually completing the pending May 2026 Windows updates
  and reboot on `2026-05-16`.
- Performed read-only verification on `2026-05-17` over SSH.
- No VMware, Windows, GPO, firewall, SSH, WinRM, update, reboot, snapshot,
  migration, power, or data changes were made from this thread.

Findings:

- `LMR` responded on SSH as `lmr\administrateur`.
- Last boot time observed after the operator reboot:
  `2026-05-16 16:22:14` Europe/Luxembourg time.
- Domain secure channel still tested healthy against `\\BDC.format.lu`.
- `Get-HotFix` now shows the May 2026 OS cumulative update `KB5087545`
  installed on `2026-05-16`.
- Windows Update operational log on `2026-05-17` repeatedly reported
  `Windows Update successfully found 0 updates`.
- Reboot indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.

Result:

- `LMR` appears successfully updated and rebooted for the May 2026 cycle.
- The earlier `2026-05-16` "servicing still running" state is now superseded
  by the operator-completed update and the clean post-reboot verification.

## 2026-05-17 - System Cleanup Launched

Scope:

- Launched Windows Disk Cleanup (`cleanmgr`) on `C:` for `LMR`.
- Selected the system-cleanup categories by setting the `VolumeCaches`
  `StateFlags517` entries and running `cleanmgr /d C /sagerun:517`.
- Interpreted "system files cleanup" conservatively by excluding only
  `DownloadsFolder`; the rest of the cleanup categories exposed by `cleanmgr`
  were selected.
- No reboot, VMware, GPO, firewall, SSH, WinRM, update, snapshot, migration,
  power, or data changes were made from this thread.

Blast radius review:

- `cleanmgr.exe` was present at `C:\\Windows\\System32\\cleanmgr.exe`.
- Pre-launch `C:` free space was about `26.7 GB` of about `128.2 GB`.
- `LMR` had no Windows Update or CBS reboot-required flags before launch.

Selected cleanup surface:

- Included all visible `VolumeCaches` categories except `DownloadsFolder`.
- This included categories such as `Update Cleanup`, `Temporary Files`,
  `Windows Defender`, `Recycle Bin`, `Previous Installations`,
  `Temporary Setup Files`, `Windows Upgrade Log Files`, and any other cleanup
  categories currently exposed by `cleanmgr` on this host.

Observed runtime state:

- `cleanmgr`, `DismHost`, `TiWorker`, and `TrustedInstaller` all started and
  remained present during observation.
- The SSH wrapper was interrupted after an extended wait, but the cleanup
  processes continued to run on the host.
- Latest observed `C:` free space during the in-progress state was about
  `26.6 GB`.
- Reboot-required indicators stayed clear during observation:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`

Result:

- Cleanup launch succeeded on `LMR`.
- At the end of this observation window, cleanup still appeared to be
  in progress rather than fully completed.

## 2026-05-31 - End-Of-Month Verification

Scope:

- Performed read-only end-of-month verification for `LMR`.
- Checked reboot state, current update posture, cleanup follow-through, disk
  state, and domain secure-channel health.
- No reboot, VMware, GPO, firewall, SSH, WinRM, update, snapshot, migration,
  power, or data changes were made from this thread.

Findings:

- `LMR` responded on SSH as `lmr\administrateur`.
- Last boot time remained `2026-05-17 10:19:25` Europe/Luxembourg time.
- Domain secure channel still tested healthy against `\\PDC.format.lu`.
- Current free space:
  - `C:` about `30.6 GB` of about `128.2 GB`
  - `D:` about `961.7 GB` of about `1099.5 GB`
- Relative to the pre-cleanup `2026-05-17` snapshot, `C:` free space is up by
  about `3.9 GB`.
- Windows Update operational events on `2026-05-31` repeatedly reported
  `Windows Update successfully found 0 updates`.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True` has returned.
- Current pending rename queue is large (`70` entries) and is mostly composed
  of:
  - `C:\\Config.Msi\\*.rbf`
  - `C:\\WINDOWS\\Temp\\eset.temp\\...`
  - `C:\\Program Files\\TeamViewer\\Update\\update.exe`
  - `C:\\Program Files (x86)\\Microsoft\\EdgeUpdate\\1.3.233.3`
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `cleanmgr.exe` and `DismHost` were no longer present during this check, so
  the earlier cleanup launch no longer appears to be actively running.
- `TiWorker` and `TrustedInstaller` were present at low activity during the
  check, but without any reboot-required flags or available updates.

Result:

- `LMR` is currently reachable, stable, and not offering new Windows updates
  at the end of the month.
- Mid-month cleanup appears to have completed and reclaimed some space.
- A new pending rename queue remains and appears tied to MSI/ESET/TeamViewer/
  EdgeUpdate cleanup rather than the earlier empty-update state alone.

## 2026-05-31 - Rebooted To Clear Pending Rename Queue

Scope:

- Rebooted `LMR` with explicit operator approval to test whether the current
  `PendingFileRenameOperations` queue would clear naturally.
- Performed post-reboot verification for boot time, reboot-required flags,
  pending rename state, and initial domain secure-channel behavior.
- No VMware, GPO, firewall, SSH, WinRM, update, snapshot, migration, power, or
  data changes were made from this thread beyond the approved reboot itself.

Findings:

- Post-reboot boot time observed: `2026-05-31 09:15:41` Europe/Luxembourg
  time.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=False` after reboot; pending count is now `0`.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Immediate post-reboot secure-channel checks still returned:
  - `Status = 1311 0x51f ERROR_NO_LOGON_SERVERS`
- A second check after a short wait still returned the same `ERROR_NO_LOGON_SERVERS`
  result during this turn.

Result:

- The reboot cleared the current `PendingFileRenameOperations` queue on `LMR`.
- `LMR` came back on SSH cleanly, but domain logon/DC reachability still needs
  follow-up because the secure-channel check did not recover during this
  observation window.

## 2026-05-31 - End-Of-Month Windows Update Check

Scope:

- Ran a Windows Update inventory/install pass as `NT AUTHORITY\\SYSTEM` using
  the Windows Update COM API.
- No updates were installed because Windows Update returned no applicable
  software updates.
- No reboot, VMware, GPO, firewall, SSH, WinRM, snapshot, migration, power, or
  data changes were made.

Findings:

- Temporary task `FormatOps-WU-Install-20260531` ran successfully with
  `LastTaskResult=0`.
- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260531-lmr.log`
- Windows Update result:
  - `Count=0`
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`
- Domain secure channel recovered after the earlier post-reboot warning:
  `nltest /sc_query:format.lu` succeeded against `\\BDC.format.lu`.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260531`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260531.ps1`

Result:

- `LMR` had no pending Windows software updates at the time of this pass.
- No reboot is required from this update check.
- The earlier post-reboot `ERROR_NO_LOGON_SERVERS` condition is no longer
  present in this follow-up check.

## 2026-05-31 - Operator Cleanup And Shutdown For ESX-C Host Restart

Scope:

- Operator reported cleaning up disk space on `LMR`.
- Operator reported shutting down `LMR` afterward as part of an ESX-C host
  restart window.
- This entry records the approved maintenance context only.
- No live verification command was run from this thread at the time of this
  documentation entry.

Findings:

- The disk cleanup and shutdown were operator-performed outside this thread.
- The shutdown is for ESX-C host maintenance, not for additional guest Windows
  patching.
- Earlier in this maintenance pass, Windows Update returned `Count=0`,
  `PendingFileRenameOperations=False`, no reboot-required flags, and the domain
  secure channel had recovered successfully.

Next:

- After ESX-C host restart and guest power-on, verify `LMR` SSH reachability,
  domain secure channel, reboot-required state, free space, and SQL/application
  service state if applicable before closing the maintenance cycle.

## 2026-06-14 - Twice-Monthly Maintenance Verification

Scope:

- Performed read-only post-host-restart and twice-monthly maintenance checks.
- Ran a Windows Update inventory/install pass as `NT AUTHORITY\\SYSTEM` using
  the Windows Update COM API.
- No updates were installed because Windows Update returned no applicable
  software updates.
- No reboot, VMware, GPO, firewall, SSH, WinRM, snapshot, migration, power, or
  data changes were made.

Findings:

- `LMR` responded on SSH as `lmr\\administrateur`.
- Last boot time observed: `2026-06-13 22:29:39` Europe/Luxembourg time.
- Domain secure channel tested healthy against `\\BDC.format.lu`.
- Recent hotfixes show June 2026 updates already installed on `2026-06-13`:
  - `KB5094147`
  - `KB5094128`
- Windows Update operational events repeatedly reported
  `Windows Update successfully found 0 updates`.
- SYSTEM-side Windows Update task `FormatOps-WU-Install-20260614` completed
  with `LastTaskResult=0`.
- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260614-lmr.log`
- Windows Update result:
  - `Count=0`
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=True`
- Current pending rename queue contains one EdgeUpdate cleanup entry:
  `C:\\Program Files (x86)\\Microsoft\\EdgeUpdate\\1.3.239.19`.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Current free space:
  - `C:` about `27.5 GB` of about `128.2 GB`
  - `D:` about `961.6 GB` of about `1099.5 GB`

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260614`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task_20260614.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260614.ps1`

Result:

- `LMR` has no pending Windows software updates visible to Windows Update.
- A reboot window is recommended to clear the current EdgeUpdate
  `PendingFileRenameOperations` queue.

## 2026-07-04 - Inspection Round

Scope:

- Performed read-only inspection of `LMR`.
- Checked SSH reachability, boot time, update visibility, reboot flags,
  pending rename state, free space, service state, and domain secure channel.
- No reboot, VMware, GPO, firewall, SSH, WinRM, update, snapshot, migration,
  power, or data changes were made.

Findings:

- `LMR` responded on SSH as `lmr\\administrateur`.
- Last boot time observed: `2026-06-17 21:52:31` Europe/Luxembourg time.
- Domain secure channel tested healthy against `\\BDC.format.lu`.
- Windows Update operational events repeatedly reported
  `Windows Update successfully found 0 updates`.
- Recent hotfixes still show June 2026 updates installed:
  - `KB5094147`
  - `KB5094128`
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True`; current queue is small (`4` string
  entries / `2` rename pairs), related to EdgeUpdate and TeamViewer cleanup:
  - `C:\\Program Files (x86)\\Microsoft\\EdgeUpdate\\1.3.241.13`
  - `C:\\Program Files\\TeamViewer\\Update\\update.exe`
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Current free space:
  - `C:` about `24.8 GB` of about `128.2 GB`
  - `D:` about `961.5 GB` of about `1099.5 GB`

Result:

- `LMR` is reachable, domain-connected, and not showing available Windows
  updates in the inspected Windows Update events.
- No update or reboot action was taken during this inspection.
- The remaining pending rename queue appears tied to EdgeUpdate/TeamViewer
  cleanup and can be cleared in a future reboot window.

## 2026-07-19 - Twice-Monthly Maintenance And July Updates

Scope:

- Performed ESX-C twice-monthly maintenance for `LMR`.
- Ran Windows Update installation as `NT AUTHORITY\\SYSTEM` using the Windows
  Update COM API from temporary scheduled task
  `FormatOps-WU-Install-20260719`.
- No reboot was performed from this thread.
- No VMware, GPO, firewall, SSH, WinRM, snapshot, migration, power, or data
  changes were made.

Pre-update findings:

- `LMR` responded on SSH as `lmr\\administrateur`.
- Last boot before updates was observed as `2026-07-04 21:38:28`
  Europe/Luxembourg time.
- Domain remained `format.lu`; domain role remained member server.
- `sshd` was `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Domain secure channel tested healthy against `\\PDC.format.lu`.
- Current free space before installation:
  - `C:` about `24.8 GB`
  - `D:` about `961.4 GB`
- Windows Update reported four applicable updates:
  - Security Update for SQL Server 2019 RTM GDR (`KB5102336`)
  - Windows Malicious Software Removal Tool x64 v5.143 (`KB890830`)
  - 2026-07 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1
    (`KB5102206`)
  - 2026-07 cumulative update for Microsoft server operating system version
    21H2 for x64-based systems (`KB5099540`)

Update result:

- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260719-lmr.log`
- Download result: `2` (succeeded), `HResult=0`.
- Install result: `2` (succeeded), `RebootRequired=True`, `HResult=0`.
- Per-update results for `KB5102336`, `KB890830`, `KB5102206`, and
  `KB5099540` were all `Result=2`, `HResult=0`.
- Post-servicing hotfix inventory shows July 2026 updates installed on
  `2026-07-19`:
  - `KB5099540`
  - `KB5101010`
  - `KB5120210`

Post-checks:

- `LMR` remained reachable over SSH after installation.
- Windows Update search returned `Count=0`.
- Reboot-required indicators remain set because `LMR` has not rebooted since
  the update install:
  - `WindowsUpdate\\Auto Update\\RebootRequired=True`
  - `Component Based Servicing\\RebootPending=True`
  - `PendingFileRenameOperations=False`
- Domain secure channel remained healthy against `\\PDC.format.lu`.
- `sshd` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Recent System log review showed two recent warning/error items in the checked
  window: service-control event `7031` and virtual TPM event `1803`; no
  corrective action was taken in this thread.
- Current free space after servicing:
  - `C:` about `19.0 GB` of `119.4 GB`
  - `D:` about `895.3 GB` of `1024 GB`

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260719`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task_20260719.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260719.ps1`

Result:

- July Windows updates installed successfully and Windows Update now reports no
  applicable software updates.
- `LMR` still needs an explicit reboot window to complete the July update
  cycle and clear Windows Update/CBS reboot-required state.
- After reboot, verify SSH reachability, domain secure channel, SQL/application
  service state if applicable, event logs, disk state, and reboot-required
  indicators.

## 2026-07-19 - Post-Maintenance Clean Follow-Up

Scope:

- Rechecked `LMR` after the July maintenance round had time to settle.
- Performed discovery-only checks for update visibility, reboot-required
  indicators, pending rename state, SSH/WinRM service state, and domain secure
  channel.
- No reboot, VMware, GPO, firewall, SSH, WinRM, update, snapshot, migration,
  power, or data changes were made.

Findings:

- `LMR` responded on SSH.
- Current boot time observed: `2026-07-19 11:16:11` Europe/Luxembourg time.
- Windows Update search returned `Count=0`.
- Reboot-required indicators are now clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`
- `sshd` was `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Domain secure channel tested healthy:
  - `Test-ComputerSecureChannel -Server PDC.format.lu=True`
  - `nltest /sc_query:format.lu` returned `NERR_Success` against
    `\\PDC.format.lu`

Result:

- `LMR` is clean from the checked Windows Update, reboot-required,
  pending-rename, SSH service, and domain secure-channel perspective.
- The earlier July update reboot-required state is now cleared.

## 2026-08-04 - Maintenance Attempt Blocked By Network Reachability

Scope:

- Started a new ESX-C maintenance pass for `LMR`.
- Limited the pass to repository review and non-mutating network reachability
  checks because the guest was not reachable.
- No VMware, Windows, GPO, firewall, SSH, WinRM, update, reboot, snapshot,
  migration, power, or data changes were made.

Findings:

- `nc` to `192.168.1.8:22` failed with connection refused.
- `nc` to `192.168.1.8:5985` failed with connection refused.
- SSH via `win-lmr` failed with connection refused on port `22`.
- ICMP returned `Communication prohibited by filter` from `10.128.128.128`,
  then timed out.

Result:

- Guest-level maintenance could not proceed because network reachability to
  `LMR` is blocked or the required tunnel/filter path is not open.

Next:

- Re-run discovery after the VPN/tunnel/firewall path to the ESX-C guest
  subnet is confirmed open.

## 2026-08-04 - Maintenance Retry And Pre-Change Inspection

Scope:

- Retried the ESX-C maintenance pass after the VPN/tunnel path was restored.
- Performed discovery-only checks for identity, role/domain state, Windows
  Update, reboot state, disks, SSH/WinRM, firewall scope, event health, SQL
  service state, DNS, time, Netlogon, AD port reachability, and domain secure
  channel.
- No update, reboot, VMware, domain, GPO, firewall, SSH, WinRM, snapshot,
  migration, power, or data change was made.

Findings:

- Local `win-lmr` and domain `winad-lmr` SSH aliases are reachable.
- Hostname is `LMR`, IP is `192.168.1.8/24`, and the VM remains a `format.lu`
  member server.
- Last boot remains `2026-07-19 11:16:11` Europe/Luxembourg time.
- Windows Update search returned `Count=0`.
- Windows Update and CBS reboot-required indicators are clear.
- `PendingFileRenameOperations=True`; the queue contains six strings, with
  non-empty items categorized as EdgeUpdate and TeamViewer cleanup.
- Free space is about `25.1 GB` on `C:` and `895.2 GB` on `D:`.
- `sshd` is `Running`/`Automatic`. `WinRM` remains `Stopped`/`Disabled`.
- Existing SSH port `22` and WinRM port `5985` rules are scoped to trusted
  sources `192.168.1.73` and `192.168.113.2`; no firewall change was made.
- The `IMOSSQL2019` SQL Server service and full-text launcher are running; SQL
  Agent remains stopped/disabled.
- DNS servers remain PDC (`192.168.1.5`) and BDC (`192.168.1.4`). Netlogon,
  DNS Client, and Windows Time are `Running`/`Automatic`, and time is
  synchronized to `PDC.format.lu`.
- PDC AD ports `88`, `135`, `389`, `445`, `464`, and `3268` are reachable and
  DC locator successfully finds PDC.
- The machine secure channel is not healthy: both
  `Test-ComputerSecureChannel -Server PDC.format.lu` and
  `nltest /sc_query:format.lu` failed, with the latter reporting
  `ERROR_NO_LOGON_SERVERS`. Domain-admin SSH still authenticates successfully.
- A follow-up `nltest /sc_query:format.lu` run as local SYSTEM through temporary
  task `FormatOps-SecureChannel-Check-20260804` returned the same
  `ERROR_NO_LOGON_SERVERS`, confirming this is not limited to the SSH logon
  context. The temporary task and output file were removed afterward.
- Seven-day System warning/error groups were mainly virtual TPM `1803`, plus
  DCOM `10016` and one Windows Installer service restart event `7031`.

Blast radius before any repair:

- A secure-channel reset would change LMR's member-computer trust state against
  the domain and could affect domain authentication, the IMOS application, and
  SQL-related access using domain identities. No reset, Netlogon restart,
  domain rejoin, or GPO action was attempted during this inspection.

Result:

- No applicable Windows updates are currently visible and no Windows Update or
  CBS reboot is pending.
- LMR and its checked SQL service are reachable, and AD network prerequisites
  are healthy, but the machine secure channel requires a separate approved
  remediation or an approved reboot/recheck window before this round can be
  called fully clean.

## 2026-08-04 - Planned Guest Shutdown For ESX-C Host Maintenance

Scope:

- Shut down `LMR` at the user's request for physical ESX-C host maintenance.
- No VMware power operation, forced application termination, domain/GPO,
  firewall, SSH, WinRM, update, snapshot, migration, or data change was made.

Action and result:

- Direct shutdown from the SSH token was rejected and did not change guest
  state.
- Submitted an orderly Windows guest shutdown as local SYSTEM with planned
  hardware-maintenance reason code `p:1:1` through temporary scheduled task
  `FormatOps-Shutdown-20260804-LMR`.
- The task action was configured to remove itself after submitting the shutdown
  request.
- SSH port `22` stopped responding after the shutdown request. This confirms
  guest network services are offline; hypervisor power state was not queried
  from this thread.

Post-start checks:

- After ESX-C host maintenance, verify SSH reachability, boot time, Windows
  Update and reboot flags, pending rename state, domain secure channel, time,
  disks, IMOS/SQL services, events, and absence of the temporary shutdown task.

## 2026-08-23 - Twice-Monthly Maintenance Pre-Install State

Scope:

- Started a new ESX-C maintenance round and completed discovery before Windows
  servicing.
- No reboot, VMware, domain/GPO, firewall, SSH, WinRM, snapshot, migration,
  power, or data change was made during discovery.

Findings:

- LMR is reachable over local SSH and booted after host maintenance at
  `2026-08-04 20:43:23` Europe/Luxembourg time.
- The `format.lu` secure channel has recovered: PowerShell returned `True`
  and `nltest` returned `NERR_Success` against PDC.
- `sshd`, `Netlogon`, and `W32Time` are `Running`/`Automatic`;
  WinRM remains `Stopped`/`Disabled`.
- IMOS SQL Server and its full-text launcher are running; SQL Agent remains
  stopped/disabled.
- Windows Update and CBS reboot flags are clear.
- `PendingFileRenameOperations=True` with 26 strings, mainly EdgeUpdate
  cleanup.
- Free space is about `25.0 GB` on `C:` and `894.9 GB` on `D:`.
- Three applicable updates are visible: `KB890830`, `KB5121650`, and
  `KB5120242`.
- Removed the confirmed stale August shutdown task and May update task; no
  FormatOps scheduled tasks remain.

Blast radius:

- Installation can restart Windows, IMOS, or SQL-related services and is
  expected to require a guest reboot, temporarily interrupting LMR application
  and database access. No domain trust, GPO, firewall, SSH, WinRM, or SQL
  configuration change is in scope.

## 2026-08-23 - August Updates Installed And Verified

Action:

- Installed the three discovered updates as local SYSTEM using temporary task
  `FormatOps-WU-Install-20260823` and the Windows Update COM API.
- Performed one planned update reboot with reason code `p:2:17`.
- No VMware, domain trust, GPO, firewall, SSH, WinRM, SQL, snapshot, migration,
  power, or data configuration change was made.

Install result:

- Log retained on the guest at
  `C:\ProgramData\FormatOps\Logs\windows-update-20260823-lmr.log`.
- Download and install result codes were `2` (succeeded).
- `KB890830`, `KB5121650`, and `KB5120242` each returned `Result=2`,
  `HResult=0`; Windows reported `RebootRequired=True`.
- Servicing completed at `2026-08-23 15:52:31`.

Post-checks:

- New boot time is `2026-08-23 16:25:47` Europe/Luxembourg time.
- Windows Update returned `Count=0`; Windows Update and CBS reboot flags are
  clear.
- `PendingFileRenameOperations=False`.
- Free space is about `22.1 GB` on `C:` and `894.9 GB` on `D:`.
- `sshd`, `Netlogon`, and `W32Time` are `Running`/`Automatic`;
  WinRM remains `Stopped`/`Disabled`.
- IMOS SQL Server and its full-text launcher are running; SQL Agent remains
  stopped/disabled.
- The secure channel and `nltest` temporarily reported
  `ERROR_NO_LOGON_SERVERS` after reboot, then recovered naturally against
  PDC without a trust reset or Netlogon restart.
- Local `win-lmr` and domain `winad-lmr` SSH aliases both work after the
  recovery window.
- Post-boot event groups were time-service, DCOM, Kerberos, and virtual-TPM
  events in the inspected window; no corrective change was made.
- Temporary installer/reboot tasks and the temporary installer script were
  removed; the audit log remains.

Result:

- August updates are installed and Windows Update is clean.
- LMR is healthy from the checked update, reboot, rename, service, disk, SQL,
  secure-channel, and SSH-access perspectives.

## 2026-09-05 - Twice-Monthly Maintenance Pre-Reboot State

Scope:

- Started the September ESX-C maintenance round with read-only discovery.
- No Windows update, reboot, VMware, domain trust, GPO, firewall, SSH, WinRM,
  SQL, snapshot, migration, power, or data configuration change was made
  during discovery.

Findings:

- Local `win-lmr` and domain `winad-lmr` aliases are reachable and map to
  `192.168.1.8`; the respective identities are local and
  `format\\Administrateur`.
- LMR remains a `format.lu` member server. Its secure channel is healthy, and
  DC locator finds PDC.
- `sshd`, `Netlogon`, and `W32Time` are `Running`/`Automatic`; WinRM remains
  `Stopped`/`Disabled`.
- `sshd_config` allows local administrators and `format\\sshadmins`. The
  enabled SSH and WinRM firewall rules remain scoped to `192.168.1.73` and
  `192.168.113.2`.
- The `IMOSSQL2019` SQL service is `Running`/`Automatic`; SQL Browser,
  telemetry, and SQL Writer are also running. SQL Agent remains intentionally
  `Stopped`/`Disabled`.
- Windows Update search returned `Count=0`; Windows Update and CBS reboot
  flags are clear.
- `PendingFileRenameOperations=True` with 29 non-empty delete operations,
  currently from ESET, TeamViewer, EdgeUpdate, and Windows Installer temporary
  cleanup.
- Current boot time is `2026-08-23 21:58:28` Europe/Luxembourg time.
- `C:` has about `24.0 GB` free of `119.4 GB`; `D:` has about `894.8 GB` free
  of `1024.0 GB`. Both report healthy.
- No temporary `FormatOps-*` scheduled task remains.
- Recent grouped System warnings/errors were mainly virtual-TPM, time-service,
  DCOM, and Kerberos events; no current SQL, secure-channel, or core-service
  failure was found.

Blast radius:

- The approved reboot will temporarily interrupt the IMOS application and its
  SQL database access. No SQL, domain trust, GPO, firewall, SSH, or WinRM
  configuration change is in scope.

Planned action:

- Reboot LMR after Kuhnle has recovered to process the pending cleanup queue.
  Recheck updates, reboot flags, rename state, SQL and core services, secure
  channel, both SSH aliases, events, and disk health before proceeding to BDC.

## 2026-09-05 - Reboot Deferred After Kuhnle Domain-Access Delay

Result:

- LMR was not rebooted after Kuhnle's domain user lookup and domain-admin SSH
  failed to recover within the observation window.
- LMR remains online with zero applicable Windows updates, healthy disks, a
  healthy secure channel, working local/domain SSH aliases, and the checked
  IMOS SQL services running.
- Its 29 pending application-cleanup delete operations remain queued for a
  later approved reboot window. No configuration or workload change was made.

## 2026-09-05 - System Files Cleanup Pre-State

Authorization and scope:

- The user requested Windows Disk Cleanup with system files on all three ESX-C
  VMs.
- Use the established `cleanmgr` SYSTEM profile on `C:` only. Select all 27
  cleanup categories exposed by this VM except `DownloadsFolder`; no ad hoc
  file deletion, non-system volume cleanup, SQL/application-data deletion, or
  configuration change is in scope.
- The selected surface includes Windows Update Cleanup, previous installations,
  Windows ESD installation files, device-driver packages, discarded upgrade
  files, temporary/setup/error-reporting files, caches, Defender cleanup, and
  Recycle Bin. This can remove rollback resources exposed by Windows Disk
  Cleanup.

Pre-state and blast radius:

- `C:` has about `23.95 GiB` free of `119.40 GiB` and reports healthy.
- Windows Update and CBS reboot flags are clear. TiWorker and TrustedInstaller
  were active after the discovery scan, so cleanup must wait until they exit.
- The `IMOSSQL2019` SQL service, `sshd`, Netlogon, and Windows Time are
  `Running`/`Automatic`.
- Cleanup can increase CPU and disk activity and invoke DISM, TiWorker, or
  TrustedInstaller for an extended period. SQL data is out of scope, but LMR
  application performance may be reduced while the system disk is busy. No
  reboot is planned.

## 2026-09-05 - Cleanup Launch Deferred After VPN Route Loss

- LMR cleanup was not launched. The administration route to all ESX-C guests
  fell back to Wi-Fi while Kuhnle cleanup was being monitored.
- Restore and verify the VPN route, then confirm SQL, update, reboot, disk, and
  servicing state again before creating any LMR cleanup profile or task.

## 2026-09-05 - System Files Cleanup Launched; Verification Interrupted

- After the VPN returned, confirmed no active servicing worker or prior cleanup
  task, then created cleanup profile `905` with all 27 discovered categories
  except `DownloadsFolder`.
- Started `cleanmgr /d C /sagerun:905` as local SYSTEM through scheduled task
  `FormatOps-CleanMgr-20260905-LMR`. Free space at launch was about
  `23.11 GiB`.
- One expected cleanup chain remained active during observation. The
  `IMOSSQL2019` SQL service stayed running and free space remained stable; no
  duplicate task was created and no process was terminated.
- The VPN became unreachable again while cleanup was running. Completion,
  reclaimed space, profile/task removal, reboot flags, SQL health, and final
  domain/SSH checks remain pending verification.


## 2026-09-13 - Maintenance Discovery And Patch Scope

- Both configured SSH aliases work. Last observed boot: 2026-09-05 18:28:48 local time.
- C: free space 21.64 GiB; fixed volumes report Healthy. Windows Update/CBS reboot markers are clear.
- Pending rename queue has 8 non-empty strings, including security-driver backup/temporary files and MSI/Windows temporary cleanup. No manual queue or file deletion is planned.
- IMOSSQL2019, its full-text launcher, and MySQL_CSF2_Master are running. SQL Agent is Stopped/Disabled. Domain trust, SID lookup, and both SSH aliases pass.
- Update scan succeeded and offers: KB890830, KB5126149, KB5122882, SQL Server KB5122773.
- Recent warning/error summaries retain previously observed categories; no full application transaction or backup restore was tested. Current backup success and hypervisor job state are not independently verified in this guest-only pass.
- September 5 cleanup task is Ready with LastTaskResult 267014 (0x41306, terminated). No cleanmgr/DismHost remains. Cleanup success and reclaimed bytes cannot be established from this result.
- Correction to prior cleanup scope: Microsoft documents that /sagerun enumerates all drives and ignores /d. The earlier C:-only assertion was incorrect; no per-drive deletion audit is available. See https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/cleanmgr.
- Retire only the stopped FormatOps-CleanMgr-20260905 task for this VM and its StateFlags0905 profile properties. Do not restart broad Disk Cleanup during this patch round.
- SQL patching may restart IMOSSQL2019; a reboot interrupts IMOS, MySQL, and other LMR workloads. Wait for existing servicing workers to exit before starting one monitored SYSTEM installer. Keep unrelated AD, GPO, firewall, SSH, WinRM, and application configuration unchanged.

## 2026-09-13 - Four Updates Installed; Reboot Deferred

- Started one SYSTEM installer at 12:23:18 local time, after confirming native servicing was idle. This overlapped Kuhnle's installer, but no simultaneous guest reboot was scheduled.
- Installer completed at 12:41:30: KB890830, SQL Server 2019 GDR KB5122773, .NET KB5126149, and OS KB5122882 each returned ResultCode 2 / HResult 0. Aggregate result was 2 / 0, RebootRequired True; scheduled task ended Ready / result 0.
- Reboot is held because Kuhnle lost domain authentication after its reboot. LMR remains on its September 5 boot. At 12:42, Windows Update and CBS reboot markers are set and the rename queue contains nine non-empty strings. Do not reinstall updates or manually clear these markers before the planned reboot.
- MSSQL$IMOSSQL2019, MySQL_CSF2_Master, Netlogon, sshd, and Windows Time are Running/Automatic. Both SSH aliases, secure-channel validation, and domain-account lookup pass. WinRM remains Stopped/Disabled, unchanged.
- C: has 17.72 GiB free and D: 894.75 GiB; both report Healthy. No Application warning/error events were returned for this maintenance window. These are service-level checks, not application transaction or database integrity tests.
- Removed the stopped September 5 cleanup task and all 27 StateFlags0905 properties; verification finds zero remaining profile flags. No new broad Disk Cleanup was launched.
- Removed this round's completed installer task and transferred script; its audit log remains under C:\ProgramData\FormatOps\Logs. Native servicing workers were not interrupted.
- Pending: controlled reboot after the Kuhnle recovery gate is resolved, then confirm a new boot, SQL/MySQL services, both SSH paths, domain trust, reboot markers, disk state, event summaries, and a fresh successful update scan. Until then, patch finalization and post-reboot health are unverified.

## 2026-09-13 - Read-Only NTLM Event Review

- Latest local credential-validation records correlate with this audit's public-key SSH sessions and do not establish application use of network NTLM. Latest retained incoming blocked event is 4002 at 10:30:39, with local caller LMR$/PID 4; no remote user/source is identified.
- No policy/logging changes or reboot were performed. See the [sanitized activity review](../../kerberos-ntlm-gpo-audit-2026-09-13.md#latest-ntlm-event-inspection) for evidence and retention limits.

## 2026-10-10 - Routine Inspection; Expired Certificate Follow-Up

Scope and access:

- Discovery over VPN utun6 through 192.168.113.1 confirms LMR at 192.168.1.8,
  still a production format.lu member. Both SSH aliases work; local access
  authenticates as LMR\Administrateur. Domain trust and account lookup pass.
- Last boot is September 26 08:20:29 CEST. The earlier September servicing
  reboot is no longer outstanding in the observed boot/marker state; this
  task did not perform or observe that intervening restart.
- No update installation, reboot, cleanup, certificate deletion/renewal,
  SQL/MySQL change, trust reset, or AD/GPO/firewall/SSH/WinRM change was made.

Verified findings:

- Windows Update scan completed with ResultCode 2 and zero applicable
  non-hidden software updates at 06:36:36. KB5122882 remains installed;
  CBS and Windows Update reboot markers are clear.
- Six non-empty pending-rename strings remain: five EdgeUpdate and one
  TeamViewer. Queue and files were preserved. No initial servicing/cleanup
  worker or FormatOps task was present; no installer was launched.
- C: has 19.61 GiB free of 119.40 GiB; D: has 894.54 GiB free of 1023.99 GiB.
  Fixed volumes report Healthy. Monitor C: headroom before future servicing.
- IMOSSQL2019 and MySQL_CSF2_Master are Running/Automatic. SQL full-text
  launcher is Running/Manual; SQL Agent remains Stopped/Disabled. Netlogon,
  SSH, and Windows Time are Running/Automatic. All 11 sampled VSS writers
  report Stable/No error; database integrity/transactions were not tested.
- Time source BDC.format.lu, leap indicator 0, last successful sync 06:28:47.
  WinRM is still Stopped/Disabled. Explicit enabled SSH 22/WinRM 5985 rules
  retain 192.168.1.73 and 192.168.113.2. RPC endpoint discovery authentication
  remains 1 and incoming NTLM restriction remains 2; no full GPO audit repeated.

Certificate and event findings:

- Seven-day Application query returned 63 certificate auto-enrollment warnings
  (event 64), latest October 10 00:20:53. The warned identities were matched
  in memory to three LocalMachine personal-store certificates, all expired
  February 20, 2026. Thumbprints, certificate material, and subjects are not
  stored in this repository.
- Their purposes include client/server authentication, smart-card logon, KDC
  authentication, and directory-service email replication. Ownership, why
  they remain on this member server, and all consumers are unverified. Do not
  infer they are safe to delete from expiry or template purposes alone.
- The currently bound RDP listener certificate is a different, unexpired
  certificate valid through February 3, 2027. An older expired certificate
  also remains in the Remote Desktop store. No interactive RDP test was made.
- IMOSSQL2019 has no explicit certificate configured in its network registry
  setting; ForceEncryption is 0. This does not establish the certificate or
  encryption negotiated by actual clients and is not authorization to change it.
- One MySQL event 100 on October 7 describes an unresolved client hostname,
  not a demonstrated database-service outage. Client identity is omitted here.
  Other seven-day groups are TPM-WMI 1803 (14) and DCOM 10016 (3).

Outcome:

- No update or Windows servicing restart is required by current checks.
  SQL/MySQL, domain access, SSH, and disks pass, but certificate warnings remain
  unresolved. Investigate certificate ownership/bindings and renewal policy
  before proposing removal or replacement; do not delete them as disk cleanup.
- Application transactions, per-VM restore points, hypervisor job/inventory
  state, and a restore test were not independently verified. The separate
  Veeam October 10 task reports successful recent backup/copy/replication
  payloads with the known email warnings; that does not replace these checks.

## 2026-10-10 - iLO Maintenance Shutdown Deferred

- User requested shutdown of the three ESX-C guests for an iLO update.
  LMR shutdown would interrupt IMOS SQL/MySQL workloads; BDC is planned last.
- At 06:55:00 CEST, LMR still had cleanmgr, DismHost, TiWorker, and
  TrustedInstaller processes, two remote-interactive logon records, and two
  open SMB files. Logon records are not proof of active human sessions; no
  usernames, client details, or file paths were retained.
- SQL/MySQL, SSH, Netlogon, and ESET services were running. CBS/WU reboot flags
  were clear. No FormatOps tasks or established guest connections to Veeam
  were returned; these checks do not establish hypervisor backup-job state.
- No shutdown or forced application termination was attempted. Finish cleanup
  and close active work/open files before retrying. Host SSH was refused, so
  VMware power/inventory state was not verified. No host or iLO change was made.

### 07:00 CEST Shutdown-Readiness Recheck

- At 07:00:23, cleanmgr, DismHost, TiWorker, and TrustedInstaller remained
  present. Each accumulated zero CPU seconds during a five-second sample.
  CBS/DISM logs were last modified around 06:49. This does not establish
  completion, a hang, or a confirmed dialog waiting for input.
- Two SMB files remained open, with two remote-interactive logon records.
  No FormatOps tasks returned; CBS/WU restart flags remained clear.
- Read-only status check only; no shutdown or forced termination was issued.
  Check the interactive cleanup window and close active work before shutdown.

### Operator-Reported Shutdown

- The operator subsequently confirmed shutting down all three ESX-C VMs for
  the planned iLO update. Exact shutdown time, graceful completion, and VMware
  power state were not independently verified. No shutdown command was sent
  from this thread; iLO update completion is not yet established.
- Cleanup completion and closure of the previously observed shared files were
  not independently verified. After startup, check local/domain SSH, domain
  trust, SQL/MySQL services and application availability, boot/shutdown events,
  disks/free space, servicing flags, pending rename state, and security services.
  The existing certificate findings remain unresolved, not cleared by shutdown.

## 2026-10-10 - Post-Start Verification After Operator iLO Maintenance Window

- Operator reported all three guests back online. Read-only checks at
  08:16-08:19 CEST made no power, update-installation, cleanup, service, policy,
  certificate or access changes. No raw logs or certificate hashes retained.
- LMR boot is 07:18:02, Windows build 20348.5622. Event 1074 at 07:02:11 and
  EventLog stop 6006 at 07:02:12 precede EventLog start 6005 at 07:18:16.
  The bounded one-day power-event query returned no 41/6008 unexpected shutdown.
- Local and domain SSH aliases work as their expected local/domain identities.
  Machine secure-channel validation and domain-user SID translation pass.
  IMOS SQL, MySQL_CSF2_Master, Netlogon, SSH, Windows Time, ESET and its agent
  are Running/Auto. Eleven sampled VSS writers are Stable/No error.
- C: and D: are Healthy, with 20.02/119.40 GiB and 894.54/1023.99 GiB
  free/total. Time uses PDC, leap indicator 0, stratum 6, last sync 08:03:16.
  Zero-sized optical volumes were excluded from the data-disk assessment.
- Fresh Windows Update scan at 08:16:58 succeeded, ResultCode 2, with zero
  applicable non-hidden software updates. CBS/WU restart flags and pending
  rename queue are clear, down from six non-empty rename strings before shutdown.
  No checked cleanup/installer processes or FormatOps tasks remained before scan.
  These checks do not measure success of every operator-selected cleanup category.
- Three expired LocalMachine personal-store certificates remain. Three
  auto-enrollment event 64 warnings recur at startup; active RDP certificate
  is still valid through February 3, 2027. No certificates were removed.
- Other since-boot groups: MySQL 100 seven records, including name-resolution
  and deprecation warnings; Time-Service 1/4 five each; TPM-WMI 1801/1803 one
  each; DCOM 10016 and startup Kerberos 9 one each. Database services are
  running, but end-to-end application transactions were not tested.
- RPC endpoint authentication remains 1, incoming NTLM restriction 2. Broad
  sshd rule remains disabled, custom 22/5985 source scopes retain the two
  trusted addresses, and WinRM remains Stopped/Disabled.
- Guest recovery checks pass with known certificate/startup warnings still
  open. ESX-C host SSH was refused; hypervisor jobs/inventory, restore tests,
  and the iLO firmware version/update outcome remain unverified.

## 2026-10-31 - End-Of-Month Maintenance Inspection

Scope, updates and servicing:

- Read-only inspection around 14:36-14:41 CET preserved unrelated repo work.
  No patch installation, reboot, cleanup, service restart, certificate, database,
  policy, firewall or SSH/WinRM change was made.
- LMR remains the production format.lu member at 192.168.1.8. Last boot
  October 17 02:23:52, Windows build 20348.5761. Both SSH aliases work with
  their expected local/domain identities; secure-channel and domain SID lookup pass.
- Fresh Windows Update scan completed 14:37:05, ResultCode 2, zero applicable
  non-hidden software updates. KB5126654, KB5126655 and KB5127687 report
  October 17 installation. CBS/WU reboot flags are false.
- TiWorker/TrustedInstaller were already present before the scan, started at
  14:35:14. A five-second sample showed zero CPU increase for both and no CBS
  log growth. Both were absent by 14:41:07; no competing installer or cleanup
  was launched. No FormatOps tasks were present. Eight non-empty rename strings
  remain (five Edge, three Windows temporary files), not eight operation pairs.
  No registry queue entries were removed and no servicing restart is required.

Workload, disks and certificates:

- IMOS SQL, MySQL_CSF2_Master, SSH, Netlogon, Windows Time, ESET and its
  management agent are Running/Automatic. Eleven VSS writers are Stable/No error.
  Both mounted volumes are Healthy. D: has 894.38/1023.99 GiB free/total.
- C: has 13.32/119.40 GiB free (11.16%), down about 6.70 GiB from October
  10. A shallow root-file check found pagefile.sys at 1.25 GiB; this is not a
  full disk-usage audit or proof of the growth source. Review folder usage and
  a scoped cleanup plan before space becomes critical. No files were deleted
  and no component-store cleanup was run while servicing processes were present.
- Time uses PDC, leap indicator 0, stratum 5, last sync 14:36:42. Fourteen SMB
  files were open at discovery, with no type-10 logon records. Client/user/file
  details were not retained and application transactions were not tested.
- Three expired LocalMachine personal-store certificates remain. The active
  RDP-bound certificate was matched in memory and remains valid to February 3,
  2027 at 19:44:01. No certificate hash, subject, key or certificate was saved
  in the repo; no certificate was removed or renewed.

Events and policy:

- Bounded seven-day warning/error groups: certificate auto-enrollment 64 x63
  (latest October 31 09:24:16), TPM-WMI 1803 x14, DCOM 10016 x5, SQL 17806 x2.
  The two SQL records at October 26 10:07:29/31 report SSPI handshake error
  0x80090302. Client identity, impact and authentication cause were not established;
  healthy current services/domain access do not erase those historical errors.
- RPC endpoint authentication remains 1, incoming NTLM restriction 2; custom
  SSH/WinRM scopes retain 192.168.1.73 and 192.168.113.2. Broad sshd rule stays
  disabled. WinRM remains Stopped/Disabled. No new GPO audit or policy change.

Backup evidence and outcome:

- Supporting Veeam logs show LMR primary Success October 30 23:02:30, NAS4
  copy Success October 31 00:03:07, replication Success October 30 16:06:24.
  Overall primary/copy/replication payloads each completed 10 successful tasks,
  zero failed; mail relay rejection 5.7.54 persists. Primary already had a
  Warning before email, so mail is not proven the only warning source.
- Veeam repository E: has 2323.87 GiB free (8.11%); capacity follow-up belongs
  to its separate thread. No backup files, jobs or retention settings changed.
  Native session/restore-point enumeration was unavailable due to an SSL
  connection failure under installed PowerShell 7; Windows PowerShell did not
  meet the module's version requirement. No trust setting was changed. Log-based
  success is not a restore test or native validation of restore-point usability.
- Routine update/access/service checks pass with no patch or servicing reboot
  required. Prioritize C: usage/cleanup review, then certificate ownership/renewal
  and historical SQL authentication errors. ESX-C host SSH was refused; VMware
  jobs/inventory and iLO firmware outcome remain unverified. Only sanitized
  findings were written to working-tree documentation; no git commit was made.

## 2026-10-31 - Read-Only C-Drive Usage Investigation

Scope and method:

- User requested identifying what consumes LMR disk space. Checked metadata
  around 14:48-14:54 CET over the existing local SSH path. No order documents,
  backup contents or database tables were read. Only selected storage-path
  settings were read from MySQL configuration and SQL registry values;
  credentials and unrelated configuration were excluded.
- Enumerated accessible C: file metadata at below-normal process priority,
  skipping reparse points. Scan completed without reaching its 180-second cap:
  683,879 files, 100 skipped reparse entries and 453 access/metadata failures.
  Permissions were not changed. A focused IMOS scan completed with 200,538
  files, no access errors and no reparse points.
- Sizes below are logical file lengths, not unique allocated clusters.
  Hard links/shared Windows files, compression and inaccessible entries mean
  folder sums need not match volume-used space. No historical per-folder
  baseline exists to prove the source of the 6.70 GiB decline since October 10.

Accessible C: usage:

| Area | Logical GiB | Notes |
| --- | ---: | --- |
| ProgramData | 68.002 | IMOS alone accounts for 65.097 GiB. |
| ProgramData\imos AG\Factory\Imorder | 37.202 | 1,273 order folders; business data, no retention/status inference made. |
| ProgramData\imos AG\Library\DB | 14.384 | Six .bak files 11.339 GiB; two .mdf files 3.042 GiB; two .ldf files about 0.004 GiB. |
| ProgramData\imos AG\Library\ImportExport | 4.465 | Application import/export tree; contents and continued dependencies not reviewed. |
| ProgramData\imos AG\Factory\DELETED | 2.338 | Folder name alone does not establish that contents are disposable. |
| Windows | 24.445 | Includes shared/hard-linked files; component-store analysis below is authoritative for its own area. |
| Program Files | 11.614 | Microsoft SQL Server tree 9.034 GiB, including 5.640 GiB of backup files. |
| Program Files (x86) | 3.487 | Microsoft subtree 3.324 GiB. |
| Users, all profiles | 2.923 | Includes one observed 2.398 GiB .bak; personal/profile names excluded. |
| mysql | 0.238 | Configured datadir C:\mysql\data measures 0.207 GiB. |
| pagefile.sys | 1.250 | Not a cleanup target in this investigation. |

- Table rows mix parent areas and selected children and must not be added
  together. Other IMOS library assets account for the remainder of its 65.097
  GiB; no customer-specific directory names or filenames are recorded.
- Six IMOS backup files were last modified September 23, 2024; January 21,
  May 29 (two), September 21 and October 21, 2026. Sizes range from 0.213
  to 2.639 GiB. Three SQL Server backup-directory files total 5.640 GiB,
  last modified January 22, 2024; March 19 and May 29, 2026. Including the
  observed profile backup gives at least ten .bak files, about 19.377 GiB
  logical. Backup set ownership, contents, recoverability and retention were
  not established; no duplicate-content hashes were calculated and matching
  sizes do not prove duplicate files or equivalent recovery coverage.
- SQL startup settings locate master data/log and ERRORLOG on C:. Its default
  backup directory is also on C:. The DATA directory measures only 0.198 GiB
  .mdf plus 0.044 GiB .ldf; larger database files are in the IMOS library.
  No database was queried, detached, shrunk, stopped or reconfigured.

Windows storage analysis:

- DISM /Online /Cleanup-Image /AnalyzeComponentStore completed successfully;
  no cleanup operation was requested. DISM reports actual component store
  10.01 GB, of which 5.48 GB is shared with Windows and 4.53 GB is backups/
  disabled features; cache/temporary data zero. These are DISM's displayed GB,
  distinct from the GiB logical folder measurements above.
- Last component cleanup October 17 01:25:17; one reclaimable package;
  Cleanup Recommended: Yes. The 4.53 GB category is not a promised reclaim
  amount. No package removal, ResetBase, update-cache purge or Installer-cache
  deletion was performed. Other accessible Windows sizes: Installer 3.118 GiB,
  SoftwareDistribution 0.624 GiB and Logs 0.060 GiB.
- Recycle Bin accessible contents total only 516 bytes across four files.
  Returned shadow-storage record has zero used/allocated bytes. Neither
  explains the large measured usage. No shadow copies were removed.

Outcome and next scope:

- Main consumer is IMOS order/library storage. Best candidates to review for
  archiving are historical SQL .bak files, with a documented retention decision
  and verified recovery coverage before removal from C:. D: has about 894.38
  GiB free in today's earlier inspection, but moving live IMOS folders or
  databases requires an application/dependency plan; no move is authorized
  or performed by this read-only investigation.
- A separate supported Windows component cleanup can be considered after
  servicing is idle; actual savings remain unknown. Never manually delete
  WinSxS/Installer contents or treat active database files as temporary data.
- Final check at 14:54 shows C: still 13.32 GiB free, both SQL and MySQL
  services Running. No reboot, service restart, data deletion, move, backup
  retention change or security/access change occurred. Only aggregate findings
  were written to the repo; no customer identifiers, profile paths or raw logs.

## 2026-10-31 - Approved Historical SQL Backup Archive And Component Cleanup

Approved scope and pre-change state:

- User authorized moving old SQL backups to D: and running Windows component
  cleanup on LMR. Interpret old as last modified before October 1, 2026;
  retain the October 21 IMOS backup on C:. Exact selected source/destination
  paths and verification details will remain in a protected guest-local manifest.
- Preflight at 15:01:40 CET confirms local LMR identity, both volumes Healthy,
  C: 14,304,763,904 bytes free and D: 960,333,205,504 bytes free. SQL/MySQL
  services are Running; no checked servicing/installer/cleanup workers are
  present, CBS/WU restart flags are false, and no .bak files are SMB-open.
- Nine selected .bak files total 17,972,049,408 bytes (16.7378 GiB): five
  historical IMOS backups, three SQL backup-directory files, and one profile
  copy matching a known IMOS backup's name/length. The newer October 21
  2,833,868,288-byte IMOS backup is explicitly excluded.
- Archive to D:\FormatOps\Archives\SQLBackups\2026-10-31 with original
  C: directory structure preserved. Protect the new archive for Administrators
  and SYSTEM; do not change permissions on existing application/profile files.
  Copy with a source read lock, verify source/destination SHA-256 and stable
  metadata, then remove only that exact approved C: source. Keep manifest and
  hashes on the guest, not in git. On verification/lock failure, keep the source.
- Rollback is copying each archived file to its manifest-recorded original
  location with verification, without overwriting any newly created source.
  No live .mdf/.ldf, IMOS order/library assets, MySQL data, SQL backup schedule,
  default backup path or Veeam repository/retention changes are in this scope.
- After archive verification, run supported DISM StartComponentCleanup with
  NoRestart and without ResetBase. This removes eligible superseded components;
  it is not a broad temporary-file or Installer-cache purge. Verify exit result,
  post-analysis, free space, restart markers and database/service health before
  declaring completion. No reboot is included in this step.

Archive result:

- Archive ran 15:04:06-15:10:08 CET. All nine selected files, totalling
  17,972,049,408 bytes (16.7378 GiB logical), were copied with read-sharing
  source handles blocking writers, flushed, and source/destination SHA-256
  compared before the exact original was removed. File dates were preserved.
- Final independent manifest/metadata check at 15:10:37 passed for all nine:
  status MovedVerified, source absent, destination present, lengths correct,
  and recorded hashes matching. The protected archive permits only SYSTEM
  and local Administrators, with inheritance protection enabled. Exact paths
  and hashes remain solely in its guest-local manifest.json.
- The October 21 IMOS .bak remains on C: at 2,833,868,288 bytes. SQL and MySQL
  services are Running. No active database, order data, backup schedule/default
  path, or Veeam content was moved or changed.
- C: free space rose from 14,304,755,712 to 31,514,116,096 bytes (13.32 to
  29.35 GiB), an observed 16.03 GiB increase. D: has 942,361,133,056 bytes
  free (877.64 GiB). Logical file bytes and measured free-space changes are
  distinct; do not promise a byte-for-byte physical gain from logical sizes.
- The helper returned a final-summary Measure-Object error after all moves
  and its completed manifest were saved. Fixed that reporting expression;
  did not repeat the move. Independent validation above establishes the
  archive result despite that reporting-only nonzero exit.
- Component cleanup then started at 15:10:54 using StartComponentCleanup
  with NoRestart and without ResetBase. Its outcome remains pending until
  the process and post-analysis complete.

Component cleanup and final verification:

- DISM StartComponentCleanup completed at 15:18:04, exit 0, with NoRestart
  and without ResetBase. Saved its aggregate result inside the protected
  archive as component-cleanup-result.json. C: free changed from
  31,496,769,536 bytes immediately before cleanup to 35,120,222,208 bytes
  immediately afterward, an observed 3.37 GiB increase during that window.
- Post-cleanup AnalyzeComponentStore succeeded: actual store 7.73 GB,
  shared with Windows 5.45 GB, backups/disabled features 2.28 GB, temporary
  cache zero; last cleanup 15:18:04, zero reclaimable packages, Cleanup
  Recommended No. These are DISM's native displayed GB. No repeat cleanup,
  ResetBase or direct WinSxS/Installer deletion was performed.
- At 15:18:20, C: is Healthy with 35,127,435,264 bytes free (32.715 GiB,
  27.40%); D: Healthy with 942,361,133,056 bytes free (877.64 GiB). Total
  observed C: free-space increase from the archive baseline is about 19.39
  GiB. Small differences between samples reflect ongoing system activity;
  logical archived bytes are not a physical-free-space guarantee.
- All nine manifest entries still pass status/source-absence/destination-size
  and recorded-hash checks. The October 21 IMOS backup remains on C: and
  Library\DB now measures 5.685 GiB. SQL/MySQL, SSH, Netlogon, Windows Time
  and ESET services are Running. All 11 VSS writers are Stable/No error.
  Boot remains October 17 02:23:52; no reboot occurred.
- CBS and WU restart markers remain false. Eight non-empty application rename
  strings remain, unchanged from the initial inspection. No queue was cleared
  manually. Only the two uploaded helper scripts were removed from Windows
  Temp after completion; no scheduled task/service was created. Private
  archive/manifest/result records remain on D:, with no hashes copied to git.

Separate final domain-authentication finding:

- At 15:18:20 secure-channel test returned False, whereas it passed before
  this work. Recheck at 15:18:59 returned False and nltest /sc_query reported
  1311 ERROR_NO_LOGON_SERVERS. At 15:19:16 generic and PDC/BDC-targeted tests
  returned False from both local and domain SSH contexts.
- Domain SID lookup and a fresh winad-lmr login as FORMAT\Administrateur
  still pass. Both controller names resolve to expected addresses. At 15:20:15,
  TCP 88, 135, 389 and 445 to both PDC and BDC are reachable. No new Netlogon
  event was returned in the bounded query since 15:01. This is partial domain
  authentication failure, not evidence of a dead controller or conclusive
  machine-password mismatch. Actual application/domain transactions were not tested.
- No repair, rejoin, machine-password reset, AD/GPO edit, policy refresh,
  service restart or reboot was attempted. The existing RPC/NTLM policy context
  remains relevant, but cause and any relationship to component servicing have
  not been isolated. Keep this as the next separate investigation rather than
  declaring all health checks clear after the successful storage work.
- Archive and component cleanup are complete; no Windows servicing reboot is
  requested. Final 15:20:15 C: reading is 32.72 GiB free. Documentation checks
  passed; unrelated repo changes were preserved and no commit/push was made.

## 2026-10-31 - Operator Shutdown And Maintenance Window Closure

- Operator closed today's maintenance window and reports all servers shut down
  while performing an HPE firmware update on the host. LMR shutdown is
  operator-reported; exact time, graceful completion and VMware power state
  were not independently checked. No further guest shutdown/power-on or host
  firmware action was sent from this thread. Firmware version, completion and
  post-update host health remain unverified.
- Authorized backup archive and component cleanup completed before shutdown.
  Last online C: reading was 32.72 GiB free; nine historical backups and their
  protected manifest remain on D:, with the October 21 backup retained on C:.
  No automatic post-start action or additional cleanup is pending execution.
- First recovery follow-up is the unresolved secure-channel False/1311 result,
  which coexisted with working domain SSH/lookup before shutdown. Verify it
  afresh after startup before proposing any repair. Also check SQL/MySQL,
  local/domain access, boot events, VSS/disks/free space, archive availability,
  CBS/WU and rename markers. Existing certificate warnings remain open.
- User requested commit/push of today's work. Include only the seven ESX-C
  README/log files; keep the private archive manifest, exact backup/profile
  paths and hashes on LMR, and preserve unrelated worktree changes.

## 2026-11-15 - Windows Update And Health Inspection

- VPN route restored after initial pre-authentication timeouts. LMR boot
  November 14 01:25:18 CET, build 20348.5870. KB5131089 and KB5131090 report
  November 14 installation. Scan at 09:24:48 succeeded (ResultCode 2), zero
  applicable non-hidden software updates. CBS/WU flags clear; no checked
  servicing/cleanup processes or FormatOps tasks at preflight. Twenty
  non-empty rename strings include fax/print DLLs; queue left intact.
- SQL/MySQL, SSH, Netlogon, VMware Tools, Windows Time and ESET services run.
  Both disks Online/Healthy. C: 28.91/119.40 GiB free/total; D:
  894.22/1023.99 GiB, both Healthy. Eleven VSS writers Stable/No error.
  Time uses BDC, leap 0, stratum 7, last sync 09:11:06. One SMB file open;
  no type-10 logon record at preflight. No application transaction tested.
- October 31 secure-channel False/1311 is not reproducible: generic and both
  DC-targeted checks now pass and Netlogon returns BDC/status 0. However,
  winad-lmr is denied and domain SID lookup now reports a trust-related
  error, the reverse split from last time. Local win-lmr works. Bounded
  SSH events label the domain attempt invalid user. RPC endpoint
  authentication remains 1, incoming NTLM restriction 2. No trust repair,
  password reset or policy change; keep working local access.
- WinRM Stopped/Disabled; checked custom rules retain the two trusted admin
  sources and broad SSH rule is disabled. No SSH/WinRM/firewall change.
- C: still contains the October 21 IMOS .bak (2,833,868,288 bytes), and the
  two known application backup directories contain no pre-October .bak.
  The October 31 archive folder, manifest and D:\FormatOps parents are
  absent. Read-only D: metadata scan covered 138,182 accessible files with
  no reported access errors and found no matching dated manifest. A rename,
  relocation outside the checked paths, deletion or other cause was not
  established. Confirm custody and check historical LMR backup coverage
  before planning recovery. No files or Veeam settings were changed.
- Fifteen NTFS 134 transaction-resource-manager recovery warnings share
  November 14 01:15:45, before current boot; none returned since that boot.
  Healthy disk status is a separate observation. Other bounded groups include
  auto-enrollment 64 x63, MySQL 100 x15, startup Kerberos 9, Netlogon 5719,
  VSS 13/8193, and TPM-WMI 1803 x14. Three expired personal-store certs
  remain; current RDP certificate expires February 3, 2027 at 19:44:01.
  Planned stop/start recorded; no 41/6008 in the bounded power sample.
- Veeam task logs: primary failed November 14 01:24:33 (last success
  November 13 05:22:36); NAS4 copy failed November 14 01:32:43 (last success
  November 13 09:35:21); replication succeeded November 13 16:12:50.
  Primary failure overlaps the restart window; cause not isolated. No
  restore test or native restore-point coverage validation was done.
- No updates installed, reboot, cleanup, restore, service restart, data or
  configuration change. ESX-C host SSH refused; firmware verification
  remains outside these guest results. Only sanitized summaries retained.

## 2026-11-29 - Maintenance And Update Inspection

- Read-only checks approximately 18:08-18:11 CET using working VPN. Preserved
  November 15 records and unrelated changes. Boot November 15 14:20:49,
  build 20348.5870. Scan at 18:09:07 succeeded, ResultCode 2, zero applicable
  non-hidden software updates; KB5131089/KB5131090 installed November 14.
  CBS/WU flags false; no checked installer processes or FormatOps tasks.
- SQL/MySQL, SSH, Netlogon, time, VMware Tools and ESET services
  Running/Automatic. C: Healthy, 25.77/119.40 GiB free/total (28.91 GiB
  free November 15); D: 894.08/1023.99 GiB. Both disks Online/Healthy.
  Eleven VSS writers Stable/No error. PDC time, leap 0, stratum 5,
  sync 18:01:55. Ten SMB files open; no type-10 logon records sampled.
- Both SSH aliases, domain SID lookup and secure-channel test now pass.
  This supersedes November 15's failed domain access; recovery sequence and
  persistence across another restart are unknown. RPC endpoint auth 1,
  incoming NTLM restriction 2. No trust repair, policy change, GPO refresh,
  password reset or rejoin. WinRM remains Stopped/Disabled; broad SSH rule
  disabled, custom 22/5985 scopes retain the two trusted admin addresses.
- Thirty-five non-empty rename strings: ESET 26, Edge 5, temporary 1,
  TeamViewer 1, other 2. Queue untouched. These are strings, not a count of
  distinct rename pairs; CBS/WU flags remain separate and clear.
- The October 31 archive folder/manifest remain absent at the documented
  D: path. Did not repeat the November 15 full accessible-drive search.
  Original October 21 .bak remains on C:, 2,833,868,288 bytes. A second
  .bak last modified November 16 is present, 2,780,259,840 bytes. This
  current inventory does not prove where the October archive went or
  establish historical restore coverage. No files moved, deleted or restored.
- Three expired personal-store certificates remain; active RDP certificate
  valid through February 3, 2027 at 19:44:01. Seven-day bounded warning/error
  groups: certificate auto-enrollment 64 x63, TPM-WMI 1803 x14, DCOM
  10016 x2, DNS 1014 x1 and MySQL 100 x1. No NTFS 134 recurrence returned.
  No certificate, filesystem, database or security changes performed.
- Veeam logs show primary Success November 28 01:18:51, NAS4 copy Success
  November 28 02:27:42 and replication Success November 27 16:12:23.
  This supersedes November 14 task failures, not proof of historical archive
  inclusion or tested restoration. Repository capacity remains a separate
  Veeam-thread follow-up (9.95% free). No backup job/configuration action.
- Routine update/access/service inspection complete. No Windows install or
  servicing reboot required; no cleanup performed and no data or
  access-policy changes made. ESX-C host SSH refused; firmware and host
  inventory unverified. Application transactions were not tested.

## 2026-12-12 - Maintenance And Update Inspection

- December 12 inspection at 08:40-08:42 CET. Boot December 11 18:45:42,
  build 20348.6019. KB5134643, KB5143584 and KB5137287 report installation
  December 11. Windows Update search succeeded (result 2) at 08:41:04
  with zero applicable non-hidden software updates. CBS/WU flags clear.
  TiWorker/TrustedInstaller present. One non-empty pending rename string,
  with no ESET match. No FormatOps task was found.
- SQL/MySQL, SSH, VMware Tools, time, Netlogon and ESET services are
  running. Both SSH aliases, SID lookup and secure-channel test pass
  after the reboot. WinRM Stopped/Disabled, broad SSH disabled and custom
  scopes retain the two trusted sources. RPC endpoint auth remains 1.
- Disks/volumes Healthy. C: 20.74/119.40 GiB free/total, down from
  25.77 GiB November 29. D: 893.90/1023.99 GiB free/total. Eleven
  VSS writers stable. BDC time leap 0, stratum 6, last sync 08:37:50.
  One SMB file was open. No type-10 logons sampled.
- October archive and manifest remain absent at the documented D: path.
  The October 21 and November 16 IMOS .bak files remain on C: at their
  previously checked sizes. Archive custody and historical recovery
  coverage remain unresolved.
- Three expired personal-store certificates remain. RDP certificate
  expires February 3, 2027 at 19:44:01. Bounded seven-day review returned
  auto-enrollment 64 x69 and MySQL 100 x14, with latest MySQL warning
  December 11 18:45:56. MySQL is currently running. Application
  transactions and restore usability were not tested.
- Veeam primary task Success December 12 05:12:27 and replication
  Success December 11 16:44:01. Last verifiable NAS4 task Success is
  November 28 02:27:42. Later NAS4 coverage is unverified.
- No install, reboot, cleanup, restore, certificate or policy change.

## 2026-12-28 - Post-Restart Verification

- vCenter recorded LMR power-on starting at 19:11:25 CET after the operator's
  restart. The guest summary showed Powered On, VMware Tools running and
  its expected IPv4 address. RDP and SMB ports responded from BDC.
- Both SSH aliases timed out before authentication over the VPN. TCP 22
  also timed out when probed from BDC. Read-only Windows management
  via CIM/DCOM from the BDC SSH session returned access denied.
- Windows Update, SQL/MySQL, local and domain sign-in, service state,
  disk/VSS health, certificates, pending rename state and October SQL
  archive custody remain unverified after this restart. December 12 is
  the prior baseline.
- Veeam SSH timed out during this check. Fresh backup and restore-point
  evidence remains pending. No power, servicing, access or data change made.

### Remote Desktop Recheck And System File Scan

- The saved Windows App connection reached the administrative desktop.
  Over the VPN, both SSH aliases still timed out before authentication.
  The client's 192.168.113.3 address is outside the documented
  192.168.113.2 and 192.168.1.73 SSH allowlist; no rule was changed.
- C: 27.66/119.40 GiB free/total and D: 893.85/1023.99 GiB, both Healthy.
  No Cleanmgr, CBS, Windows Installer or DISM worker was visible at
  preflight.
- Elevated Cleanmgr scanned C: only. Windows Update Cleanup and
  Temporary Setup Files were not listed. Only Delivery Optimization
  Files (320 KB estimated) was left selected. No deletion started;
  D:, SQL backups, drivers, diagnostic data and the Recycle Bin were excluded.
- No reboot or update install. The current update scan, restart markers,
  application checks and backup evidence are not established by this pass.

### 19:38 CET Cleanup Retry

- The operator requested a broader Disk Cleanup pass. The elevated C:
  dialog was still open, but the Remote Desktop app switched to
  another active session before cleanup could be submitted. The domain
  SSH retry timed out from the same VPN address. No deletion started.

### 19:48 CET Cleanup And Post-Check

- Resumed the saved Remote Desktop session. Elevated Cleanmgr ran on C:
  with Delivery Optimization Files, Temporary files, and Thumbnails
  selected (126 MB estimated). D:, SQL backups, user files, the Recycle
  Bin, driver packages and diagnostic data were not targeted.
- By 19:50, Cleanmgr had closed without a visible error. C: went from
  27.66 to 27.68 GiB free (+0.02 GiB net); D: remained 893.85 GiB free
  to the displayed precision. Both volumes reported Healthy/OK.
- IMOS SQL Server, SQL Full-text Filter Daemon Launcher, MySQL, ESET
  and sshd were Running; WinRM was Stopped. This was a service-state
  check, not a database transaction or an SSH sign-in test. No reboot
  or update install.
