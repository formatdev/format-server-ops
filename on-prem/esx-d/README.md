# ESX-D On-Prem Runbooks

Runbooks for the on-prem VMware host shown as `192.168.5.203` in vCenter.

Last updated: 2026-12-12

Latest host/placement verification, October 31 about 21:48: **192.168.5.203 is Connected again**, with HA Connected (Secondary), and **Easyjob3 is back on .203**. Peter confirms its temporary .205 placement and .203 downtime were intentional firmware maintenance; vCenter records the return migration completed at 21:47:01. ESXi remains 8.0.3 build 24674464 (Update 3e), so the physical firmware work did not update the hypervisor. Codex performed no migration/reconnect/power action. Always recheck placement before host-level maintenance.

## December 12 Maintenance Round

- All six Windows guests answered domain SSH, show clear CBS and Windows Update reboot flags, and retain the intentionally disabled WinRM service. FILE, PDC, and Exchange3 are on Server 2022 build `20348.6019`; Easyjob3 is on Server 2025 `26100.34034`; Admin and Tim are on Windows 11 `26300.10251`. All update scans succeeded. Only Easyjob3 offered an update, a Broadcom system driver (9.8.32.0), which was not installed.
- **Admin domain trust:** Local and domain SSH both work, but the secure-channel test failed against both PDC and BDC, and Netlogon reported 1311 with recurring event 5719. DC discovery, DNS, and TCP 88/135/389/445 to both DCs passed, and PDC reports the ADMIN computer account enabled. The issue is not explained by a DC outage or proven to be a machine-password mismatch. PDC and BDC inbound replication is healthy in both directions across all five naming contexts. All other ESX-D member guests passed the PDC secure-channel test. No trust reset, GPO change, or restart attempted.
- FILE: local and domain SSH, GPO, firewall scope, SMB and print services passed. Both redirected and legacy user folder trees have open handles. Neither tree was modified. See [FILE maintenance log](file/maintenance-log.md).
- Easyjob3: all six running SQL Server 2019 instances are on `15.0.4520.7` (December CU32 + GDR, `KB5136060`), with 48/48 databases online. Core Easyjob services and Secure Boot/VBS remain healthy. C: is still limited to 10.12 GiB free.
- Exchange3: RTM December security build `15.02.2562.058`; CU1 with its December security update is a newer, separate upgrade to schedule. Both databases mounted, both last full backups December 11 at 22:12, submission queue empty, one message in a Ready queue and no Retry queue observed. December 10 ACME renewal succeeded and the certificate valid through March 10, 2027 was verified in IIS and assigned to SMTP/IMAP/POP. December 11's next scheduled ACME check failed with WinHTTP 12029; the directory returned HTTP 200 from Exchange3 during this inspection. This does not verify the next scheduled run. Diagnostic cleanup returned 0; temporary read-only Exchange task and output removed after inspection.
- Veeam: primary backup succeeded December 12 at 05:13; repository E: has 4,327.7 GiB (15.09%) free. The initial check found no NAS4 copy newer than November 28. Peter restored the secondary-target association. The resumed copy picked up all ten VMs and was writing to NAS4; four restore-point creation events were confirmed by 09:29 (PDC, Easyjob3, Tim, and Admin), but the selected backups date from November 30 to December 1. The overnight backup's NAS4 coverage is still unverified. See the [Veeam maintenance log](../esx-e/veeam/maintenance-log.md) for the copy and separate Easyjob3 replication retry.
- December 11's 12:00 replication succeeded at 15:05. The 16:00 run failed after a planned Veeam Windows restart interrupted expired replica restore-point cleanup. Both Exchange3 and vCenter tasks had already succeeded; the job did not. Their December 10 and 11 sampled task logs still mark Target at 99% busy with Network at 0-4%. Avoid servicing restarts until replication retention finishes, and correlate the target datastore's latency and workload with that phase.
- ESX-D answers TCP 443, but vCenter's certificate chain is untrusted from this Mac; no authenticated VMware health or inventory check. Lportainer SSH timed out; its power state and updates were not verified. Codex did not start or stop jobs, install updates, reboot guests, or change retention or production settings.

## November 29 Maintenance Round

