# TIM Maintenance Log

## 2026-04-18 - Health Check, Remote Admin Repair, Temp Cleanup

Maintainer: Codex with Peter

Checks:

- SSH aliases checked: `win-tim` and `winad-tim` both returned `Tim`.
- Secure channel checked: healthy; domain `format.lu`.
- OS checked: Microsoft Windows 11 Pro for Workstations `10.0.26200`.
- `sshd` checked: `Running`, `Automatic`.
- `WinRM` checked: found `Stopped`/`Disabled`, restored to `Running`/`Automatic`.
- WinRM TCP checked: `192.168.1.12:5985` reachable after restore.
- Disk space checked: C: 12.3 GB free of 64.2 GB.
- Pending reboot checked: `Component Based Servicing\RebootPending` present.
- Recent updates checked: latest installed hotfixes included `KB5088467` and `KB5083769` on 2026-04-18.
- File cleanup performed: deleted 273 files older than 30 days from `C:\Windows\Temp`, about 22.9 MB. Post-cleanup `C:\Windows\Temp` measured about 66.2 MB.
- Updates installed by Codex: No.
- Reboot performed: No.

Notes:

- No application data, user data, GPO, firewall rule, or snapshot/reboot action was changed.

Follow-up:

- C: free space is low; inspect non-user cleanup candidates before installing more updates.
- Schedule/confirm a reboot window if the pending Windows reboot is expected after the 2026-04-18 updates.

## 2026-04-18 - Windows Update Install, No Reboot

Maintainer: Codex with Peter

Scope:

- Started Windows Update installation on TIM using a SYSTEM scheduled task, with no reboot command.

Results:

- Installed 4 visible updates successfully: Windows Security platform KB5007651, Windows Malicious Software Removal Tool KB890830, .NET Framework security update KB5082417, and Windows security update KB5083769.
- Task log: `C:\ProgramData\Codex\windows-update-Tim-20260418-220849.log`.
- Install result: `ResultCode=2`, `HResult=00000000`, `RebootRequired=True`.
- Post-install C: free space: about 10.7 GB.
- Post-install visible update scan still listed KB5007651, KB5082417, and KB5083769 before reboot finalization.
- Pending reboot indicators after install: CBS reboot pending and Windows Update reboot required; `PendingFileRenameOperations` was not present.
- Reboot performed: No.

Notes:

- One-off task `Codex-WindowsUpdate-NoReboot` was removed after completion; the task log remains under `C:\ProgramData\Codex`.
- No application data, user data, GPO, firewall rule, snapshot, or reboot action was changed.

Follow-up:

- Reboot TIM in an agreed workstation maintenance window, then re-run Windows Update scan.
- C: free space is now low after update staging; inspect cleanup candidates after reboot finalizes component servicing.

## 2026-05-03 - Bi-Monthly Maintenance Sweep

Maintainer: Codex with Peter

Checks:

- SSH aliases checked: `win-tim` and `winad-tim` both connected; `winad-tim whoami` returned `format\administrateur`.
- Secure channel checked: broken; `Test-ComputerSecureChannel -Verbose` returned `False`.
- Secure-channel repair attempt checked: `Test-ComputerSecureChannel -Repair -Verbose` from the domain-admin SSH path failed with `The user name or password is incorrect`; `nltest /sc_query:format.lu` returned `ERROR_NO_LOGON_SERVERS`.
- `sshd` checked: `Running`, `Automatic`.
- `WinRM` checked: found `Stopped`/`Disabled` again, restored to `Running`/`Automatic`.
- WinRM listener checked after restore: GPO HTTP listener on `5985` listening on `127.0.0.1`, `192.168.1.12`, `::1`, and link-local IPv6.
- WinRM firewall scope checked: `Allow remote Admin - WinRM 5985` still scoped to `192.168.1.73,192.168.113.2`.
- WinRM local self-test checked: `Test-NetConnection 127.0.0.1 -Port 5985` succeeded and `Test-WSMan 127.0.0.1` returned server identity.
- WinRM TCP checked from the maintainer Mac after restore: `192.168.1.12:5985` timed out.
- Disk space checked: C: about 16.5 GB free.
- Pending reboot checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` `True`.
- Visible Windows updates checked: `0`.
- Recent hotfixes checked: `KB5083769`, `KB5088467`, `KB5082417`.
- File cleanup performed: deleted 3 old files from `C:\Windows\Temp`, about 0.9 MB; remaining temp content about 65.7 MB.
- Updates installed by Codex: No.
- Reboot performed: No.

Notes:

- April update state appears finalized because visible updates and reboot flags are clear.
- Both machine trust and WinRM drift/regression recurred on TIM.

Follow-up:

- Run a credentialed secure-channel repair for TIM from an interactive session or with an approved credential path.
- Investigate why external TCP/5985 to TIM now times out even though the local listener and firewall scope look correct.

## 2026-05-03 - Trust Repair Completed From Console

Maintainer: Peter with Codex

Scope:

- Repair the broken `TIM` machine secure channel from the vCenter console after the guest became unstable and was hard-reset.

Actions:

- Peter confirmed locally that `Test-ComputerSecureChannel -Verbose` was broken and `nltest /sc_query:format.lu` returned `1311`.
- Peter ran `Reset-ComputerMachinePassword -Server PDC.format.lu -Credential format\Administrateur`.
- Initial post-reset secure-channel check still failed, so Peter ran:
  - `Test-ComputerSecureChannel -Server PDC.format.lu -Repair -Credential format\Administrateur -Verbose`
  - `Restart-Service Netlogon -Force`
- After a further reboot, Codex rechecked remotely and confirmed:
  - `win-tim` returned `tim\administrateur`
  - `winad-tim` returned `format\administrateur`
  - `Test-ComputerSecureChannel -Server PDC.format.lu -Verbose` returned `True`
  - `nltest /dsgetdc:format.lu` found `\\PDC.format.lu`
  - `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`
- WinRM had to be started again manually after the reboot; Codex then verified TCP/5985 was reachable from the maintainer Mac.
- Visible Windows updates checked after recovery: `0`.

Notes:

- During diagnosis, generic secure-channel checks briefly disagreed with the explicit `-Server PDC.format.lu` check; the final explicit PDC-targeted checks were healthy and are the trusted outcome.
- No domain leave/rejoin, GPO change, firewall rule change, or Windows Update install was performed during this repair.

Follow-up:

- Monitor whether TIM again loses machine trust or WinRM startup state after future reboots.

## 2026-05-16 - Twice-Monthly Maintenance Sweep

Maintainer: Codex with Peter

Checks:

- SSH aliases checked: `win-tim` and `winad-tim` both remained usable.
- Secure channel checked: `Test-ComputerSecureChannel -Server PDC.format.lu -Verbose` returned `True`; `nltest /sc_query:format.lu` returned `NERR_Success`.
- `sshd` checked: `Running`/`Automatic`.
- `WinRM` checked: had drifted again to `Stopped`/`Disabled`; restored to `Running`/`Automatic`; TCP `5985` reachable again from the maintainer Mac.
- Role verified: workstation/client baseline only; no additional app role check in this pass.
- Disk space checked: C: about 13.6 GB free before update install.
- Event logs reviewed: Windows Update task log under `C:\ProgramData\Codex`.
- Updates installed: Yes. A one-off SYSTEM task `Codex-WindowsUpdate-NoReboot` completed with `ResultCode=2`, `HResult=00000000`, `RebootRequired=True`.
- Reboot required: Yes.
- Notes: Installed payloads were MRT `KB890830`, .NET security update `KB5087051`, and Windows security update `KB5089549`. Post-install remote Windows Update scan returned `VisibleUpdates=0`.
- Follow-up: remove the one-off task if it is still present, reboot TIM in an agreed window, and keep watching for the recurring machine-trust or WinRM drift symptoms after reboot.

## 2026-05-31 - End-Of-Month Maintenance Sweep

Maintainer: Codex with Peter

Checks:

- SSH aliases checked: `winad-tim` connected and returned `FORMAT\Administrateur`.
- Secure channel checked: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`.
- `sshd` checked: `Running`/`Automatic`.
- `WinRM` checked: had drifted again to `Stopped`/`Disabled`; restored to `Running`/`Automatic`.
- Role verified: no additional role expansion in this pass.
- Disk space checked: not deeply re-measured in this pass.
- Event logs reviewed: no deep event-log pass in this sweep; Windows Update task log under `C:\ProgramData\Codex` was checked.
- Updates installed: No. A one-off SYSTEM task `Codex-WindowsUpdate-NoReboot` ran successfully and logged `VisibleCount=0`.
- Reboot required: No reboot flag was present in this pass.
- Notes: Remote COM-based Windows Update queries still fail from the SSH admin context with `0x80240032`, but the SYSTEM-context update script completed normally and found no visible updates.
- Follow-up: keep watching the recurring `WinRM` startup drift on TIM after future reboots.

