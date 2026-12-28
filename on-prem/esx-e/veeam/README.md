# Veeam Runbook

Runbook for the standalone Windows Veeam server VM on ESX-E.

Last updated: 2026-12-12

## Known State

- VM name in VMware inventory: `Veeam`
- IP: `192.168.90.10`
- Windows hostname: `veeam`
- Domain membership: standalone `WORKGROUP`; not joined to `format.lu`
- SSH alias: `win-veeam` points to `192.168.90.10` as local `Administrator`
- Expected domain SSH alias: none
- Role: Veeam backup server
- OS: Microsoft Windows Server 2022 Standard, build `20348`
- VM platform: VMware virtual machine
- Last boot observed: `2026-12-11 18:12:28` Europe/Luxembourg, verified during the December 12 round; Windows build `20348.6019`
- Guest iSCSI discovery portals and sessions: zero on `2026-12-12`, after the approved October 10 removal of `192.168.1.208:3260`

## December 12 Maintenance Status

- **NAS4 copy resumed; completion pending.** After the operator re-enabled the secondary destination on December 12, Veeam recreated the copy child and started it at `08:58:53`. Logs show existing target-chain reuse for sampled workloads. November 28 remains the last verified completed copy until this run finishes. Verify fresh points for all ten VMs and a test restore before closing the incident.
- Primary retention is working at 100 points: one full plus 99 reverse increments. E: has 4.65 TB free (15.09%), up 1.58 TB net since November 29. The December 12 primary job completed 10/10 tasks successfully.
- The December 11 replication was interrupted by a restart. The operator's targeted retry for Easyjob3 completed successfully on December 12 at `11:43:15`, one task successful and zero failed. No replica failover test was performed.
- Veeam `13.2.0.193` and December Windows cumulative security update `KB5143584` are already installed. No reboot is pending. The only offered update is a VMware VMCI driver; it was not installed. Component-store analysis found two reclaimable packages; no cleanup was run.