- All six Windows guests answered domain SSH, with no CBS or Windows Update reboot flags. WinRM remains stopped/disabled as intended. Windows Update scans succeeded: no offers on File, PDC, Exchange3, Easyjob3, or Tim. Admin offered only the Microsoft AudioProcessingObject driver 1.0.4.55794; left untouched. Admin and Tim remain on `26300.9974`; member secure channels pass against PDC. PDC and BDC each report zero inbound failures across five naming contexts.
- FILE: local and domain SSH, SMB and print services, GPO, and firewall scope verified. Redirected folders are in use and legacy Documents still have mixed dates. See [FILE maintenance log](file/maintenance-log.md).
- Easyjob3: Windows build `26100.33822`, all six running SQL Server 2019 instances on `15.0.4510.2`, and 48/48 databases online. Core Easyjob services are running; Secure Boot, VBS, Credential Guard, and memory integrity remain active. C: has 9.96 GiB free; plan capacity before another large servicing operation.
- Exchange3: build `15.02.2562.057`; transport, store, and IIS running. Both databases mounted, both queues empty, last Exchange-aware full backup November 27 at 22:07. ACME and diagnostic cleanup returned 0 on November 29; the Exchange certificate in the local store expires January 14, 2027. The temporary local SYSTEM diagnostic task and output were removed after the check.
- Lportainer SSH timed out; power state and updates are unverified. ESX-D answers TCP 443; vCenter certificate chain is untrusted from the maintainer Mac, so current authenticated host and appliance state was not checked. No vCLS, guest power, patch, GPO, or data cleanup actions.
- Veeam: November 28 primary completed all ten VM tasks successfully with a repository space warning. NAS4 copy and repository health check succeeded. Veeam E: has 2,853.9 GiB free (9.95%); this is not the replica datastore's free-space measurement. No restore tested and no Veeam job or setting changed.

### Replication Performance

- November 23 archived task logs show both vCenter and Exchange3 wrote replicas to `ESXE_VEEAMHDD`. Veeam marked Target as the bottleneck at 99% busy for both; Network was 1% for vCenter and 0% for Exchange3. The target working-snapshot removal and new restore-point creation log entries are about 10m 25s apart on vCenter and 32m 48s apart on Exchange3.
- After the last VM task finished at 17:48:09, the job log recorded expired replica restore-point snapshot and digest removal until the job ended at 18:43:34. One removal ran from 18:00:46 until digest cleanup began at 18:43:24. The November 27 16:00 session repeated the target bottleneck for both tasks and spent about 19 minutes on post-task retention; it completed successfully at 17:35.
- Next check: correlate `ESXE_VEEAMHDD` write latency, queue depth, free capacity, and concurrent activity with replication and retention. Veeam counters identify the slow stage, not the underlying storage fault. Leave snapshot chains, concurrency, and restore-point retention unchanged until that comparison.

## November 15 Update Round

Read-only discovery and update scans; no updates, repairs, or reboots initiated. Temporary diagnostic tasks and their output files were removed.

| VM | Verified state |
| --- | --- |
| File | Server 2022 build `20348.5870`, November `KB5131090` installed on November 14. Zero pending updates; no CBS or Windows Update reboot flag. See [FILE maintenance log](file/maintenance-log.md). |
| PDC | Same Server 2022 build and November update, zero pending updates or servicing reboot flags. AD DS, DNS, KDC, and DFSR running; SYSVOL and NETLOGON shared. Direct checks from PDC and BDC show zero replication failures across all five naming contexts in both directions. |
| Exchange3 | Same OS build/update and zero pending updates or servicing reboot flags. Exchange SE `15.02.2562.057` (`KB5133453`) installed November 14. Both databases mounted, both sampled queues empty. Last Exchange-aware full backup reported November 12 at 22:18. ACME and diagnostic log cleanup returned 0; active Exchange certificate is valid through January 14, 2027. |
| Easyjob3 | Server 2025 build `26100.33822` (`KB5131080`), zero pending updates or servicing reboot flags. Six running SQL Server 2019 instances on `15.0.4510.2` (`KB5132745`); all 48 databases online and the three core Easyjob services running. Domain trust, Secure Boot, VBS, Credential Guard, and memory integrity verified. C: free only 7.07 GiB; plan capacity work before another large install. |
| Admin and Tim | Windows 11 26H2 build `26300.9818`; domain trust passed. Both failed `KB5132061` on November 14 with `0x80070306` during servicing staging. Fresh scans offer that security update plus a Microsoft audio driver. DISM CheckHealth reports a repairable component store on both. Only Admin has a Windows Update reboot flag; no CBS reboot flag on either. Admin also has a disconnected user session. C: free 33.13 GiB on Admin and 10.99 GiB on Tim. |
| Lportainer | SSH timed out; power state and update status not verified. No power or Docker action. |
| vCenter / ESX-D | vCenter browser certificate warning blocked authenticated inventory and update checks. The October 31 host/placement observation above is historical. No VMware or vCLS changes. |