## 2026-05-31 - Post-Update/Reboot Validation

Maintainer: Codex with Peter

Checks:

- Peter completed manual Windows Update, cleanup, guest reboot, and ESX-D host reboot.
- Post-host-reboot network checked: `192.168.1.12` responded to ping.
- Post-host-reboot SSH checked: `win-tim` returned `Tim`; `winad-tim` reached the host but returned SSH permission denied for the domain-admin alias.
- Secure channel checked from the local SSH context: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`; `nltest /sc_query:format.lu` still returned `1311` / `ERROR_NO_LOGON_SERVERS`.
- `sshd` checked: `Running`/`Automatic`.
- `WinRM` checked: `Stopped`/`Disabled` again after reboot, consistent with the suspected GPO/startup drift.
- Reboot flags checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` `False`.
- Latest hotfix checked: `KB5089573`, installed `2026-05-31`.

Notes:

- TIM is operational after the full guest/host reboot cycle.
- Generic `nltest /sc_query` and WinRM startup state remain noisy despite the explicit PDC-targeted secure-channel check returning healthy.

## 2026-05-31 - Domain SSH Follow-Up

Maintainer: Codex with Peter

Checks and actions:

- Compared domain SSH behavior against Admin and FILE.
- `sshd_config` includes `AllowGroups administrators format\sshadmins` and uses `__PROGRAMDATA__/ssh/administrators_authorized_keys` for `Match Group administrators`.
- AD group `SSH Admins` exists with SamAccountName `sshadmins`, and `FORMAT\Administrateur` is a member.
- `winad-tim` continued to return SSH permission denied for `format\Administrateur`.
- `nltest /sc_reset:format.lu\\PDC.format.lu` and `nltest /sc_verify:format.lu` completed successfully, but local SID translation for `format\Administrateur` and `format\sshadmins` still returned trust-relationship failures.
- `Restart-Service Netlogon -Force` did not clear the split; `Test-ComputerSecureChannel -Server PDC.format.lu` still returned `False` while `nltest /sc_verify` returned `NERR_Success`.

Notes:

- TIM local SSH remains usable.
- Domain SSH requires a credentialed machine-password repair from an interactive/domain-admin context.

## 2026-05-31 - Domain SSH Restored

Maintainer: Codex with Peter

Actions:

- Peter ran the credentialed machine-password repair interactively on TIM:
  - `Reset-ComputerMachinePassword -Server PDC.format.lu -Credential format\Administrateur`
  - `Restart-Service Netlogon -Force`
  - `Test-ComputerSecureChannel -Server PDC.format.lu -Verbose`
  - `nltest /sc_query:format.lu`
