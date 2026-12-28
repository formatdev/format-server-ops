# BDC Maintenance Log

## 2026-04-18 - Runbook Created

Scope:

- Created ESX-C starter runbook structure.
- Inspected repository documentation and local SSH alias configuration only.
- No connection to `BDC` was made during this entry.
- No VMware, Windows, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data changes were made.

Findings:

- Repo already had Windows remote-admin guidance in `docs/windows-ssh.md` and `docs/ssh-config.md`.
- Repo already had ESX-D and ESX-E on-prem runbook patterns under `on-prem/`.
- Local SSH config resolves `win-bdc` to `192.168.1.4` as local `Administrateur`.
- Local SSH config resolves `winad-bdc` to `192.168.1.4` as `format\Administrateur`.
- Both aliases use `~/.ssh/windows-admin_ed25519`.
- `BDC` should be treated as likely backup domain controller for `format.lu` until verified.

Next safe checks:

- Verify `win-bdc` with read-only `hostname` and `whoami`.
- Verify `winad-bdc` only after confirming the alias is expected for current domain-admin SSH access.
- Run read-only AD/DC health checks before any change.

## 2026-04-18 - Pre-Update Discovery

Scope:

- Performed read-only preflight before installing Windows updates.
- No reboot, snapshot, migration, power, firewall, SSH, WinRM, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, or data changes were made during discovery.

Findings:

- `win-bdc` and `winad-bdc` both authenticated key-only and returned hostname `BDC`.
- Both aliases landed as `format\administrateur`; `win-bdc` did not prove a separate local break-glass identity during this check.
- OS: Windows Server 2022 Standard, version `10.0.20348`.
- Domain: `format.lu`.
- Domain role: `BackupDomainController`.
- Services: `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were `Running`/`Automatic`.
- `WinRM` was `Stopped`/`Disabled`; no change was made.
- `winrm enumerate winrm/config/listener` failed because WinRM was not running.
- Remote-admin firewall address filters for the expected SSH/WinRM rules were scoped to `192.168.1.73` and `192.168.113.2`.
- `dcdiag /q` reported `KnowsOfRoleHolders`, `Replications`, and `RidManager` failures tied to authentication/bind failures against `PDC`.
- `repadmin /replsummary` showed 0 failures for `PDC` source and `BDC` destination, largest delta about 3 minutes, but also reported operational error `1326` retrieving information from `PDC.format.lu`.
- FSMO roles are all held by `PDC.format.lu`.
- DC locator for `format.lu` returned `BDC.format.lu` with GC, LDAP, KDC, time, writable, and DNS flags.
- Time source was `PDC.format.lu`; last successful sync was on 2026-04-18.
- Disk health reported healthy volumes; `C:` had about 73 GB free of about 96 GB.
- Pending Windows Update inventory showed 3 software updates:
  - Windows Malicious Software Removal Tool x64 v5.140 (`KB890830`)
  - 2026-04 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1 (`KB5084071`)
  - 2026-04 cumulative update for Microsoft server operating system version 21H2 (`KB5082142`)

Blast radius:

- `BDC` is confirmed domain-critical infrastructure.
- Installing OS updates may require a later reboot even though the update search reported `Reboot=False` before installation.
- Do not reboot without an explicit maintenance window because this host provides AD DS, DNS, Kerberos, time, and related domain-controller services.

## 2026-04-18 - Windows Updates Installed, Reboot Pending

Scope:

- Installed pending software updates using the Windows Update COM API from a temporary `NT AUTHORITY\SYSTEM` scheduled task.
- No reboot was performed.
- No VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall, SSH, WinRM, power, snapshot, migration, or data changes were made.
- Temporary scheduled task `FormatOps-WindowsUpdate-NoReboot` was deleted after completion.
- Temporary installer script `C:\ProgramData\FormatOps\Install-WindowsUpdates-NoReboot.ps1` was removed after completion.
- Installer log was left on the server at `C:\ProgramData\FormatOps\Logs\windows-update-20260418-bdc.log`.

Result:

- Updates ran as `NT AUTHORITY\SYSTEM`.
- Download result: `2` (succeeded).
- Install result: `2` (succeeded).
- `RebootRequired=True`.
- Installed successfully with per-update `hresult=0x00000000`:
  - Windows Malicious Software Removal Tool x64 v5.140 (`KB890830`)
  - 2026-04 cumulative update for .NET Framework 3.5, 4.8, and 4.8.1 (`KB5084071`)
  - 2026-04 cumulative update for Microsoft server operating system version 21H2 (`KB5082142`)

Post-checks:

- `BDC` remained reachable over SSH after install.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` remained `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Windows Update search still listed `KB5082142` as pending, consistent with the reboot-required state.
- Registry reboot check: `HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired` exists.
- `repadmin /replsummary` still showed 0 failures for `PDC` source and `BDC` destination, with operational error `1326` retrieving information from `PDC.format.lu`, matching the pre-update credential/bind caveat.

Next:

- Schedule an explicit reboot window for `BDC` before considering the cumulative update complete.
- After reboot, verify AD DS, DNS, DFSR/SYSVOL, time sync, Kerberos/domain logon, and replication.

## 2026-04-18 - Reboot Completed After Updates

Scope:

- Rebooted `BDC` with explicit approval after successful update installation.
- No VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall, SSH, WinRM, snapshot, migration, or data changes were made.

Result:

- Reboot completed successfully.
- Post-reboot boot time: 2026-04-18 22:36:20.
- `BDC` remained reachable over SSH as `format\administrateur`.
- Windows Update pending count after reboot: `0`.
- Registry reboot check after reboot: `False`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- Time sync succeeded from `PDC.format.lu`; last successful sync was 2026-04-18 22:37:07.
- `repadmin /replsummary` showed 0 failures for `PDC` source and `BDC` destination, largest delta about 59 seconds.
- `repadmin /replsummary` still reported operational error `1326` retrieving information from `PDC.format.lu`, matching the pre-existing credential/bind caveat.

Next:

- Re-check `dcdiag /q` from an approved context that can bind to `PDC`.
- Continue tracking the existing `1326` PDC retrieval caveat separately from the update/reboot work.

## 2026-05-03 - Planned Shutdown For ESX-C Host Maintenance

Scope:

- Operator indicated `BDC` would be shut down as part of a coordinated
  three-VM ESX-C host-maintenance window.
- This entry records the approved maintenance context only.
- No live verification command was run from this thread at the time of
  documentation.

Findings:

- `BDC` had already completed its April 2026 Windows update and reboot cycle in
  the earlier entries above.
- The planned shutdown is for ESX-C host maintenance, not for additional guest
  OS patching.

Notes:

- Shutdown action was operator-performed/planned outside this thread.
- Any later power-on verification should confirm domain-controller core
  services, time sync, and replication health again after the ESX-C host work.

## 2026-05-16 - Twice-Monthly Maintenance Attempt Blocked While VM Offline

Scope:

- Started the next twice-monthly ESX-C maintenance pass.
- Limited this entry to non-mutating reachability checks because the VMs were
  expected to have been shut down for ESX-C host maintenance.
- No VMware, Windows, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data
  changes were made from this thread.

Findings:

- `nc -vz -G 5 192.168.1.4 22` timed out.
- `nc -vz -G 5 192.168.1.4 5985` timed out.
- `BDC` was not reachable yet for guest-level maintenance verification.

Result:

- Twice-monthly guest maintenance for `BDC` could not proceed because the VM
  was still offline or otherwise unreachable during the ESX-C host-maintenance
  window.

Next:

- Re-run the normal `BDC` post-power-on verification after ESX-C host work is
  complete and guest network reachability returns.

## 2026-05-16 - Post-Power-On Verification After ESX-C Host Maintenance

Scope:

- Re-tried the twice-monthly ESX-C maintenance pass after VPN reachability was
  restored and the guest came back online.
- Limited this entry to post-power-on verification and Windows Update
  discovery.
- No VMware, Windows, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data
  changes were made from this thread.

Findings:

- `BDC` responded on SSH again as `format\administrateur`.
- Last boot time observed: `2026-05-03 16:55:55`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were running and
  automatic.
- `WinRM` was now `Running`/`Automatic` without a change from this thread.
- `repadmin /replsummary` still showed `0` failures for `PDC` source and `BDC`
  destination, with the same operational error `1326` while retrieving
  information from `PDC.format.lu`.
- Time sync remained healthy from `PDC.format.lu`; last successful sync was
  `2026-05-16 08:37:59`.
- Windows Update COM search from the SSH session failed with `0x80240032`.
- Windows Update operational log still showed background scans finding
  available software updates on 2026-05-16:
  - repeated `found 2 updates`
  - repeated `found 1 updates`
- Reboot indicators were clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`