- Veeam logs show November 14 restore points for the six Windows guests and vCenter, and a later successful repository health check. The primary job itself failed after backup-server termination, with LMR and BDC aborted, and the latest NAS4 copy also failed. Repository E: had 2,772 GiB free of 28,672 GiB. See the [Veeam maintenance log](../esx-e/veeam/maintenance-log.md) for the separate backup review. Peter said he would restart the job; the retry was not yet verified. Hold changes while the retry runs.
- Veeam notification delivery is a separate issue from the aborted backup tasks. Veeam resolves the proposed relay `smtp.vo.lu`, but TCP 587 timed out from Veeam. The maintainer Mac verified STARTTLS and the server certificate on 587 without authenticating or sending mail. Review Veeam-to-relay access and confirm an approved sender before changing notifications; no mail setting changed.
- Once recovery points and the live job state are confirmed, clear Admin's pending restart in an approved window with user work saved. Retry the security update on one VM first via normal Windows Update, leaving the unrelated audio driver alone. [Microsoft's KB5132061 notes](https://support.microsoft.com/en-gb/servicing/os/windows-11/2026/11/kb5132061-windows-11-24h2-25h2-26h2-security-update) describe a rollout for this error, but the scan alone does not establish whether the fix reached either VM. If the retry still fails, use the supported component-repair path and verify before updating the second VM.

### Afternoon Follow-Up

- Peter confirms Veeam mail now works. Veeam event logs show the BDC and LMR retry tasks succeeded at 10:35; the primary retry finished with a repository free-space warning, and the NAS4 copy finished successfully at 10:47. No restore test was performed.
- Admin and Tim both restarted this morning and now have no CBS or Windows Update reboot flags. They remain on Windows 11 build `26300.9818`. The latest `KB5132061` attempt failed on both around 13:58 with `0x800F0993`. CBS identifies `PSFX_E_REBASE_HYDRATION_CANDIDATES_MISSING` while staging the `KB5043080` checkpoint. Both have servicing stack update `KB5132688`, and DISM CheckHealth still flags a repairable component store. Both had active RDP sessions when checked.
- Next: one VM at a time, verify its restore point and that no backup is active, then run supported component repair before another update attempt. No repair, install, or reboot was initiated during this follow-up.

### November 16: Admin and Tim Update Verified

- Peter provided successful DISM RestoreHealth and clean SFC output from Tim, then reported that the Windows update completed on both VMs.
- Live SSH verification confirmed Windows 11 26H2 build `26300.9974` and `KB5132061` installed on both. Windows logged successful installation on November 16 at 07:01 on Tim and 07:03 on Admin. CBS and Windows Update reboot flags are clear, and both secure-channel tests against PDC returned True. This closes the November security update failure on both VMs. No repair, install, or reboot was initiated by Codex.

## October 31 Maintenance Status

Final Easyjob3 outcome, verified at 23:18: Windows component repair and the
Easyjob-only RPC trust fix are complete. VMware Time Provider is removed;
Secure Boot PK/2023 KEK servicing is Updated; VBS, Credential Guard and memory
integrity are running. All 48 SQL databases and core services pass, and Peter
confirms Easyjob works with HVCI active. Both approved maintenance snapshots were
removed and consolidated successfully without reboot. This final state supersedes
the earlier pending Easyjob3 security/outage notes below, which record the day's
sequence. Remaining follow-ups include PDC certificate-revocation reachability,
endpoint signing/bypass-IO warnings, inactive System Guard Secure Launch, disk
capacity/earlier component-cleanup behavior and VMware critical-patch access.
See [Easyjob3's runbook](easyjob3/README.md) and maintenance log for final evidence.

- Admin, Easyjob3, Exchange3, File, PDC and Tim were reached through local and domain SSH. All six Windows Update searches succeeded with zero applicable updates; CBS/WU reboot markers are clear. WinRM remains intentionally disabled by GPO. No update installation or Codex reboot was performed. The separately authorized Easyjob3-only policy change is recorded below.
- Initial member trust checks and five-context PDC/BDC replication passed. Later BDC became unreachable consistently with its operator-documented ESX-C shutdown, and PDC reported inbound replication failures. Easyjob3's first post-reboot trust failure was subsequently resolved after the approved host-only RPC override and Peter's second reboot; cross-DC verification remains pending. Exchange automatic services were running, sampled queues empty and fresh delivery records present during its check. ACME returned 0; all 13 retained daily diagnostic-cleanup reports have zero errors. Peter explicitly retained the existing fixed-UTC cleanup schedule (currently 05:30 local).
- Easyjob3's authorized SYSTEM repair completed successfully: all 40 corrupt component payloads were repaired, SFC repaired protected files and a verification-only pass found no integrity violations. At that pre-reboot checkpoint, CheckHealth reported no component-store corruption, all 48 SQL databases were online, PDC trust passed and CBS/WU reboot flags were clear. C: had approximately 13.01 GiB free. Codex performed no reboot, SQL stop or protection bypass. The later post-reboot domain findings below supersede that trust result. The earlier component cleanup partially reclaimed about 7 GiB but its catalog-deletion blockage was not retested after repair; capacity planning and that separate cleanup issue remain follow-ups.
- Other follow-ups: recurring Admin/Tim Netlogon events despite healthy current trust; FILE endpoint warnings, pending file renames and stale desktop notes; Exchange transport/DKIM warnings without current sampled queue blockage. No redirected-folder or legacy-user data was changed.
- Easyjob3 repair/verification finished by 18:46 local. All three completed one-off tasks returned 0 and were removed; native reports were retained. No Codex repair task remains active. Temporary staging's lowest sampled free space was 6.03 GiB; cancellation was not needed. The 150-GiB disk has no unallocated extent, and separate Edge/Panda pending file operations remain untouched.
- Peter rebooted Easyjob3 at 18:54:24 and upgraded Easyjob to 6.28.2.73. After the initial post-boot PDC trust failure (1311), he authorized the separate Easyjob-only RPC compatibility GPO `97f95ddc-2bf8-4c18-a40c-2977cef6e29d`, sole Apply trustee `EASYJOB3$`, sole value `EnableAuthEpResolution=0`, then rebooted again at **19:41:10**. At 19:46-19:47, repeated secure-channel tests pass and nltest reports PDC status 0; registry/RSoP confirm the override survived reboot and NTLM blocking remains intact. Default Domain Policy and the Exchange-only policy were preserved, with backups retained on PDC. SQL is 48/48 online, core Easyjob/endpoint services run, DISM CheckHealth reports no corruption, C: has 14.45 GiB free, and CBS/WU/pending-file flags are clear. WinRM remains disabled. The earlier SYSTEM update scan offered zero updates; no machine-password reset, Codex reboot or additional cleanup occurred. Startup Netlogon, `dggpext.dll`, VMware precision-time and Secure Boot firmware warnings remain recorded follow-ups; an operator Easyjob workflow check remains pending.
- Easyjob3 warning follow-up: Peter confirms the three stopped optional Easyjob services are unused and reports the rest is OK. Read-only investigation confirms an old NULL Secure Boot Platform Key with an incomplete KEK update, an enabled VMware precision-time provider without its device, and VBS configured but not running because required virtualization/DMA capabilities are unavailable. Supported remedies and approval gates are recorded in the Easyjob3 runbook/log; no further policy, Tools, boot-key or power change was made.
- Peter subsequently authorized removing only Easyjob3's VMware Time Provider. The signed installed-version MSI completed at 20:06:56 with result 0; feature comparison confirms only that component removed, with registry/DLL absent and all 48 databases/core services still online. Domain time and trust pass. Configuration/log backup is retained; no reboot or vSphere time-sync checkbox change occurred. Both checkboxes were found checked; periodic sync should be handled separately from the removed provider. Next approved reboot should validate no recurring provider errors. Secure Boot/VBS changes remain unapproved and were not performed.
- Post-firmware Easyjob3 checks at 21:47-21:50: trust passes, all 48 SQL databases/core services run, RPC override 0 and NTLM block 2 remain intact. Time recovered to PDC synchronization after a transient unsynchronized sample; no manual clock action occurred. Secure Boot still has a NULL PK/incomplete KEK update. VMware VBS, guest virtualization exposure and virtual IOMMU are all disabled, explaining missing prerequisites. Preferred plan is HPE/vCenter-compatible ESXi 8 patch assessment for automated PK repair, then staged guest VBS activation with compatibility/recovery checks. Do not reduce the domain DMA requirement before testing VMware VBS's IOMMU support. Endpoint-agent signing warnings remain a compatibility-review gate, not proven HVCI failures. No configuration change was made in this inspection.
- Lportainer remained unreachable and was not powered on, preserving the prior intentional shutdown. ESXi/vCenter network endpoints were checked, but authenticated host/appliance health and available updates remain unverified. Per-VM maintenance logs distinguish completed checks from these outstanding items.

## Current VM Inventory

The VM list was captured from the vCenter UI screenshot on 2026-04-18.

| VM | Folder | Expected access alias | Notes |
| --- | --- | --- | --- |
| `Admin` | [admin](admin/README.md) | `win-admin`, `winad-admin` | Windows admin/jump server. |
| `Easyjob3` | [easyjob3](easyjob3/README.md) | `win-easyjob3`, `winad-easyjob3` | Windows application/member server; previous inventory exists in `docs/`. |
| `Exchange3` | [exchange3](exchange3/README.md) | `win-exchange3`, `winad-exchange3` | Exchange server; treat as high-risk mail infrastructure. |
| `File` | [file](file/README.md) | `win-file`, `winad-file` | Windows file server and redirected-folder target. |
| `Lportainer` | [lportainer](lportainer/README.md) | `lportainer` | Docker/Portainer host documented elsewhere in this repo. |
| `PDC` | [pdc](pdc/README.md) | `win-pdc`, `winad-pdc` | Primary domain controller. |
| `Tim` | [tim](tim/README.md) | `win-tim`, `winad-tim` | Windows workstation/server VM; role to verify. |
| `VMware vCenter Server` | [vmware-vcenter-server](vmware-vcenter-server/README.md) | vCenter UI/API | vCenter appliance managing ESX-D. |

The screenshot also showed a `vCLS-*` VM. That is a VMware Cluster Services system VM, not a normal workload runbook target. Do not power it off, delete it, or migrate it manually unless following VMware guidance.

## Safety Rules

- On 2026-10-10, Peter confirmed all VMs and hosts had been rebooted. This is an operator confirmation; authenticated ESXi/vCenter boot-time verification remains unavailable.

- Treat all ESX-D VMs as production until proven otherwise.
- Do not reboot, snapshot, migrate, or delete VMs without explicit confirmation.
- Prefer read-only discovery first: SSH, WinRM, VMware inventory, event logs, services, and disk state.
- For Windows servers, preserve local `Administrateur` break-glass SSH if it already works.
- For domain-managed Windows servers, prefer the `SSH Admins` AD group and `winad-*` aliases for routine administration.
- For domain controllers and Exchange, avoid broad GPO/security changes unless the blast radius is understood.
- For the file server, do not delete redirected-folder data or legacy `D:\Users` content without a reviewed cleanup plan and backup.

## Common Windows Remote Admin Baseline

The current target pattern for Windows member servers is:

- local break-glass SSH alias: `win-<name>`
- domain-admin SSH alias: `winad-<name>`
- identity: `~/.ssh/windows-admin_ed25519`
- domain user: `format\Administrateur`
- AD group: `SSH Admins` (`sAMAccountName: sshadmins`)
- OpenSSH settings:
  - `PubkeyAuthentication yes`
  - `PasswordAuthentication no`
  - `PermitEmptyPasswords no`
  - `AllowGroups format\sshadmins` plus any intentionally retained local break-glass group
- `sshd` service: `Automatic`, `Running`, restart-on-failure configured
- WER dumps for `sshd.exe`: `C:\ProgramData\ssh\dumps`
- WinRM service: intentionally disabled by GPO as of 2026-07-19; do not treat `Stopped`/`Disabled` as drift unless the policy changes.
- Historical WinRM HTTP listener: `5985`
- scoped inbound firewall for SSH `22` and WinRM `5985`:
  - `192.168.1.73`
  - `192.168.113.2`

## Files

- [new-thread-prompt.md](new-thread-prompt.md): prompt for starting a dedicated ESX-D maintenance thread
- one subfolder per VM with `README.md` and `maintenance-log.md`