- Peter's immediate console check initially still reported `False` / `1311`.
- Codex rechecked shortly afterward and confirmed:
  - `winad-tim` returned `Tim`
  - `whoami` over domain SSH returned `format\administrateur`
  - `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`
  - `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`
  - OpenSSH logs showed `Accepted publickey for format\Administrateur`

Notes:

- TIM domain SSH is restored.
- `WinRM` remains `Stopped`/`Disabled`, consistent with the separate WinRM policy/startup drift follow-up.

## 2026-06-14 - Twice-Monthly Maintenance Discovery

Maintainer: Codex with Peter

Checks and actions:

- `winad-tim` checked: returned `Tim` and `format\administrateur`.
- Secure channel checked: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`; `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`.
- `sshd` checked: `Running`/`Automatic`.
- `WinRM` checked: found `Stopped`/`Disabled`; restored to `Running`/`Automatic`.
- Reboot flags checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` `True`.
- Recent hotfixes checked: `KB5094135` and `KB5094126` installed on `2026-06-13`.
- Visible Windows updates checked: `0`.

Notes:

- TIM domain SSH and trust are healthy.
- Pending file rename indicates a planned reboot is useful, but no reboot was performed.
- WinRM drift recurred again and was restored only at the service level; no GPO or firewall rule was changed.

## 2026-07-04 - Inspection Round

Maintainer: Codex with Peter

Checks and actions:

- `win-tim` and `winad-tim` checked: both returned `Tim`; domain SSH returned `format\administrateur`.
- Secure channel checked: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`; `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`.
- `sshd` checked: `Running`/`Automatic`.
- `WinRM` checked: found `Stopped`/`Disabled`; restored to `Running`/`Automatic`.
- Reboot flags checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` `True`.
- Recent hotfixes checked: latest visible installed security updates remained `KB5094126` and `KB5094135` from `2026-06-13`.
- Visible Windows updates checked: `1`: Microsoft AudioProcessingObject driver update `1.0.4.7057`.

Notes:

- TIM domain SSH and trust are healthy.
- Driver update was not installed.
- Pending file rename indicates a planned reboot is useful, but no reboot was performed.
- WinRM drift recurred again and was restored only at the service level.

## 2026-07-19 - Twice-Monthly Inspection Round

Maintainer: Codex with Peter

Checks and actions:

- `win-tim` and `winad-tim` checked: both returned `Tim`; domain SSH returned `format\administrateur`.
- Secure channel checked: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`; `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`.
- `sshd` and `Netlogon` checked: `Running`/`Automatic`.
- `WinRM` checked: found `Stopped`/`Disabled`; restored to `Running`/`Automatic`.
- Reboot flags checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` `True`.
- Recent hotfixes checked: `KB5100998` installed on `2026-07-18`; `KB5095093` and `KB5095182` installed on `2026-07-04`.
- Visible Windows updates checked: `3`:
  - Windows Malicious Software Removal Tool x64 v5.143 `KB890830`
  - Microsoft AudioProcessingObject driver update `1.0.4.7057`
  - Windows security update `KB5101650`

Notes:

- TIM domain SSH and trust are healthy.
- July updates are visible and one July update is already installed, but no update install or reboot was performed by Codex.
- Pending file rename indicates a planned reboot is useful.

## 2026-07-19 - Remote Update Install Attempt Blocked

Maintainer: Codex with Peter

Actions:

- Attempted to start a no-reboot Windows Update install remotely.
- Creating a SYSTEM scheduled task over domain SSH failed with `Access is denied`.
- Retried through local break-glass SSH; the update task action path was still rejected with `Access is denied`.

Notes:

- No additional updates were installed and no reboot was performed by Codex.
- July updates remain visible and require an interactive elevated session or another approved elevation path.

## 2026-07-19 - Post-Manual Update Validation