See the [December 12 maintenance log](maintenance-log.md#2026-12-12---mid-month-maintenance-inspection) for evidence and follow-ups.

## November 29 Maintenance Status

- Windows Update offers no pending updates. CBS and Windows Update reboot flags are clear; four pending deletion paths belong to Edge/Copilot updaters, not Windows servicing or Veeam. No reboot or queue edit was performed. Component-store analysis found zero reclaimable packages and did not recommend cleanup. Veeam `13.1.2.57` still matches the latest published build.
- Latest primary backup, NAS4 copy, and replication each completed all 10 VM tasks. BDC and Lmr have explicit successful primary and copy task records, resolving the November 14 interruption for this observed cycle. The scheduled repository health check succeeded on November 28; no restore test was performed.
- Primary retention was reduced from 120 to 100 restore points with operator approval. Veeam logged the saved setting at `18:22:05`. NAS4 copy settings were outside scope; subsequent log review found that Veeam removed the copy child during that save sequence (see December 12). Immediately after saving, E: had 3.064 TB free (9.953%), with one full and 119 reverse increments.
- Services, disks, 12 VSS writers, gateway NTP, and scoped key-only SSH were healthy. The latest primary Warning includes low capacity, an unknown guest-ID message, and metadata-cache messages; copy and replication report Success. Do not carry the old SMTP diagnosis forward without new evidence.

See the [November 29 log](maintenance-log.md#2026-11-29---end-of-month-maintenance-inspection) for details. The following dated status and October observations are historical.

## November 15 Maintenance Status

- Windows Update offers no pending updates; the November security update is installed, all three reboot/rename flags are clear, and component cleanup is not recommended. Veeam remains on the latest listed public build, `13.1.2.57`.
- The November 14 primary backup aborted during an ESET PROTECT-initiated Windows restart. BDC and Lmr failed in both primary and NAS4 copy; replication completed all 10 tasks. Confirm fresh points for both VMs in the next primary and copy cycle, and review ESET restart scheduling before the next patch cycle.
- The primary job still logs a 120-point retention setting. E: is Healthy with 2.98 TB free (9.67%), up 482 GB net since October 31 but still below the warning threshold. The aborted run skipped retention; the on-disk chain currently has 1 VBK and 120 VRBs. Do not delete chain files or reduce retention again without review.

See the [maintenance log](maintenance-log.md#2026-11-15---mid-month-update-and-backup-inspection) for evidence and follow-ups. October notes below are historical.

## Critical Role Notes

This server is backup infrastructure. Treat it as high-risk operationally even if it is a single VM.

- Do not reboot during active backup, restore, copy, replication, or maintenance sessions.
- Do not change repositories, credentials, encryption settings, license settings, or retention policy without explicit approval.
- Do not delete backup files or repository data from Windows Explorer, PowerShell, or storage tools unless following a reviewed Veeam cleanup plan.
- Confirm backup job state and recent restore-point health before maintenance that could affect availability.

## Standalone Remote Admin Baseline

Because this server is not domain-joined, the remote-admin model should be local-only.

- Preserve any working local break-glass SSH access.
- Do not configure `format\sshadmins`, `winad-veeam`, or domain GPO-based access unless the server is intentionally joined later.
- Local admin observed during first discovery: `veeam\administrator`
- Prefer key-only SSH:
  - `PubkeyAuthentication yes`
  - `PasswordAuthentication no`
  - `PermitEmptyPasswords no`
  - `AllowGroups administrators` or a verified local SSH admin group
- `sshd` should be `Automatic` and `Running` if SSH is intended.
- `WinRM` should be `Automatic` and `Running` only if it is intentionally used for this standalone server.
- Any inbound SSH `22` and WinRM `5985` firewall rules should be scoped to trusted admin sources:
  - `192.168.1.73`
  - `192.168.113.2`

## First Checks

From the Mac:

```sh
nc -vz 192.168.90.10 22
nc -vz 192.168.90.10 5985
nc -vz 192.168.90.10 10001
```

As of 2026-04-18, SSH on `22`, WinRM HTTP `5985`, and Veeam transport/data mover port `10001` were reachable from the maintainer Mac. OpenSSH Server was installed by the operator during first maintenance. Password SSH worked for the operator, but key-only SSH still failed from the Mac and needs `administrators_authorized_keys`/`sshd_config`/permissions verification before routine maintenance use.

Later on 2026-04-18, key-only SSH was verified from the Mac with `ssh -o BatchMode=yes win-veeam hostname` and `ssh -o BatchMode=yes win-veeam whoami`.

Current remote-admin findings:

- `sshd`: `Automatic`, `Running`
- `WinRM`: `Automatic`, `Running`
- WinRM HTTP listener: `5985`, listening on `127.0.0.1`, `192.168.90.10`, `::1`, and link-local IPv6
- `administrators_authorized_keys`: one `windows-admin` key, ACL limited to `SYSTEM` and local `Administrators`
- `sshd_config`: `PubkeyAuthentication yes`, `PasswordAuthentication no`, `PermitEmptyPasswords no`, administrator match block uses `__PROGRAMDATA__/ssh/administrators_authorized_keys`
- Firewall: default `OpenSSH SSH Server (sshd)` rule disabled; custom `Allow remote Admin - SSH 22` rule enabled and scoped to `192.168.1.73,192.168.113.2`
- `sshd.exe` WER dumps configured under `C:\ProgramData\ssh\dumps` with `DumpCount=10`, `DumpType=2`

Current storage findings:

- `C:` NTFS, healthy, about 67.17 GB free of 149.95 GB on `2026-10-31` (`44.80%` free); capacity has increased since October 10
- `E:` `VeeamHDD`, ReFS, healthy, about 2.50 TB free of 30.8 TB on `2026-10-31` (`8.11%` free), below the known 10% warning threshold; the approved reduction to 120 restore points is saved, with reclamation pending retention processing
- The primary chain still contains one full plus 149 reverse increments after the settings change. Primary job retention is now 120 restore points, saved and verified on October 31 at `15:08:53`; retained file count has not yet converged to the new policy
- October 31 metadata inventory: full backup about 12.26 TB logical, reverse increments about 15.79 TB logical. One reverse increment last modified October 20 is about 3.93 TB. Its size is comparable to the 3.87 TB decline in free space since October 10, but the underlying workload change and physical allocation were not established.
- Follow-up metadata/log investigation identifies that file as the October 16 restore point, generated by the October 19-20 reverse-incremental run. FILE's `File_3.vmdk` took about 12 hours with CBT enabled and no reset, including about 1.04 TB of source traffic and substantial sparse-block processing. Extensive block changes are supported; their guest/application cause remains unknown. The 3.93 TB file preserves old data and must not be treated as an orphan or equivalent new live-file growth.
- Before the change, the chain held 150 job points (April 6-October 30). The 120-point model removes the oldest 30 points, about 2.50 TB logical, projecting about 5.00 TB/16.24% free if fully reclaimed; the earliest remaining job point at that snapshot would be May 18. ReFS sharing and subsequent backup growth can change the result. This projection has not yet been verified as reclaimed space.
- With explicit approval, changed only `Backup Job to ESXE` from 150 to 120 restore points in the authenticated Veeam console. Reopened the wizard and confirmed 120; the service log independently records `RetentionType: 0, RetainCycles: 120` and job modification at `15:08:53`. NAS4 copy retention is unchanged and its historical coverage has not been independently confirmed. The next scheduled primary run remains November 2 at `22:00`; verify retention processing and actual free space afterward.

Current Windows Update findings:

- `2026-10-31`: successful Windows Update search found zero pending updates. Installed history records successful October Windows `KB5126655`, .NET `KB5128928`, MSRT `KB890830` v5.146, and PowerShell through `7.6.9`. CBS and Windows Update reboot flags are clear. Seven pending rename paths refer to six temporary files and one Edge updater path; no queue entry was removed or extra reboot initiated.
- Veeam Core is now `13.1.2.57`, matching the latest published [Veeam build list](https://www.veeam.com/kb2680) checked October 31. That upgrade predates this inspection; the subsequent approved retention change is recorded above.
- `2026-10-10`: successful Windows Update search found zero pending updates. Windows build remains `20348.5622`; CBS, Windows Update, and pending-file-rename flags are all clear. Veeam Core reports `13.1.1.18`, matching the latest public [Veeam build list](https://www.veeam.com/kb2680) checked the same day. No installation or reboot was performed.
- April 2026 Windows/.NET/SQL updates installed on `2026-04-18`.
- May 2026 update cycle completed on `2026-05-16`: `KB5089270`, `KB890830` v5.141, `KB5088862`, and `KB5087545`.
- CBS, Windows Update reboot flags, and pending file rename operations were all clear after the May 2026 reboot.
- End-of-month check on `2026-05-31` found no new pending updates; CBS and Windows Update reboot flags remained clear, but `PendingFileRenameOperations` had reappeared.
- A later operator-approved reboot on `2026-05-31` cleared `PendingFileRenameOperations` again without introducing new CBS or Windows Update reboot flags.
- Mid-June check on `2026-06-14` found no pending Windows updates, no CBS/Windows Update reboot flags, and `PendingFileRenameOperations=True` again after a same-day reboot; the current queue sampled only `C:\Program Files (x86)\Microsoft\EdgeUpdate\1.3.239.19`.
- Early-July check on `2026-07-04` again found `0` pending Windows updates and no CBS/Windows Update reboot flags; `PendingFileRenameOperations` remained present but was now sampled as one `EdgeUpdate` path plus four `C:\Config.Msi\*.rbf` entries and two `C:\WINDOWS\Temp\DEL*.tmp` entries.
- Mid-July check on `2026-07-19` found `5` pending updates with no current CBS/Windows Update reboot flag: `PowerShell LTS v7.4.17 (x64)`, SQL Server 2016 SP3 CU security update `KB5102339`, `KB890830` v5.143, `.NET` cumulative update `KB5102206`, and Windows Server cumulative update `KB5099540`.
- The July 2026 update cycle completed on `2026-07-19`; after reboot there were no remaining pending updates, CBS/Windows Update reboot flags were clear, and `PendingFileRenameOperations` was clear again.
- A later verification reboot on `2026-07-19` again returned with no remaining pending updates, no reboot-pending flags, and `PendingFileRenameOperations` clear after the temporary `.NET 8.0.28`/`.NET 8.0.29` runtime rename queue drained.
- Early-August inspection on `2026-08-04` found one pending update, `PowerShell LTS v7.4.18 (x64)`, with no CBS or Windows Update reboot requirement.
- `PendingFileRenameOperations` had reappeared with 22 registry entries representing 11 Edge updater and temporary installer paths; no Windows servicing paths were observed.
- Component-store analysis found `0` reclaimable packages and did not recommend cleanup.
- On `2026-08-23`, Windows Update discovery found four pending updates: `KB890830` v5.144, `.NET` cumulative update `KB5121650`, `PowerShell v7.6.5 (x64)`, and Windows Server cumulative update `KB5120242`.
- Software patching on `2026-08-22` installed PowerShell `7.6.4` and .NET `8.0.30`. Windows Installer deferred removal of .NET `8.0.29` until reboot, leaving a large pending rename queue even though CBS and Windows Update reboot flags remained clear.
- Component-store analysis on `2026-08-23` again found `0` reclaimable packages and did not recommend cleanup.
- The August 2026 update cycle completed on `2026-08-23`: `KB890830` v5.144, `.NET` update `KB5121650`, PowerShell `7.6.5`, and Windows Server cumulative update `KB5120242` installed successfully.
- After reboot, Windows reported build `20348.5499`, zero pending updates, no CBS or Windows Update reboot requirement, and no pending file rename operations. The deferred .NET `8.0.29` removal also completed.
- Early-September inspection on `2026-09-05` again found zero pending Windows updates and no CBS or Windows Update reboot requirement.
- `PendingFileRenameOperations` contained 50 non-empty paths: 25 `Config.Msi` rollback files, 24 temporary files, and one updater path. No Veeam or Windows servicing path was present.
- Component-store analysis reported zero reclaimable packages and did not recommend cleanup.
- SQL Server instance `.\VEEAMSQL2016` now reports `13.0.7095.1`, `SP3`.
- Veeam Backup & Replication was upgraded on `2026-08-26`. The server executable reports base version `13.1.0.411`, while hot-update components and the client/server compatibility log report `13.1.1.18`.
- PowerShell `7.6.6` installation succeeded on `2026-09-13`; PowerShell LTS `7.4.18` was also present in the prior inventory.
- Veeam services returned to `Running` after the normal post-boot delay; `SQLAgent$VEEAMSQL2016` remained stopped/disabled as before.
- Inspection on `2026-09-13` found four downloaded updates awaiting installation: `KB890830` v5.145, .NET `KB5126149`, PowerShell `7.6.6`, and Windows Server cumulative update `KB5122882`. None was installed during this inspection.
- CBS and Windows Update reboot flags were clear; seven pending rename paths referred to security-provider backup DLLs, MSI rollback files, and driver staging files. Component-store analysis found zero reclaimable packages and did not recommend cleanup.
- The operator subsequently installed all four updates and restarted Windows at `12:38:18`. Post-reboot verification at `12:45-12:47` confirmed all four installation-history results were Succeeded with `HResult=0`, Windows build `20348.5622`, and all three reboot/rename indicators clear. Veeam, SQL, SSH, and WinRM services recovered; no fresh pending-update search was performed.

Current Veeam warning interpretation:

- Latest verification on `2026-10-31`: October 30 primary backup and replication and October 31 NAS4 copy each completed 10/10 tasks with zero failed tasks. Primary backup logged low repository space and metadata-cache warnings before its final SMTP warning; do not attribute its Warning result solely to email. The 10:00 configuration backup was created successfully. The scheduled repository health check finished successfully at `14:36:51`, with no interruption by this maintenance round. These are log-based completion/integrity-check results, not a restore test.
- Latest verification on `2026-10-10`: October 9 primary backup and replication and October 10 NAS4 copy each completed 10/10 tasks successfully. Their final warnings followed SMTP relay rejection `5.7.54`. All three jobs were Stopped in the latest service-log state block; only the infrastructure-rescan manager was observed. This is log-based job-completion evidence, not a restore test.
- October 9 shutdown-related VSS and Veeam service errors were followed by recovery; all 11 local VSS writers are now Stable/No error. Before the approved removal below, boot-time iSCSI discovery failed against portal `192.168.1.208:3260`, with no active iSCSI session/target. The original device identity was not established. Current mounted disks are healthy and subsequent primary/copy jobs succeeded.
- The pre-removal iSCSI investigation on October 10 found zero persistent targets, persistent volumes, and target mappings; both disks are VMware NVMe devices. Recent backups use local E: and the NAS4 SMB share; the same portal error exists since at least July 19. Port 3260 timed out and device identity could not be resolved. Removal was held until explicit operator approval; this historical investigation is not a claim that the portal remains configured.
- With explicit operator approval, removed the stale discovery portal after Veeam returned from host maintenance on October 10. Portal inventory now reports zero entries; disks and service states remained healthy/unchanged. The iSCSI service remains Automatic/Running. Prior startup errors remain historical; confirm absence of recurrence at the next normal boot.
- Recent Veeam warning-result jobs observed on 2026-05-03 were later confirmed by the operator to stem from backup-destination free space dropping below the `10%` warning threshold and SMTP/email warning behavior.
- Treat those warnings as explained unless later maintenance finds a different underlying cause.
- On `2026-08-04`, current job-state logging showed all three configured jobs stopped; repository free space had fallen to `3.78%`, reinforcing the existing capacity-warning explanation.
- Read-only filesystem inventory found that `E:\VeeamBackups\Backup Job ESXE to ESX-B` held about `26.74 TiB` logical size in one full backup, 199 reverse-increment files, and one metadata file. Do not remove these files directly; retention or capacity changes must be reviewed and performed through Veeam.
- On `2026-08-23`, Veeam logs confirmed the retention setting is now 150 points. The latest primary backup, copy, and replication payloads completed successfully; their final warning state came from SMTP relay rejection `5.7.54`.
- On `2026-09-05`, all three jobs were stopped. The latest primary backup was `Failed`, while backup copy and replication remained `Warning`.
- In the latest primary run, `Exchange3`, `File`, and `VMware vCenter Server` completed successfully, but retries for `Admin`, `PDC`, `Easyjob3`, `Tim`, `Kuhnle`, `Lmr`, and `BDC` failed before data transfer with remote SCM, RPC, guest-agent, or installer-service connectivity errors.
- Investigation found that the `2026-08-26` Veeam server upgrade had left the persistent Veeam Installer Services on `Tim` and `Admin` stopped and partially upgraded. The upgrade logs showed service-stop timeout `0x0000041d`; the newer service then required the signed Veeam OpenSSL FIPS `3.1.2.2` prerequisite.
- On `2026-09-05`, the signed prerequisite and Veeam-managed component packages were repaired on `Tim` and `Admin`. Installer, Transport, and Guest Interaction components now report `13.1.1.18`, run automatically, and listen on TCP `6160`, `6162`, and `6190`; Veeam can reach all three ports on both guests.
- Verification on `2026-09-13` confirmed the `2026-09-11` primary backup and replication each completed all 10 tasks successfully. The NAS4 copy finished on `2026-09-12 00:45` with all 10 successful. All seven formerly failing guests have successful primary task records; the backup incident is resolved for the observed cycle. This is job-completion evidence, not a restore test.
- Final Warning results came from the established SMTP relay rejection `5.7.54`. All three configured jobs were stopped during inspection; only the infrastructure-rescan worker was observed.
- Separate follow-ups on `2026-09-13`: recurring TPM-WMI `1796` SBAT update failures despite Secure Boot enabled; Windows Time reports unsynchronized and three NTP probes to `time.windows.com` timed out. VMware Tools time synchronization is enabled and the sampled UTC clock agreed with the maintainer clock. No time or firmware policy was changed.
- Follow-up at `2026-09-13 12:14`: operator-started Windows updates were installing, with CBS and Windows Update reboot flags now True. WatchGuard candidate `192.168.1.253` answered four NTP probes with offsets of approximately `+0.69` to `+0.80 ms`. It is reachable but is not the configured Windows peer; that remains `time.windows.com,0x9`. VMware Tools host synchronization reports enabled; ESX-E's upstream NTP configuration is not yet verified.

On the server:

```powershell
hostname
whoami
(Get-CimInstance Win32_ComputerSystem).PartOfDomain
(Get-CimInstance Win32_ComputerSystem).Domain
Get-Service sshd,WinRM
winrm enumerate winrm/config/listener
Get-Content C:\ProgramData\ssh\sshd_config |
  Select-String 'AllowGroups|AllowUsers|PubkeyAuthentication|PasswordAuthentication|PermitEmptyPasswords'
Get-NetFirewallRule -Enabled True |
  Where-Object { $_.DisplayName -match 'ssh|winrm|remote admin|5985|22' } |
  Get-NetFirewallPortFilter
```

## Veeam Health Checks

For the verified domain/standalone time-source matrix, see [On-Prem Time Synchronization](../../time-synchronization.md). With operator approval on `2026-09-13`, Veeam now uses its own gateway `192.168.90.253,0x8` for Windows NTP. Windows Time is Automatic/Running and synchronized at stratum 4; VMware periodic synchronization is disabled. Startup/resume synchronization settings were not changed. These settings and successful gateway synchronization were verified again at `12:45` after the Windows update reboot.

Rechecked on `2026-10-10`: gateway source unchanged, Windows Time Automatic/Running, leap indicator 0, stratum 5, and last successful synchronization `06:15:39`. VMware periodic synchronization remains Disabled. The registered VMware precision-clock provider still logs a missing-device error at startup; it is separate from the working gateway NTP source and was left unchanged.

Rechecked on `2026-10-31`: Windows Time Automatic/Running, gateway source `192.168.90.253,0x8`, leap indicator 0, stratum 4, last successful synchronization `14:24:17`; VMware periodic synchronization remains Disabled.

Start with service and event state before touching configuration.

```powershell
Get-Service |
  Where-Object { $_.DisplayName -match 'Veeam' -or $_.Name -match 'Veeam' } |
  Sort-Object DisplayName |
  Select-Object Status,Name,DisplayName,StartType

Get-EventLog -LogName Application -Newest 100 |
  Where-Object { $_.Source -match 'Veeam' -or $_.EntryType -eq 'Error' } |
  Select-Object TimeGenerated,EntryType,Source,EventID,Message

Get-PSDrive -PSProvider FileSystem |
  Select-Object Name,Used,Free,Root
```

If the Veeam PowerShell module or console is available, prefer Veeam-native job/session checks after confirming no sensitive output will be committed to the repo.

## Log Locations To Inspect

Verify actual paths during maintenance, but common locations include:

- `C:\ProgramData\Veeam\Backup`
- `C:\ProgramData\Veeam\Setup`
- Windows Event Viewer: Application and System logs
- Veeam Backup & Replication console session history

Do not copy large logs or secrets into this repo. Summarize timestamps, components, and non-sensitive error IDs/messages.

## Files

- [maintenance-log.md](maintenance-log.md): ongoing maintenance history