Result:

- `BDC` came back cleanly after ESX-C host maintenance and domain-controller
  core health looked consistent with the prior baseline.
- Guest patch installation did not proceed yet in this entry because the
  remote, non-interactive Windows Update enumeration path was not giving a
  trustworthy update list.

## 2026-05-16 - Windows Update Install Started, Servicing Still Running

Scope:

- Started Windows Update installation on `BDC` using a temporary
  `NT AUTHORITY\\SYSTEM` scheduled task after the post-power-on checks.
- No reboot was performed in this entry.
- No VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall,
  SSH, WinRM, snapshot, migration, power, or data changes were made.

Findings:

- SYSTEM-side update inventory/logging captured this currently available update
  set:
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
  `found 2 updates` / `found 1 updates` to `found 1 updates` / `found 0
  updates`.
- Reboot indicators during the in-progress state were:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=True`
  - `PendingFileRenameOperations=False`
- `Get-HotFix` did not yet show the May 2026 update KBs at the time of this
  snapshot.

Result:

- Update installation was started successfully on `BDC`, but it had not reached
  a final completed state within this maintenance window snapshot.
- `BDC` should be treated as mid-servicing until a later verification confirms
  task completion or a reboot-finalized post-install state.

## 2026-05-17 - Manual Update Install And Reboot Verified

Scope:

- Operator reported manually completing the pending May 2026 Windows updates
  and reboot on `2026-05-16`.
- Performed read-only verification on `2026-05-17` over SSH.
- No VMware, Windows, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data
  changes were made from this thread.

Findings:

- `BDC` responded on SSH as `format\administrateur`.
- Last boot time observed after the operator reboot:
  `2026-05-16 16:23:16` Europe/Luxembourg time.
- `Get-HotFix` now shows the May 2026 OS cumulative update
  `KB5087545` installed on `2026-05-16`.
- Windows Update operational log on `2026-05-17` repeatedly reported
  `Windows Update successfully found 0 updates`.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True` still remains and should be tracked as a
  follow-up signal separate from Windows Update completion.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic`.
- `WinRM` was `Stopped`/`Disabled` during this verification.
- `repadmin /replsummary` again showed `0` failures for `PDC` source in the
  returned summary view.

Result:

- `BDC` appears successfully updated and rebooted for the May 2026 cycle.
- Windows Update itself is currently clean, with no further available updates
  reported during this verification pass.

## 2026-05-17 - Cleared Stale Pending File Rename Queue

Scope:

- Investigated the lingering `PendingFileRenameOperations=True` state found
  during the post-update verification on `2026-05-17`.
- Backed up the current registry value on `BDC`, then removed only the stale
  `PendingFileRenameOperations` value.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, snapshot, migration, power, or data changes
  were made from this thread.

Blast radius review:

- `Component Based Servicing\\RebootPending=False`
- `WindowsUpdate\\Auto Update\\RebootRequired=False`
- `TrustedInstaller` was stopped/manual at the time of change.
- `BITS` was stopped/manual at the time of change.
- `wuauserv` was running/manual, but Windows Update operational checks already
  showed `0 updates` available.
- The pending rename queue contained only stale fax/print-driver rename pairs
  under `C:\\Windows\\System32\\spool\\drivers\\x64\\3\\...`.
- None of the queued source or destination files still existed.

Action:

- Backed up the original registry payload to:
  `C:\\ProgramData\\FormatOps\\Logs\\pending-file-rename-bdc-20260517-081315.txt`
- Removed the registry value:
  `HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\PendingFileRenameOperations`

Post-checks:

- `PendingFileRenameOperations` no longer exists after the change.
- Reboot-required indicators remained clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `Spooler`, `sshd`, and `W32Time` remained
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.

Result:

- Cleared a stale pending file rename queue on `BDC` without affecting domain
  controller core services.
- The lingering rename flag from the May 2026 patch cycle is now resolved.

## 2026-05-17 - System Cleanup Launched

Scope:

- Launched Windows Disk Cleanup (`cleanmgr`) on `C:` for `BDC`.
- Selected the system-cleanup categories by setting the `VolumeCaches`
  `StateFlags517` entries and running `cleanmgr /d C /sagerun:517`.
- Interpreted "system files cleanup" conservatively by excluding only
  `DownloadsFolder`; the rest of the cleanup categories exposed by `cleanmgr`
  were selected.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, snapshot, migration, power, or data changes
  were made from this thread.

Blast radius review:

- `cleanmgr.exe` was present at `C:\\Windows\\System32\\cleanmgr.exe`.
- Pre-launch `C:` free space was about `70.6 GB` of about `96.0 GB`.
- `BDC` had no Windows Update or CBS reboot-required flags before launch.
- `BDC` is domain-critical infrastructure, so this action was limited to the
  built-in cleanup surface and did not include ad hoc file deletion.

Selected cleanup surface:

- Included all visible `VolumeCaches` categories except `DownloadsFolder`.
- This included categories such as `Update Cleanup`, `Temporary Files`,
  `Windows Defender`, `Recycle Bin`, and any other cleanup categories currently
  exposed by `cleanmgr` on this host.

Observed runtime state:

- `cleanmgr`, `DismHost`, `TiWorker`, and `TrustedInstaller` all started and
  remained present during observation.
- The SSH wrapper was interrupted after an extended wait, but the cleanup
  processes continued to run on the host.
- Latest observed `C:` free space during the in-progress state was about
  `70.6 GB`.
- Reboot-required indicators stayed clear during observation:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`

Result:

- Cleanup launch succeeded on `BDC`.
- At the end of this observation window, cleanup still appeared to be
  in progress rather than fully completed.

## 2026-05-31 - End-Of-Month Verification

Scope:

- Performed read-only end-of-month verification for `BDC`.
- Checked reboot state, current update posture, cleanup follow-through, disk
  state, and core domain-controller services.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, snapshot, migration, power, or data changes
  were made from this thread.

Findings:

- `BDC` responded on SSH as `format\administrateur`.
- Last boot time remained `2026-05-17 10:19:20` Europe/Luxembourg time.
- `C:` free space is now about `72.5 GB` of about `96.0 GB`, which is about
  `1.9 GB` higher than the pre-cleanup snapshot recorded on `2026-05-17`.
- Windows Update operational events on `2026-05-31` repeatedly reported
  `Windows Update successfully found 0 updates`.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True` has returned, but this time the queue is
  not the earlier stale spool-driver pattern.
- Current pending rename queue is much larger (`110` entries) and is mostly
  composed of:
  - `C:\\Config.Msi\\*.rbf`
  - `C:\\Windows\\Temp\\eset.temp\\...`
  - `C:\\Program Files (x86)\\Microsoft\\EdgeUpdate\\1.3.233.3`
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `Spooler`, `sshd`, and `W32Time` remained
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` again showed `0` failures in the returned summary
  view for `PDC` source / `BDC` destination.
- `cleanmgr.exe` and `DismHost` were no longer present during this check, so
  the earlier cleanup launch no longer appears to be actively running.
- `TiWorker` and `TrustedInstaller` were present at low activity during the
  check, but without any reboot-required flags or available updates.

Result:

- `BDC` is currently reachable, stable, and not offering new Windows updates
  at the end of the month.
- Mid-month cleanup appears to have completed and reclaimed some space.
- A new, nontrivial pending rename queue remains and should be handled
  cautiously because it now includes MSI/ESET/EdgeUpdate-related entries rather
  than obviously stale print-driver leftovers.

## 2026-05-31 - Rebooted To Clear Pending Rename Queue

Scope:

- Rebooted `BDC` with explicit operator approval to test whether the current
  `PendingFileRenameOperations` queue would clear naturally.
- Performed post-reboot verification for boot time, reboot-required flags,
  pending rename state, and domain-controller core services.
- No VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall,
  SSH, WinRM, update, snapshot, migration, power, or data changes were made
  from this thread beyond the approved reboot itself.

Findings:

- Post-reboot boot time observed: `2026-05-31 09:15:41` Europe/Luxembourg
  time.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=False` after reboot; pending count is now `0`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic` after reboot.
- `WinRM` came back `Running`/`Automatic`; this thread did not change the
  service configuration directly.
- `repadmin /replsummary` after reboot continued to show `0` failures in the
  returned summary view for `PDC` source / `BDC` destination.

Result:

- The reboot cleared the current `PendingFileRenameOperations` queue on `BDC`.
- `BDC` itself came back cleanly and continued to show healthy core
  domain-controller service state in this post-reboot check.

## 2026-05-31 - End-Of-Month Windows Update Check

Scope:

- Ran a Windows Update inventory/install pass as `NT AUTHORITY\\SYSTEM` using
  the Windows Update COM API.
- No updates were installed because Windows Update returned no applicable
  software updates.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, snapshot, migration, power, or data changes were made.

Findings:

- Temporary task `FormatOps-WU-Install-20260531` ran successfully with
  `LastTaskResult=0`.
- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260531-bdc.log`
- Windows Update result:
  - `Count=0`
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` remained
  `Running`/`Automatic`.
- `WinRM` was `Stopped`/`Disabled` during the cleanup verification; no change
  was made.

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260531`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260531.ps1`

Result:

- `BDC` had no pending Windows software updates at the time of this pass.
- No reboot is required from this update check.

## 2026-05-31 - Operator Cleanup And Shutdown For ESX-C Host Restart

Scope:

- Operator reported cleaning up disk space on `BDC`.
- Operator reported shutting down `BDC` afterward as part of an ESX-C host
  restart window.
- This entry records the approved maintenance context only.
- No live verification command was run from this thread at the time of this
  documentation entry.

Findings:

- The disk cleanup and shutdown were operator-performed outside this thread.
- The shutdown is for ESX-C host maintenance, not for additional guest Windows
  patching.
- Earlier in this maintenance pass, Windows Update returned `Count=0`,
  `PendingFileRenameOperations=False`, and no reboot-required flags.

Next:

- After ESX-C host restart and guest power-on, verify `BDC` SSH reachability,
  AD DS, DNS, DFSR/SYSVOL-related services, time sync, replication summary,
  and reboot-required state before closing the maintenance cycle.

## 2026-06-14 - Twice-Monthly Maintenance Verification

Scope:

- Performed read-only post-host-restart and twice-monthly maintenance checks.
- Ran a Windows Update inventory/install pass as `NT AUTHORITY\\SYSTEM` using
  the Windows Update COM API.
- No updates were installed because Windows Update returned no applicable
  software updates.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, snapshot, migration, power, or data changes were made.

Findings:

- `BDC` responded on SSH as `format\\administrateur`.
- Last boot time observed: `2026-06-13 22:26:22` Europe/Luxembourg time.
- Recent hotfixes show June 2026 updates already installed on `2026-06-13`:
  - `KB5094147`
  - `KB5094128`
- Windows Update operational events repeatedly reported
  `Windows Update successfully found 0 updates`.
- SYSTEM-side Windows Update task `FormatOps-WU-Install-20260614` completed
  with `LastTaskResult=0`.
- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260614-bdc.log`
- Windows Update result:
  - `Count=0`
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=True`
- Current pending rename queue contains print/fax driver rename pairs under
  `C:\\Windows\\System32\\spool\\drivers\\...`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` showed `0` failures in the returned summary view for
  `PDC` source / `BDC` destination.
- Time sync remained healthy from `PDC.format.lu`.
- `C:` free space was about `69.2 GB` of about `96.0 GB`.

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260614`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task_20260614.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260614.ps1`

Result:

- `BDC` has no pending Windows software updates visible to Windows Update.
- `BDC` is healthy from the checked DC-service, replication-summary, and time
  sync perspective.
- A reboot window is recommended to clear the current print/fax-driver
  `PendingFileRenameOperations` queue.

## 2026-07-04 - Inspection Round

Scope:

- Performed read-only inspection of `BDC`.
- Checked SSH reachability, boot time, update visibility, reboot flags,
  pending rename state, free space, domain-controller services, replication
  summary, and time sync.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, snapshot, migration, power, or data changes
  were made.

Findings:

- `BDC` responded on SSH as `format\\administrateur`.
- Last boot time observed: `2026-06-17 21:52:31` Europe/Luxembourg time.
- Windows Update operational events repeatedly reported
  `Windows Update successfully found 0 updates`.
- Recent hotfixes still show June 2026 updates installed:
  - `KB5094147`
  - `KB5094128`
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True`, but the queue is now small (`4` string
  entries / `2` rename pairs) and is EdgeUpdate-related:
  - `C:\\Program Files (x86)\\Microsoft\\EdgeUpdate\\1.3.241.13`
  - `C:\\ProgramData\\Microsoft\\EdgeUpdate\\Log\\MicrosoftEdgeUpdate.log`
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` showed `0` failures in the returned summary view for
  `PDC` source / `BDC` destination.
- Time sync remained healthy from `PDC.format.lu`; last successful sync was
  `2026-07-04 17:42:20`.
- `C:` free space was about `68.0 GB` of about `96.0 GB`.

Result:

- `BDC` is reachable and healthy from the checked DC-service, replication
  summary, time sync, and Windows Update visibility perspective.
- No update or reboot action was taken during this inspection.
- The remaining pending rename queue appears tied to EdgeUpdate cleanup and can
  be cleared in a future reboot window.

## 2026-07-19 - Twice-Monthly Maintenance And July Updates

Scope:

- Performed ESX-C twice-monthly maintenance for `BDC`.
- Ran Windows Update installation as `NT AUTHORITY\\SYSTEM` using the Windows
  Update COM API from temporary scheduled task
  `FormatOps-WU-Install-20260719`.
- No VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO, firewall,
  SSH, WinRM, snapshot, migration, power, or data changes were made.
- No reboot command was issued from this thread; `BDC` rebooted during the
  servicing window after updates were installed.

Pre-update findings:

- `BDC` responded on SSH as `format\\administrateur`.
- Last boot before updates was observed as `2026-07-04 21:38:21`
  Europe/Luxembourg time.
- Domain role remained backup domain controller for `format.lu`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` showed `0` failures in the returned summary view for
  `PDC` source / `BDC` destination.
- `C:` free space was about `68.9 GB`.
- Windows Update reported one applicable update:
  - 2026-07 cumulative update for Microsoft server operating system version
    21H2 for x64-based systems (`KB5099540`)

Update result:

- Installer log was left on the server at:
  `C:\\ProgramData\\FormatOps\\Logs\\windows-update-20260719-bdc.log`
- Download result: `2` (succeeded), `HResult=0`.
- Install result: `2` (succeeded), `RebootRequired=True`, `HResult=0`.
- Per-update result for `KB5099540`: `Result=2`, `HResult=0`.
- Post-servicing hotfix inventory shows July 2026 updates installed on
  `2026-07-19`:
  - `KB5099540`
  - `KB5101010`
  - `KB5120210`

Post-checks:

- Post-update boot time observed: `2026-07-19 10:04:51`
  Europe/Luxembourg time.
- Windows Update search returned `Count=0`.
- Reboot-required indicators were clear after the observed reboot:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
- `PendingFileRenameOperations=True`; current sample entries are print-driver
  rename pairs under `C:\\Windows\\System32\\spool\\drivers\\x64\\3\\...`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` remained
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` showed `0` failures in the returned summary view for
  `PDC` source / `BDC` destination, with largest delta about 2 minutes.
- Time sync remained healthy from `PDC.format.lu`.
- Recent System log review after the update/reboot showed boot-time service,
  Schannel, and time-service errors; no corrective action was taken in this
  thread.
- `C:` free space after servicing was about `60.8 GB` of `89.4 GB`.

Cleanup:

- Removed temporary scheduled task `FormatOps-WU-Install-20260719`.
- Removed temporary scripts:
  - `C:\\ProgramData\\FormatOps\\esxc_wu_task_20260719.ps1`
  - `C:\\ProgramData\\FormatOps\\WU-Install-20260719.ps1`

Result:

- July Windows updates installed successfully and Windows Update now reports no
  applicable software updates.
- `BDC` is reachable and healthy from the checked DC-service, replication
  summary, time sync, and Windows Update visibility perspective.
- Track the remaining print-driver `PendingFileRenameOperations` queue during
  the next reboot window.

## 2026-07-19 - Post-Maintenance Clean Follow-Up

Scope:

- Rechecked `BDC` after the July maintenance round had time to settle.
- Performed discovery-only checks for update visibility, reboot-required
  indicators, pending rename state, domain-controller services, and replication
  summary.
- No reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, snapshot, migration, power, or data changes
  were made.

Findings:

- `BDC` responded on SSH.
- Current boot time observed: `2026-07-19 11:16:04` Europe/Luxembourg time.
- Windows Update search returned `Count=0`.
- Reboot-required indicators are clear:
  - `WindowsUpdate\\Auto Update\\RebootRequired=False`
  - `Component Based Servicing\\RebootPending=False`
  - `PendingFileRenameOperations=False`
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` were
  `Running`/`Automatic`.
- `WinRM` remained `Stopped`/`Disabled`; no change was made.
- `repadmin /replsummary` showed `0` failures in the returned summary view for
  `PDC` source / `BDC` destination, with largest delta about 27 minutes.

Result:

- `BDC` is clean from the checked Windows Update, reboot-required,
  pending-rename, DC-service, and replication-summary perspective.

## 2026-08-04 - Maintenance Attempt Blocked By Network Reachability

Scope:

- Started a new ESX-C maintenance pass for `BDC`.
- Limited the pass to repository review and non-mutating network reachability
  checks because the guest was not reachable.
- No VMware, Windows, AD, DNS, DHCP, time sync, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, update, reboot, snapshot, migration, power, or data
  changes were made.

Findings:

- Local route to `192.168.1.4` used gateway `192.168.200.254`.
- `nc` to `192.168.1.4:22` failed with connection refused.
- `nc` to `192.168.1.4:5985` failed with connection refused.
- SSH via `win-bdc` failed with connection refused on port `22`.
- ICMP returned `Communication prohibited by filter` from `10.128.128.128`,
  then timed out.

Result:

- Guest-level maintenance could not proceed because network reachability to
  `BDC` is blocked or the required tunnel/filter path is not open.

Next:

- Re-run discovery after the VPN/tunnel/firewall path to the ESX-C guest
  subnet is confirmed open.

## 2026-08-04 - Maintenance Retry And Pre-Change Inspection

Scope:

- Retried the ESX-C maintenance pass after the VPN/tunnel path was restored.
- Performed discovery-only checks for identity, Windows Update, reboot state,
  disks, remote-admin services and firewall scope, event health, AD DS/DNS/
  DFSR/Netlogon/time services, SYSVOL/NETLOGON shares, and replication.
- No update, reboot, VMware, AD, DNS, DHCP, time sync, replication, SYSVOL,
  GPO, firewall, SSH, WinRM, snapshot, migration, power, or data change was
  made.

Findings:

- SSH and the expected `winad-bdc` domain-admin alias are reachable; the
  session identity is `format\\administrateur`.
- Hostname is `BDC`, IP is `192.168.1.4/24`, and Windows identifies the VM as
  a domain controller for `format.lu`.
- Last boot remains `2026-07-19 11:16:04` Europe/Luxembourg time.
- Windows Update search returned `Count=0`.
- Windows Update and CBS reboot-required indicators are clear.
- `PendingFileRenameOperations=True`; the current queue has four strings/two
  non-empty items, both categorized as EdgeUpdate cleanup.
- `C:` has about `66.7 GB` free of `89.4 GB`.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` are
  `Running`/`Automatic`.
- `WinRM` remains `Stopped`/`Disabled`; its existing port `5985` rule is scoped
  to `192.168.1.73` and `192.168.113.2`.
- The active OpenSSH port `22` rule currently allows `Any` remote address.
  This is documented as a scope finding only; firewall policy was not changed.
- `SYSVOL` and `NETLOGON` shares are present.
- Time synchronization is healthy from `PDC.format.lu`.
- `repadmin /showrepl BDC` showed successful inbound replication for all five
  naming contexts. `repadmin /replsummary` showed `0/5` failures for PDC to
  BDC, while still reporting the known operational error `1326` when querying
  PDC. Focused `dcdiag` also hit an access-denied bind to PDC; no replication
  change was attempted.
- Seven-day System warning/error groups were limited to DCOM `10016`, one
  Netlogon `5722` for computer `NUC-SST`, and one Windows Installer service
  restart event `7031`.

Result:

- No applicable Windows updates are currently visible and no Windows Update or
  CBS reboot is pending.
- BDC is healthy from the checked service, share, time, and direct inbound
  replication perspectives.
- The EdgeUpdate rename queue can be observed through the next approved reboot
  window. The broad SSH firewall scope and the existing PDC diagnostic bind
  caveat remain documented follow-ups, not changes for this pass.

## 2026-08-04 - Planned Guest Shutdown For ESX-C Host Maintenance

Scope:

- Shut down `BDC` at the user's request for physical ESX-C host maintenance.
- BDC was shut down last, after Kuhnle and LMR were confirmed offline, to keep
  domain-controller services available for as long as possible.
- No VMware power operation, forced application termination, AD, DNS, DHCP,
  replication, SYSVOL, GPO, firewall, SSH, WinRM, update, snapshot, migration,
  or data change was made.

Action and result:

- Submitted an orderly Windows guest shutdown as local SYSTEM with planned
  hardware-maintenance reason code `p:1:1` through temporary scheduled task
  `FormatOps-Shutdown-20260804-BDC`.
- The task action was configured to remove itself after submitting the shutdown
  request.
- SSH port `22` stopped responding after the shutdown request. This confirms
  guest network services are offline; hypervisor power state was not queried
  from this thread.

Post-start checks:

- After ESX-C host maintenance, verify BDC SSH reachability, boot time, DC
  services, SYSVOL/NETLOGON, time synchronization, replication, Windows Update
  and reboot flags, pending rename state, and absence of the temporary shutdown
  task.

## 2026-08-23 - Twice-Monthly Maintenance Pre-Install State

Scope:

- Started a new ESX-C maintenance round and completed discovery before Windows
  servicing.
- No reboot, VMware, AD, DNS, DHCP, replication, SYSVOL, GPO, firewall, SSH,
  WinRM, snapshot, migration, power, or data change was made during discovery.

Findings:

- BDC is reachable over SSH as `format\administrateur` and booted after host
  maintenance at `2026-08-04 20:43:17` Europe/Luxembourg time.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` are
  `Running`/`Automatic`; SYSVOL and NETLOGON shares are present.
- Time is synchronized to `PDC.format.lu`.
- Direct inbound replication is successful for all five naming contexts and
  the summary shows `0/5` failures. The known diagnostic error `1326` while
  retrieving PDC information remains.
- Windows Update and CBS reboot flags are clear.
- `PendingFileRenameOperations=True` with 18 strings, currently including
  EdgeUpdate and security-software cleanup entries.
- `C:` has about `66.6 GB` free of `89.4 GB`.
- Three applicable updates are visible:
  - Windows Malicious Software Removal Tool x64 v5.144 (`KB890830`)
  - August 2026 cumulative .NET update (`KB5121650`)
  - August 2026 cumulative Server 2022 update (`KB5120242`)
- Removed three confirmed stale FormatOps tasks from May/August maintenance;
  no FormatOps scheduled tasks remain.

Blast radius:

- Installation can restart Windows services and is expected to require a guest
  reboot, briefly removing this backup domain controller and its DNS/AD
  services. PDC remains the replication and time source. No AD/GPO/replication
  configuration change is in scope.

## 2026-08-23 - August Updates Installed And Verified

Action:

- Installed the three discovered updates as local SYSTEM using temporary task
  `FormatOps-WU-Install-20260823` and the Windows Update COM API.
- Rebooted BDC last, after the member servers, using planned update reason code
  `p:2:17`. PDC remained available during the reboot.
- No VMware, AD, DNS, DHCP, replication, SYSVOL, GPO, firewall, SSH, WinRM,
  snapshot, migration, power, or data configuration change was made.

Install result:

- Log retained on the guest at
  `C:\ProgramData\FormatOps\Logs\windows-update-20260823-bdc.log`.
- Download and install result codes were `2` (succeeded).
- `KB890830`, `KB5121650`, and `KB5120242` each returned `Result=2`,
  `HResult=0`; Windows reported `RebootRequired=True`.
- BDC remained offline at the network layer for about 13 minutes while Windows
  completed the post-update boot.

Post-checks:

- New boot time is `2026-08-23 16:45:16` Europe/Luxembourg time.
- Windows Update returned `Count=0`; Windows Update and CBS reboot flags are
  clear.
- `DNS`, `DFSR`, `Netlogon`, `NTDS`, `sshd`, and `W32Time` are
  `Running`/`Automatic`; WinRM remains `Stopped`/`Disabled`.
- SYSVOL and NETLOGON shares are present.
- Time is synchronized to PDC.
- Direct inbound replication is successful for all five naming contexts and
  the summary reports `0/5` failures. The known `1326` PDC diagnostic caveat
  remains.
- `C:` has about `63.5 GB` free.
- `PendingFileRenameOperations=True` with 36 non-empty entries, all
  categorized as print-driver cleanup. No second reboot was issued.
- Post-boot event groups were limited to time-service, Schannel, and DCOM
  events in the inspected window; no corrective change was made.
- Temporary installer/reboot tasks and the temporary installer script were
  removed; the audit log remains.

Result:

- August updates are installed and Windows Update is clean.
- BDC is healthy from the checked service, share, time, update, and direct
  replication perspectives.
- Track the print-driver rename queue through the next approved reboot window.

## 2026-09-05 - Twice-Monthly Maintenance Pre-Reboot State

Scope:

- Started the September ESX-C maintenance round with read-only discovery.
- No Windows update, reboot, VMware, AD, DNS, DHCP, replication, SYSVOL, GPO,
  firewall, SSH, WinRM, snapshot, migration, power, or data configuration
  change was made during discovery.

Findings:

- BDC is reachable through both expected SSH aliases as
  `format\\Administrateur`; hostname and address remain `BDC` and
  `192.168.1.4/24`.
- BDC remains a `format.lu` domain controller. `DNS`, `DFSR`, `Netlogon`,
  `NTDS`, `sshd`, and `W32Time` are `Running`/`Automatic`; SYSVOL and
  NETLOGON shares are present.
- Focused `dcdiag` connectivity, advertising, SYSVOL, Netlogon, and service
  tests passed. Time is synchronized to `PDC.format.lu`.
- Replication summary reports `0/5` failures from PDC to BDC, with the known
  operational error `1326` while querying PDC still present.
- Windows Update search returned `Count=0`; Windows Update and CBS reboot
  flags are clear.
- `PendingFileRenameOperations=True` with 28 non-empty delete operations,
  currently from ESET, EdgeUpdate, and Windows Installer temporary cleanup.
- Current boot time is `2026-08-23 21:56:29` Europe/Luxembourg time.
- `C:` has about `66.4 GB` free of `89.4 GB` and reports healthy.
- `WinRM` remains `Stopped`/`Disabled`. The dedicated SSH and WinRM rules are
  scoped to `192.168.1.73` and `192.168.113.2`, but BDC also retains an
  enabled local OpenSSH rule allowing any remote address. No rule was changed.
- The `SSH Admins` group (`sshadmins`) exists with one member, and `sshd_config`
  explicitly allows `format\\sshadmins`.
- No temporary `FormatOps-*` scheduled task remains.
- Recent grouped System warnings/errors were primarily time-service and DCOM
  events. Two Netlogon `5722` events refer to separate workstation trust
  failures; no BDC service or replication failure was observed.

Blast radius:

- The approved reboot will temporarily remove this backup domain controller
  and its DNS/AD services. PDC remains available and is the verified
  replication and time source. No AD, DNS, GPO, replication, firewall, SSH,
  or WinRM configuration change is in scope.

Planned action:

- Reboot BDC last, after Kuhnle and LMR have recovered, to process the pending
  cleanup queue. Recheck updates, reboot flags, rename state, DC services,
  SYSVOL/NETLOGON, time, replication, SSH aliases, events, and disk health.

## 2026-09-05 - Reboot Deferred After Kuhnle Domain-Access Delay

Result:

- BDC was not rebooted because the sequential maintenance run stopped after
  Kuhnle's domain user lookup and domain-admin SSH failed to recover within
  the observation window.
- BDC remains online with zero applicable Windows updates and the verified DC,
  DNS, SYSVOL/NETLOGON, time, and inbound-replication checks healthy.
- Its 28 pending application-cleanup delete operations remain queued for a
  later approved reboot window. No AD, DNS, replication, firewall, SSH, WinRM,
  or other configuration change was made.

## 2026-09-05 - System Files Cleanup Pre-State

Authorization and scope:

- The user requested Windows Disk Cleanup with system files on all three ESX-C
  VMs.
- Use the established `cleanmgr` SYSTEM profile on `C:` only. Select all 27
  cleanup categories exposed by this VM except `DownloadsFolder`; no ad hoc
  file deletion, non-system volume cleanup, AD/DNS/SYSVOL data deletion, or
  configuration change is in scope.
- The selected surface includes Windows Update Cleanup, previous installations,
  Windows ESD installation files, device-driver packages, discarded upgrade
  files, temporary/setup/error-reporting files, caches, Defender cleanup, and
  Recycle Bin. This can remove rollback resources exposed by Windows Disk
  Cleanup.

Pre-state and blast radius:

- `C:` has about `66.39 GiB` free of `89.40 GiB` and reports healthy.
- Windows Update and CBS reboot flags are clear. TiWorker and TrustedInstaller
  were active after the discovery scan, so cleanup must wait until they exit.
- DNS, DFSR, Netlogon, NTDS, `sshd`, and Windows Time are
  `Running`/`Automatic`.
- Cleanup can increase CPU and disk activity and invoke DISM, TiWorker, or
  TrustedInstaller for an extended period. BDC remains domain-critical; no AD,
  DNS, SYSVOL, replication, or GPO content is in scope, and no reboot is
  planned. Run BDC last and stop on any DC-service degradation.

## 2026-09-05 - Cleanup Launch Deferred After VPN Route Loss

- BDC cleanup was not launched. The administration route to all ESX-C guests
  fell back to Wi-Fi while Kuhnle cleanup was being monitored.
- Restore and verify the VPN route, then repeat DC services, SYSVOL/NETLOGON,
  time, replication, update, reboot, disk, and servicing checks before creating
  any BDC cleanup profile or task. BDC remains last in the sequence.

## 2026-09-05 - System Files Cleanup Launched; Verification Interrupted

- After the VPN returned, reconfirmed DNS, DFSR, Netlogon, NTDS, `sshd`, and
  Windows Time running, SYSVOL/NETLOGON present, and replication summary at
  `0/5` failures with the known `1326` query caveat.
- Waited until TiWorker and TrustedInstaller were absent in two consecutive
  checks, then created cleanup profile `905` with all 27 discovered categories
  except `DownloadsFolder`.
- Started `cleanmgr /d C /sagerun:905` as local SYSTEM through scheduled task
  `FormatOps-CleanMgr-20260905-BDC`. Free space at launch was about
  `66.34 GiB`.
- DNS, NTDS, and DFSR remained running during the initial cleanup observation.
  No duplicate task was created and no process was terminated.
- The VPN became unreachable again while cleanup was running. Completion,
  reclaimed space, profile/task removal, reboot flags, DC services, shares,
  time, replication, and final SSH checks remain pending verification.


## 2026-09-13 - Maintenance Discovery And Patch Scope

- Both configured SSH aliases work. Last observed boot: 2026-09-05 18:28:42 local time.
- C: free space 65.86 GiB; fixed volumes report Healthy. Windows Update/CBS reboot markers are clear.
- Pending rename queue has 6 non-empty strings, including security-driver backup/temporary files and MSI/Windows temporary cleanup. No manual queue or file deletion is planned.
- DNS, DFSR, NTDS, Netlogon, SSH, and time services are Running/Automatic. SYSVOL/NETLOGON are present; focused dcdiag tests pass; all five inbound replication contexts succeeded. Time is synchronized to PDC.
- Update scan succeeded and offers: KB890830, KB5126149, KB5122882.
- Recent warning/error summaries retain previously observed categories; no full application transaction or backup restore was tested. Current backup success and hypervisor job state are not independently verified in this guest-only pass.
- September 5 cleanup task is Ready with LastTaskResult 267014 (0x41306, terminated). No cleanmgr/DismHost remains. Cleanup success and reclaimed bytes cannot be established from this result.
- Correction to prior cleanup scope: Microsoft documents that /sagerun enumerates all drives and ignores /d. The earlier C:-only assertion was incorrect; no per-drive deletion audit is available. See https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/cleanmgr.
- Retire only the stopped FormatOps-CleanMgr-20260905 task for this VM and its StateFlags0905 profile properties. Do not restart broad Disk Cleanup during this patch round.
- Reboot BDC last, with PDC available, temporarily reducing AD/DNS redundancy. Verify DC services, shares, time, and replication afterward. Wait for existing servicing workers to exit before starting one monitored SYSTEM installer. Keep unrelated AD, GPO, firewall, SSH, WinRM, and application configuration unchanged.

## 2026-09-13 - Domain Controller Kept Online

- BDC patching and reboot are held after Kuhnle's post-reboot domain authentication regression. The three offered updates remain to be installed; this is not a completed patch round for BDC.
- Repeat checks at approximately 12:35 local time passed Connectivity, Advertising, SysVolCheck, NetLogons, and Services. SYSVOL and NETLOGON are present; all five inbound replication contexts report successful last attempts, including the writable domain context at 12:34:55. Windows Time remains synchronized to PDC.
- Removed the stopped September 5 cleanup task and its 27 StateFlags0905 properties. No new Disk Cleanup, update installer, reboot, or AD/DNS/GPO/replication change was started on BDC.

## 2026-09-13 - Read-Only NTLM Event Review

- Latest sampled successful domain credential validation includes EXCHANGE3 monitoring accounts and non-monitoring accounts from WORKSTATION. Event 4776 does not identify the destination service. Latest incoming blocked events show BDC$ as the local RPC-host process identity, not the remote user's identity.
- No policy/logging changes were made. Personal account names and detailed logs were kept out of the repository. See the [sanitized NTLM activity review](../../kerberos-ntlm-gpo-audit-2026-09-13.md#latest-ntlm-event-inspection) for timestamps, scope, and retention limits.

## 2026-09-13 - Authorized ADMIN NTLM Exception Removal

- User reports the Kyocera copier was corrected for Kerberos on September 11
  after its firmware update, and authorizes removing ADMIN's domain exception.
  The copier change itself has not been independently transaction-tested.
- Removed only `admin.format.lu` from Default Domain Policy on PDC after a
  protected guest-local GPO backup. Other entries and settings, permissions,
  links, and OU placement were preserved. ADMIN's separate incoming-NTLM Allow
  policy is unchanged. No BDC reboot, service restart, or forced refresh.
- At 14:09:47 CEST, BDC reports the updated five-entry policy and computer
  AD/SYSVOL versions 388/388, user 17/17. Core DC/SSH services are running,
  SYSVOL/NETLOGON are present, and no replication failures are reported.
- At 14:12:28, normal background application removed ADMIN from BDC's
  effective exception list. No exact ADMIN match appeared in the inspected
  post-change NTLM Operational events. This short window is not an application
  compatibility guarantee; copier scan and normal ADMIN/RDP access remain to
  be tested by the user.
- Full scope, backup reference, rollback, and PDC verification are tracked in
  the [domain audit change record](../../kerberos-ntlm-gpo-audit-2026-09-13.md#admin-exception-removal).

## 2026-10-10 - Routine Inspection; No Updates Offered

Scope and access:

- Started the ESX-C round with repository status and discovery. Route to
  192.168.1.4 uses VPN interface utun6 through 192.168.113.1. Both expected
  SSH aliases work; `win-bdc` authenticates as FORMAT\Administrateur, so its
  name alone does not establish an independent local break-glass identity.
- BDC remains a Windows Server 2022 format.lu backup domain controller.
  Last boot is September 26 08:18:54 CEST. Inspection began around 06:35 CEST.
- No installer, reboot, cleanup, snapshot, migration, power operation,
  service restart, GPO, AD/DNS/DHCP, time, replication, firewall, SSH, or WinRM
  configuration change was performed.

Verified findings:

- Windows Update scan completed with ResultCode 2 and zero applicable
  non-hidden software updates at 06:36:37. KB5122882 is installed, reported
  September 13. CBS and Windows Update reboot markers are clear. This
  supersedes the September 13 uninstalled-update finding; it does not attribute
  the intervening installation or restart to this task.
- Three non-empty pending-rename strings are categorized as EdgeUpdate cleanup.
  Queue contents were preserved. No installer/cleanup worker or FormatOps task
  was present during initial discovery; no competing worker was launched.
- C: has 66.93 GiB free of 89.40 GiB; the fixed volume reports Healthy.
- DNS, NTDS, DFSR, Netlogon, SSH, and Windows Time are Running/Automatic.
  SYSVOL and NETLOGON shares exist. Focused dcdiag Connectivity, Advertising,
  SysVolCheck, NetLogons, and Services tests pass.
- All five inbound replication contexts report zero failures and successful
  latest attempts. The writable domain partition succeeded at 06:37:24.
  Time source is PDC.format.lu, leap indicator 0, last successful sync 06:31:42.
- Seven-day System/Application warning/error query found three DCOM 10016
  events and no returned Application warning/error records. All 11 sampled
  VSS writers are Stable/No error; this is not a backup or restore test.
- WinRM remains Stopped/Disabled. Its explicit 5985 rule is scoped to
  192.168.1.73 and 192.168.113.2. SSH has both a scoped rule and the enabled
  `sshd-In-TCP` Allow-Any rule; the scoped rule does not remove that broad access.
- EnableAuthEpResolution remains 1 and incoming NTLM restriction remains 2.
  ADMIN remains absent from the effective five-entry domain exception list.
  No full GPO/precedence audit was repeated.

Outcome:

- Update and focused DC-health checks pass; no Windows servicing restart is
  currently requested. Leave the application cleanup queue for a planned
  reboot with PDC available, not manual registry deletion.
- Broad SSH access and disabled WinRM remain separately scoped policy findings.
  Preserve current access until a hardening change has a documented rollback.
- The separate Veeam October 10 maintenance record reports successful recent
  backup/copy/replication payloads with email warnings. Per-VM restore-point
  coverage, a restore test, and hypervisor job/inventory state were not
  independently verified here. Only sanitized findings were written to this log.

## 2026-10-10 - iLO Maintenance Shutdown Deferred

- User requested shutdown of the three ESX-C guests for an iLO update.
  BDC is planned last because it supplies domain authentication, DNS, and
  replication. PDC availability must be rechecked before BDC shutdown; if
  other hosts remain off, this could remove the last available domain controller.
- At 06:55:06 CEST, BDC still had cleanmgr, DismHost, TiWorker, and
  TrustedInstaller processes, plus two remote-interactive logon records.
  These records do not establish two active users. No open SMB files returned.
- DNS, NTDS, DFSR, Netlogon, SSH, and ESET were running. CBS/WU reboot flags
  were clear. No FormatOps tasks or established guest connections to Veeam
  were returned; hypervisor backup-job state was not established.
- Shutdown was deferred pending cleanup completion and closure of active work.
  No shutdown, forced termination, AD/GPO change, host change, or iLO update
  was performed. ESX-C host SSH was refused, preventing power/inventory checks.

### 07:00 CEST Shutdown-Readiness Recheck

- At 07:00:24, cleanmgr, DismHost, TiWorker, and TrustedInstaller remained
  present. Each accumulated zero CPU seconds during a five-second sample;
  CBS.log was last modified at 07:00:04. Process presence alone does not
  prove active servicing, completion, or a hang.
- No open SMB files or FormatOps tasks returned. Two remote-interactive
  logon records remained; CBS/WU restart flags were clear.
- Read-only status check only; no shutdown or forced termination was issued.
  Check the interactive cleanup window before retrying shutdown, with BDC last.

### Operator-Reported Shutdown

- The operator subsequently confirmed shutting down all three ESX-C VMs for
  the planned iLO update. Exact shutdown time, sequence, graceful completion,
  and VMware power state were not independently verified. No shutdown command
  was sent from this thread; iLO update completion is not yet established.
- Cleanup completion and the outcome of queued file operations remain unverified.
  After startup, check SSH, boot/shutdown events, DNS/AD/DFSR, SYSVOL/NETLOGON,
  replication, time, disks, servicing flags, and pending rename state. Establish
  available domain-controller services before relying on member workloads.

## 2026-10-10 - Post-Start Verification After Operator iLO Maintenance Window

- Operator reported all three guests back online. Read-only checks at
  08:16-08:19 CEST used the VPN route through utun6/192.168.113.1. No new
  power, update installation, cleanup, service, policy, or access change was made.
- BDC boot is 07:17:55, Windows build 20348.5622. Event 1074 at 07:01:59 and
  EventLog stop 6006 at 07:02:03 precede EventLog start 6005 at 07:18:08.
  The bounded one-day power-event query returned no 41/6008 unexpected shutdown.
- Both expected SSH aliases work as FORMAT\Administrateur. DNS, NTDS, DFSR,
  Netlogon, Windows Time, SSH, ESET and its management agent are Running/Auto.
  SYSVOL/NETLOGON are present. Focused dcdiag Connectivity, Advertising,
  SysVolCheck, NetLogons and Services tests pass. All five inbound replication
  contexts from PDC have zero failures; last success times span 07:48:17-08:16:38.
- Time source is PDC.format.lu, leap indicator 0, stratum 6, last sync 08:10:46.
  The 11 sampled VSS writers are Stable/No error. C: is Healthy with 67.14 GiB
  free of 89.40 GiB; zero-sized optical volumes were not treated as data disks.
- Fresh Windows Update scan at 08:16:58 succeeded, ResultCode 2, with zero
  applicable non-hidden software updates. CBS/WU restart flags are false and
  no non-empty pending rename strings remain, down from three before shutdown.
  No checked cleanup/installer processes or FormatOps tasks remained before scan.
- Since-boot warning/error groups: Time-Service 1 and 4, five each; DCOM 10016,
  Schannel 36928, and Perflib 1023, one each. Current time and DC role checks
  pass, but the event summary is not an assertion that every warning is resolved.
- WinRM remains Stopped/Disabled. Broad sshd-In-TCP Allow-Any remains enabled
  alongside the trusted-source rule. RPC endpoint authentication remains 1 and
  incoming NTLM restriction 2. These settings were read, not changed.
- Guest recovery is verified. ESX-C host SSH still returns connection refused;
  VMware inventory/jobs and the iLO firmware version/update result were not
  verified. No application/restore transaction was tested and no raw logs saved.

## 2026-10-31 - End-Of-Month Maintenance Inspection

Scope and access:

- Started with git status; ESX-C files were clean and unrelated cloud-host
  changes were preserved. Read-only discovery used VPN utun6 via 192.168.113.1
  around 14:36-14:41 CET. No patch installation, reboot, cleanup, snapshot,
  migration, AD/GPO, firewall, SSH, WinRM or security-agent change was performed.
- BDC remains the format.lu backup domain controller/DNS server at 192.168.1.4.
  Both expected SSH aliases work as FORMAT\Administrateur, not independently
  verified local break-glass accounts. Last boot is October 26 11:14:06;
  Windows build is 20348.5761. Intervening operator maintenance was not observed.

Updates, storage and role checks:

- Windows Update scan completed 14:37:05, ResultCode 2, zero applicable
  non-hidden software updates. KB5126654, KB5126655 and KB5127687 report October
  17 installation. CBS/WU restart flags are false. Two non-empty Edge updater
  rename strings remain; these are strings, not a count of operation pairs.
  No checked servicing/cleanup workers or FormatOps tasks were present.
- C: is Healthy, 63.35 GiB free of 89.40 GiB. Eleven VSS writers are
  Stable/No error. DNS, NTDS, DFSR, Netlogon, SSH, Windows Time, ESET and its
  management agent are Running/Automatic. SYSVOL and NETLOGON are present.
- dcdiag Connectivity, Advertising, SysVolCheck, NetLogons and Services pass.
  All five inbound PDC replication contexts show zero failures, with latest
  successes between 13:59:38 and 14:37:19. Time uses PDC, leap indicator 0,
  stratum 5, last sync 14:24:52.
- Sixteen SMB files were open at discovery, with zero type-10 logon records.
  No users, client details, shared-file paths or customer contents were recorded.

Events and access policy:

- Bounded seven-day queries (up to 200 warning/error/critical records per log)
  returned DCOM 10016 x5, Time-Service 1/4 x5 each, Netlogon 5719 x1 and 5722
  x2, Schannel 36928 x1, SCM 7031 x1; Application Perflib 1023 x1 and Group
  Policy Printers 4098 x6. These are sampled groups, not a full log certification.
- The SCM record identifies OpenSSH termination at October 26 11:13:51,
  before the current boot. Netlogon access-denied records occurred October 24
  21:15:49 and October 26 08:59:16; 5719 occurred October 26 11:32:02. Current
  SSH, domain role and replication pass. Affected identities were not retained
  or remediated; do not reset computer passwords from these historical events.
- WinRM stays Stopped/Disabled. RPC endpoint authentication is 1 and incoming
  NTLM restriction 2. Scoped SSH/WinRM rules retain 192.168.1.73 and
  192.168.113.2, but enabled sshd-In-TCP still allows Any. No policy correction
  was made. The earlier ADMIN exception removal was not re-audited this round.

Backup evidence and outcome:

- Supporting read-only Veeam logs show BDC primary task Success on October 30
  23:02:26, NAS4 copy task Success October 30 23:55:42, and replication task
  Success October 30 16:38:18. Overall primary/copy/replication payloads each
  completed 10 successful tasks, zero failed, followed by SMTP relay rejection
  5.7.54. Primary already reported Warning before email; email is not proven
  the only source of that warning. Existing service logs show stopped jobs;
  only the infrastructure-rescan manager was observed in the process sample.
- Veeam E: has 2323.87 GiB free (8.11%); address repository capacity separately
  in the Veeam thread. No backup contents, retention or job settings were changed.
  Native session/restore-point enumeration was unavailable: Windows PowerShell
  was too old for the installed module, and the retry with installed PowerShell
  7 failed the SSL connection. No certificate trust setting was changed.
- Routine update/DC checks pass; no install or servicing reboot is required.
  Historical events, broad SSH scope and disabled WinRM remain follow-ups.
  ESX-C host SSH refused connection, so host inventory/jobs and iLO firmware
  remain unverified. No restore test was performed. Only sanitized findings saved.

## 2026-10-31 - Operator Shutdown And Maintenance Window Closure

- Operator closed today's maintenance window and reports all servers shut down
  while performing an HPE firmware update on the host. Record BDC as
  operator-reported shut down; exact shutdown time, sequence, graceful completion
  and VMware power state were not independently checked. No additional shutdown
  command, power-on action or host firmware operation was sent from this thread.
- HPE firmware update is operator work in progress. Model/component/version,
  successful completion and post-update host health are not yet verified.
- Today's last online DC/update findings remain historical. After the operator
  confirms startup, verify boot/shutdown events, both expected access paths,
  DNS/NTDS/DFSR/Netlogon, SYSVOL/NETLOGON, time, inbound replication, disks and
  restart/rename markers. No further guest work is underway during host servicing.
- Commit/push scope is the seven ESX-C README/log files only; unrelated
  cloud/ESX-D/ESX-E changes belong to their own maintenance threads.

## 2026-11-15 - Windows Update And Health Inspection

- Initial pre-authentication SSH probes timed out while the Mac used its
  default route. After the existing Format VPN connected, the on-prem route
  through 192.168.113.1/utun4 and authenticated access worked.
- BDC is online, boot November 14 01:24:15 CET, build 20348.5870. KB5131089
  and KB5131090 report November 14 installation. Scan at 09:24:18 succeeded
  (ResultCode 2), zero applicable non-hidden software updates.
- CBS and WU reboot flags are clear; no checked cleanup/servicing workers or
  FormatOps tasks at preflight. Sixteen non-empty pending rename strings
  include fax/print DLLs, not sixteen proven file operations. Queue untouched.
- DNS, NTDS, DFSR, Netlogon, SSH, time, VMware Tools and ESET services run.
  SYSVOL/NETLOGON present; all five focused dcdiag tests pass. Inbound
  replication from PDC: five contexts, zero failures, last successes
  08:54:39-09:24:16. PDC time sync 09:10:22, leap 0, stratum 6. Eleven VSS
  writers Stable/No error; C: Healthy, 63.95 of 89.40 GiB free.
- Both aliases authenticate as the same domain administrator. Broad SSH
  Allow-Any remains enabled; WinRM Stopped/Disabled. RPC endpoint
  authentication 1 and incoming NTLM restriction 2. No policy changes.
- Seven-day bounded logs include shutdown/startup VSS 13/8193, SCM 7031,
  DNS 1014, Netlogon 5719/3096, and one KDC 14 on November 11. Latest
  shutdown events 1074/6006 at November 14 01:23:37/57; no 41/6008 in the
  bounded sample. Role/VSS checks now pass; historical warnings remain.
- Veeam task logs: primary failed November 14 01:23:14 (last success
  November 13 05:23:07); NAS4 copy failed November 14 01:32:43 (last success
  November 13 09:24:37). Replication succeeded November 13 16:53:42.
  Latest primary and copy jobs each 8 successful/2
  failed; overall replication Warning, 10 successful/0 failed. Primary
  failure overlaps the restart window; cause unconfirmed. Veeam repository
  9.67% free; no jobs started, changed or restore-tested.
- No patch, reboot, cleanup, replication, AD/DNS or access change performed.
  ESX-C host SSH refused; firmware/host health not independently verified.
  Prioritize renewed backup coverage and keep sanitized evidence only.

## 2026-11-29 - Maintenance And Update Inspection

- Started with git status; preserved November 15 ESX-C notes and unrelated
  ESX-D/ESX-E/Wazuh changes. VPN route through 192.168.113.1/utun6 works.
  Read-only guest checks approximately 18:08-18:11 CET.
- BDC boot November 15 14:20:43, build 20348.5870. KB5131089 and KB5131090
  report November 14 installation. Scan at 18:09:30 succeeded (ResultCode 2),
  zero applicable non-hidden software updates. No patch or reboot performed.
- CBS/WU flags false. Existing TiWorker/TrustedInstaller started 18:08:33,
  before this preflight. Five-second CPU sample at 18:11:04: zero for both;
  CBS last modified 18:09:31. No competing installer/cleanup launched and
  no FormatOps tasks found. Thirty-four non-empty rename strings: ESET 26,
  Edge 5, Windows temporary/installer 1, other 2. Queue left intact.
- DNS, NTDS, DFSR, Netlogon, SSH, time, VMware Tools and ESET services
  Running/Automatic. SYSVOL/NETLOGON present. Connectivity, Advertising,
  SysVolCheck, NetLogons and Services dcdiag tests pass; five PDC inbound
  replication contexts show zero failures, latest successes 17:51:31-18:09:04.
- C: Healthy, 63.41/89.40 GiB free/total; disk Online/Healthy. Eleven VSS
  writers Stable/No error. Time uses PDC, leap 0, stratum 5, last sync
  17:53:26. Seven-day capped event review returned only DCOM 10016 x2 in
  System and no Application warning/error. This is a bounded summary.
- Both SSH aliases authenticate as FORMAT\Administrateur, not independent
  local recovery accounts. WinRM Stopped/Disabled. RPC endpoint auth 1 and
  incoming NTLM restriction 2; broad SSH Allow-Any still enabled alongside
  the trusted-source rules. No policy, access or time settings changed.
- Veeam logs now show BDC primary Success November 28 01:23:11, NAS4 copy
  Success 02:24:03 and replication Success November 27 16:54:11. These
  supersede November 14 failed-task status, not a restore/recoverability test.
  Repository Healthy, 9.95% free; only infrastructure-rescan manager sampled.
  No job, retention, repository or other-host maintenance action performed.
- ESX-C direct SSH refused connection; host inventory, firmware and VMware
  jobs unverified. No cleanup, reboot, AD/DNS/replication or security change.

## 2026-12-12 - Maintenance And Update Inspection

- December 12 inspection at 08:40 CET. Boot December 11 18:50:12,
  Windows build 20348.6019. KB5134643, KB5143584 and KB5137287 report
  installation December 11. Windows Update search succeeded (result 2)
  at 08:40:38 with zero applicable non-hidden software updates.
- CBS and Windows Update restart flags were clear. TiWorker and
  TrustedInstaller were present at preflight. Eighteen non-empty pending
  rename strings, none matching ESET. No FormatOps task was found.
- Both SSH aliases work as the same domain administrator. AD, DNS, DFSR,
  Netlogon, SSH, VMware Tools and ESET services are running. Connectivity,
  Advertising, SysVolCheck, NetLogons and Services passed. All five inbound
  PDC replication contexts reported zero failures with latest successes
  between 07:50:33 and 08:40:22.
- C: Healthy with 59.92/89.40 GiB free/total. Eleven VSS writers stable.
  PDC time synchronized with leap 0, stratum 5, last sync 08:32:22.
  Twenty-nine SMB files were open and no type-10 sessions were sampled.
  WinRM remains Stopped/Disabled and broad SSH remains enabled alongside
  scoped rules. RPC endpoint authentication remains 1.
- Bounded seven-day review included December 11 shutdown VSS 13/8193
  and SCM 7031/7043, and one December 10 Netlogon 5805. Current DC and
  VSS checks pass.
- Veeam task logs show primary Success December 12 05:12:59 and
  replication Success December 11 17:23:02. Latest verifiable NAS4
  task Success is November 28 02:24:03. Later NAS4 coverage and restore
  usability were not verified.
- No install, reboot, cleanup, replication or configuration change.
  Direct ESX-C SSH refused, leaving firmware and inventory unverified.

## 2026-12-28 - Post-Restart Verification

- vCenter recorded BDC power-on at 19:11:20 CET following the operator's ESX-C
  restart. Windows booted at 19:11:25. Events 1074 and 6006 record the planned
  stop at 18:58:26 and 18:58:29.
- Both SSH aliases authenticate as the same domain administrator. AD, DNS,
  DFSR, Netlogon, SSH, VMware Tools and ESET services were running. All five
  focused DC checks passed. SYSVOL and NETLOGON were present. All five
  inbound replication contexts from PDC reported zero failures, with
  successful replication between 19:12:21 and 19:12:49.
- Build 20348.6019. KB5134643, KB5143584 and KB5137287 were recorded as
  installed December 11. The 19:12:51 Windows Update scan succeeded
  (ResultCode 2) with zero applicable non-hidden software updates.
  TiWorker and TrustedInstaller had exited by 19:14:55. CBS, WU and
  pending-file-rename markers were clear at that recheck.
- C: Healthy with 65.95/89.40 GiB free/total. Twelve VSS writers stable.
  Time source PDC, stratum 5, leap 0, last sync 19:12:17. The bounded
  event review included a shutdown service termination and startup time
  and Schannel events. DC and VSS checks passed after startup.
- WinRM remains Stopped/Disabled. The broad SSH allow rule and the scoped
  rules were present. The ESXi endpoint returned 8.0.3 build 24674464 and
  vCenter recorded exit from maintenance mode. Firmware version was unverified.
- Live backup verification was unavailable during the round because SSH
  to Veeam timed out. No servicing, power, firewall or policy change made.

### 19:20 CET Recheck And System File Cleanup

- Both SSH aliases still work. BDC boot time was unchanged, core domain
  and security services were running, and C: was Healthy with 65.92 GiB
  free. No SMB handles, type-10 sessions, active servicing workers or
  FormatOps tasks appeared at preflight. CBS, WU and rename markers were
  clear. Veeam still timed out before authentication.
- The operator requested Cleanmgr with system files. Use a one-shot SYSTEM
  task and a temporary profile with Update Cleanup, Delivery Optimization
  Files and Temporary Setup Files selected. These categories target
  superseded update components and Windows temporary caches. User data,
  application data and rollback/diagnostic categories are excluded.
  The preset enumerates all drives. BDC has one mounted data volume, C:.
  No restart is part of the task.
- Started `FormatOps-CleanMgr-20261228-BDC` with `/sagerun:1228` at
  19:21:21 CET. At 19:33:05, the task still reported Running (0x41301);
  Cleanmgr, DismHost, TiWorker and TrustedInstaller were still present.
  C: free space was 66.00 GiB versus 65.92 GiB at launch (+79.2 MiB);
  this interim difference does not establish completed cleanup. CBS,
  WU and rename markers were clear at 19:30:49, and the six checked
  domain services were Running. At 19:33, SYSVOL/NETLOGON were present
  and all five inbound replication contexts still reported zero failures.
- Do not launch a duplicate or interrupt Windows servicing. At the next
  check, verify the task exit result, free space and reboot markers.
  Once it has exited and no Cleanmgr remains, remove only this task and
  the three `StateFlags1228` properties added for this run.

### 19:39 CET Cleanup Recheck

- The existing task still reported Running (0x41301) at 19:39:26 CET.
  Process CPU counters were unchanged across checks, and CBS had last
  logged at 19:22:50. The task has a two-hour execution limit. No second
  cleanup was started and no processes were stopped.
- C: stayed Healthy with 66.00 GiB free. CBS, WU and pending-file-rename
  markers stayed clear. Five inbound replication contexts still
  reported zero failures. Cleanup completion and task/profile removal
  remain pending.

### 19:51 CET BDC Status Check

- The original task still reported Running (0x41301) at 19:51:09 CET,
  30 minutes after launch. Cleanmgr and its servicing processes remained
  present with unchanged CPU counters; CBS last wrote at 19:22:50.
  No duplicate or process termination. The two-hour task limit falls
  at about 21:21 CET; check the exit result before removing the preset.
- C: stayed Healthy with 66.01 GiB free, the six checked domain services
  were Running, and inbound replication had zero failures across five
  contexts. CBS, WU and pending-file-rename markers were clear.

### 19:56 CET BDC Cleanup Progress

- At 19:56:47 CET the same task still reported Running (0x41301).
  CBS logged again at 19:54:56 and the TiWorker CPU counter increased
  since 19:51. C: stayed Healthy with 66.26 GiB free, about 344 MiB
  above the launch baseline. The task has not returned a final result.
- At the 19:56 health check all six domain services were Running,
  SYSVOL and NETLOGON were present, and all five inbound replication
  contexts reported zero failures. CBS, WU and pending-file-rename
  markers were clear. No task, service or configuration change.
- At 20:07:51 CET the same task was still Running (0x41301), with the
  four sampled process CPU counters unchanged and no CBS log writes
  after 19:54:56. C: was Healthy with 66.27 GiB free (+349 MiB net
  since launch). Domain services, both shares and all five replication
  contexts still passed. All three restart markers stayed clear.