Maintainer: Codex with Peter

Checks:

- `win-tim` break-glass SSH checked: OK, returned `tim\administrateur`.
- `winad-tim` domain SSH checked: failed with `Permission denied (publickey,keyboard-interactive)`.
- Domain secure channel checked from the local SSH context: `Test-ComputerSecureChannel -Server PDC.format.lu` returned `True`; `nltest /sc_query:format.lu` returned `NERR_Success` against `\\PDC.format.lu`.
- `sshd` and `Netlogon` checked: `Running`/`Automatic`.
- `WinRM` checked: `Stopped`/`Disabled` again after reboot/policy refresh.
- Reboot flags checked: CBS `False`, Windows Update `False`, `PendingFileRenameOperations` still present for a Windows temp file.
- Recent hotfixes checked: `KB5121767` installed on `2026-07-19`; `KB5120102` and `KB5100998` installed on `2026-07-18`.
- Visible Windows updates checked: `0`.

Notes:

- Tim is update-clean, with no CBS or Windows Update reboot flag.
- Domain trust is healthy, but domain-admin SSH is still denied; local break-glass SSH works.
- WinRM disablement recurred after reboot/policy refresh.

## 2026-08-04 - Maintenance Round

Maintainer: Codex with Peter

Checks and actions:

- Local and domain SSH checked: both working; domain SSH access has recovered since the July post-update check.
- Trust checked: `nltest /sc_verify:format.lu` succeeded against PDC; time is synchronized to PDC.
- `sshd` and `Netlogon` checked: `Running`/`Automatic`; WinRM remains `Stopped`/`Disabled` as expected by GPO.
- One downloaded Windows Security platform update, `KB5007651` version `10.0.29628.1000`, was installed through a one-time SYSTEM task.
- Update install result: success (`ResultCode=2`, `HResult=00000000`), no reboot required.
- Final Windows Update rescan still re-offered the same `KB5007651` package.
- The exact x64 standalone package was downloaded from Microsoft Update Catalog, its SHA-256 matched the catalog metadata, and Authenticode validation reported `Valid` with signer `Microsoft Windows`.
- The standalone installer also returned result `0`, but the registered Security Health platform remained `10.0.29554.1001` instead of the offered `10.0.29628.1000`.
- Reboot state after installation: CBS `False`, Windows Update `False`.
- Temporary Codex tasks, scripts, result logs, and the standalone installer were removed after verification.

Notes:

- No reboot was performed.
- Pending file rename entries remain for Edge, TeamViewer, Aether, and temporary installer files; they are not CBS/Windows Update reboot flags.
- Treat the recurring `KB5007651` offer as a Windows Server 2025 Security Health servicing/detection follow-up. No AppX re-registration or registry change was attempted.

## 2026-08-23 - Maintenance Round

Maintainer: Codex with Peter

Checks and actions:

- Local SSH checked: working. Domain SSH was denied during initial discovery, but trust verification from the local path succeeded against PDC.
- `sshd` and `Netlogon` are `Running`/`Automatic`; WinRM remains `Stopped`/`Disabled` as expected by GPO.
- Installed Windows Malicious Software Removal Tool x64 v5.144 (`KB890830`) through a temporary SYSTEM task; install result was success with no reboot required.
- Final Windows Update rescan returned `0` visible updates.
- CBS, Windows Update, and pending-file-rename reboot markers are clear.
- Temporary Codex update task, script, and log were removed after verification.

Notes:

- No reboot was performed and no GPO, firewall, or role configuration was changed.

## 2026-09-05 - Maintenance Round

Maintainer: Codex with Peter

Checks and actions:

- Local and domain SSH, secure channel, `sshd`, and `Netlogon` checked healthy; WinRM remains `Stopped`/`Disabled` as expected by GPO.
- Windows Update offered only Broadcom Display Driver `9.17.11.4` for VMware SVGA 3D. Installed it through a temporary SYSTEM task without reboot; final scan returned `0` updates.
- Driver version is now `9.17.11.4`; CBS and Windows Update reboot markers remain clear.
- Recurring Netlogon `5719` events correlate with periodic Windows Update/Windows Modules Installer activity. VMware time-provider events report the precision clock unavailable, while Windows time is currently synchronized to PDC.
- Temporary task, scripts, and log were removed after verification.

Notes:

- No reboot, GPO, firewall, role, or data change was performed.

## 2026-09-05 - Veeam Guest Component Repair

Maintainer: Codex with Peter

- Investigation found `VeeamDeploySvc` Automatic but stopped and its executable stale at `13.0.1.180` after the Veeam server upgrade; Transport and Guest Interaction were `13.0.2.29`.
- The prior Veeam-driven upgrade had timed out stopping the Installer Service. A controlled first replacement was rolled back after the newer service reported a missing Veeam OpenSSL FIPS provider.
- Installed signed Veeam OpenSSL FIPS `3.1.2.2`, then installed signed Veeam component packages with the exact managed-install properties recorded in Veeam's own logs.
- Installer, Transport, and Guest Interaction now report signed version `13.1.1.18`; all three services are Automatic/Running and listen on TCP `6160`, `6162`, and `6190`.
- No reboot flag was introduced. No reboot, Windows update, GPO, firewall, domain, remote-admin, or application-data change was made.
- Temporary staging files were removed. The old Installer Service executable is retained as a rollback copy until a successful Veeam backup confirms the repair.

## 2026-09-13 - Maintenance Round

Maintainer: Codex with Peter

Checks and actions:

- Local and domain SSH, domain trust, `sshd`, and `Netlogon` checked healthy; WinRM remains `Stopped`/`Disabled` as expected by GPO.
- Installed Windows Malicious Software Removal Tool `KB890830` through a temporary SYSTEM task.
- Installation returned success without requiring a reboot. Final Windows Update scan returned `0`; CBS and Windows Update reboot markers are clear.
- Temporary update task, script, and log were removed after verification.

Notes:

- Tim maintenance is complete and the server is update-clean.
- No reboot, GPO, firewall, role, trust, or data change was performed.

## 2026-10-10 - Maintenance Round

Maintainer: Codex with Peter

Checks and actions:

- At initial inspection, local break-glass SSH worked but domain-admin SSH was denied because OpenSSH could not resolve `format\Administrateur` as a valid user.
- Tim is running Windows 11 Pro for Workstations 26H2 build `26300.9550`, booted on 2026-10-10. Windows Update returned `0`; CBS and Windows Update reboot markers are clear.
- `sshd` and `Netlogon` are `Running`/`Automatic`; WinRM remains `Stopped`/`Disabled` as expected by GPO. No interactive user session was present.
- DC discovery, DNS/network access to PDC ports 135 and 445, and `nltest /sc_verify` succeed. Local SID translation for `format\Administrateur` and `format\sshadmins` nevertheless reports a broken workstation trust.
- Performed the low-impact `nltest /sc_reset:format.lu\PDC.format.lu` and restarted Netlogon. Netlogon verification succeeded afterward, but SID translation and domain SSH remained broken.
- Peter then ran `Reset-ComputerMachinePassword -Server PDC.format.lu -Credential format\Administrateur` interactively and restarted Netlogon. `Test-ComputerSecureChannel` and `nltest /sc_verify` both succeeded against PDC.
- Codex retested `winad-tim`: domain SSH succeeded as `format\administrateur`, the user SID resolved correctly, and PDC confirmed `Administrateur` remains a member of the global security group `SSH Admins`.
- Veeam Installer, Transport, and Guest Interaction services are `Running`/`Automatic`.

Notes:

- Tim's credentialed machine-password repair and domain SSH recovery are complete. No reboot, GPO, firewall, role, or data change was performed.
- `net group "SSH Admins" /domain` from Tim still returns RPC error `1722`, but the authoritative AD query on PDC confirms the expected group and membership; no group change was made.

## 2026-10-31 - End-of-Month Maintenance

Maintainer: Codex with Peter

- Local and domain SSH succeed; PDC secure-channel test returns True and Netlogon query returns BDC status 0. Windows 11 Pro for Workstations build 26300.9711, last boot October 25 at 14:39:10. SSH, Netlogon, spooler and all three enumerated Veeam guest services are Running/Automatic. WinRM remains intentionally Stopped/Disabled.
- Windows Update search succeeded with zero applicable updates; CBS/WU reboot flags are clear. C: has approximately 13.7 GiB free. A disconnected administrator session remains present and was not logged off.
- Recent Netlogon 5719 errors recur approximately every four hours (sampled October 31 at 03:29, 07:31 and 11:33), while the current trust/SSH checks pass. A bounded Application sample also contains legacy Perflib errors. The recurrence is a follow-up, not proof of a currently broken channel or justification for another password reset.
- Backups were operator-confirmed. No update, reboot, session termination, service restart, trust reset, policy/firewall or data change was performed.

## 2026-12-18 - DSK PHP Security Update

- Both SSH aliases reached Tim over VPN. DSKApache served DSKnet V2 on
  port 80 and Datafox on 81, with no separate PM virtual host enabled.
  Both used the same Apache module, PHP 8.2.18 TS x64.
- Installed PHP 8.2.37 for the [December 17 security release](https://www.php.net/archive/2026.php)
  using the PHP82 payload from [DSK](https://www.dsk.lu/files/20261218/Maj-PHP.zip).
  Inner ZIP SHA-256: `e49f43ca4a29e2799b0c6a31a301e4d1367a64b702582682647e080180313188`.
  All 68 shared DLLs and executables matched the official Windows build.
  The DSK InterBase extension matched the existing DLL.
- Staged and verified the files separately instead of running the vendor
  script unattended. Preserved php.ini, sessions and logs, updated Apache's
  libsasl.dll and restarted only DSKApache and DSKSyncBKAbs0 (12:32:43 to
  12:32:53 local time). No Windows reboot or Firebird restart.
- Apache syntax passed. CLI module lists matched with Apache's bin on PATH.
  Running Apache loaded PHP 8.2.37, PDO Firebird and InterBase. DSK services
  and Firebird were running. DSK_Reprise completed with result 0 at 12:34
  and the PHP error log had not grown. Local DSKnet GET returned 200.
  Authenticated DSKnet use remains untested.
- Datafox follow-up (12:32:53 to 12:42:53 local time): two devices sent
  four status requests and two real badge events to `/datafox.php`. All six
  returned HTTP 200. The 403 responses were from local probes only.
  The receiver logged `status=ok` with no error message for both events
  (12:34:44 and 12:35:38). Both appeared in the valid bookings archive.
  No new PHP errors or rejected bookings were logged. `DSK_Reprise` returned
  0 at 12:42. This confirms receipt, not independent database verification.
- Protected recovery directory: `C:\ProgramData\DSK-PHP-20261218-k9nIYzgj`.
  For emergency rollback, stop DSKApache and DSKSyncBKAbs0, set aside the
  current `PHP8` directory under `C:\DSK\WebSrv24_php82`, restore
  `original` as `PHP8` and the saved `libsasl.dll` to `Apache\bin`.
  Restart both services and verify modules, HTTP and real device receipt.
  Preserve newer session and log data. Version 8.2.18 lacks security fixes.

## Maintenance Template

Date:

Maintainer:

Checks:

- SSH aliases checked:
- Secure channel checked:
- `sshd` checked:
- `WinRM` checked:
- Role verified:
- Disk space checked:
- Event logs reviewed:
- Updates installed:
- Reboot required:
- Notes:
- Follow-up:
