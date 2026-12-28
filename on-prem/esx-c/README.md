# ESX-C On-Prem Runbooks

Runbooks for the on-prem VMware host `ESX-C`.

Last updated: 2026-12-28

## Current VM Inventory

Known Windows VMs currently assigned to ESX-C:

| VM | Folder | Expected access alias | Notes |
| --- | --- | --- | --- |
| `BDC` | [bdc](bdc/README.md) | `win-bdc`, `winad-bdc` | Verified backup domain controller and DNS server for `format.lu`; domain-critical. |
| `Kuhnle` | [kuhnle](kuhnle/README.md) | `win-kuhnle`, `winad-kuhnle` | Production `format.lu` member running `SQLBase_SERVER1`; both access paths and domain lookup work on November 29. |
| `LMR` | [lmr](lmr/README.md) | `win-lmr`, `winad-lmr` | Production `format.lu` member server hosting `IMOSSQL2019` and `MySQL_CSF2_Master`. |

## Latest Maintenance Status

### December 28, 2026

The operator restarted ESX-C and its three guests. vCenter recorded the
host leaving maintenance mode at 19:11:03 CET, then completed power-on
tasks for BDC, Kuhnle and LMR. The ESXi management endpoint reports
8.0.3 build 24674464. Host SSH refused the connection and firmware
version was unverified.

- **BDC** booted at 19:11:25 and passed service, VSS, time and inbound
  replication checks. Both SSH aliases worked. A fresh Windows Update
  scan offered zero applicable non-hidden software updates. CBS, WU and
  pending-file-rename markers were clear. Targeted Cleanmgr started at
  19:21 CET and still reported Running at 20:07. Windows servicing
  last advanced at 19:54, and C: had 66.27 GiB free.
  No second cleanup was started.
- **Kuhnle and LMR** show VMware Tools running and their expected IPs.
  Elevated Cleanmgr finished on C: via Remote Desktop, using Windows
  temporary files, thumbnails, and Delivery Optimization Files. Net C:
  free-space gains were about 0.24 GiB on Kuhnle and 0.02 GiB on LMR.
  C: and D: were Healthy on both. SQLBase on Kuhnle, SQL Server and
  MySQL on LMR, and ESET and sshd on both were Running. WinRM was Stopped
  on both. The earlier VPN SSH attempts timed out from 192.168.113.3,
  outside the documented guest scopes. Windows Update, workload-level
  database checks and the ESET/SQL archive follow-ups are pending.

Veeam SSH also timed out during verification, so current backup coverage
is unverified. The December 12 findings below remain historical. No
reboot, update install, firewall, access or policy change was made.

### December 12, 2026

All three guests are online after December 11 restarts, on build 20348.6019
with KB5134643, KB5143584 and KB5137287 recorded as installed. Fresh Windows
Update scans found zero applicable non-hidden software updates. CBS/WU restart
flags were clear on all three. No install or reboot was needed for this round.

| VM | Current Findings |
| --- | --- |
| BDC | Both SSH aliases and five focused DC checks pass, as do all five PDC inbound replication contexts. C: 59.92 GiB free. Broad SSH remains enabled. |
| Kuhnle | SQLBase and both SSH aliases work. C: 16.25 GiB free. WatchGuard's third-party uninstall task logs ESET removal activity aligned with MSI error 5004. ESET remains running. |
| LMR | SQL/MySQL and both SSH aliases work. C: 20.74 GiB free. The October archive remains absent from its recorded location and certificate warnings persist. |

Domain account lookup and secure-channel tests pass on both members. Disks,
mounted volumes and the 11/10/11 sampled VSS writers are healthy. Domain time
is synchronized. WinRM is Stopped/Disabled. The guest preflight found
18/66/1 non-empty pending rename strings in BDC/Kuhnle/LMR order.

Veeam task logs show successful primary backups for all three on December 12
and successful replication tasks on December 11. The latest verifiable NAS4
copy for all three is November 28. No newer copy completion was found in the
checked copy logs. Repository E: had 15.09% free. Fresh NAS4 coverage and
restore usability remain unverified.

ESX-C SSH refused the connection. Firmware and hypervisor inventory remain
unverified. The detailed findings are in the VM logs.

### November 29, 2026

November 29, 2026, 18:08-18:11 CET: all three guests are online, build
20348.5870, with last boots November 15 around 14:20. Fresh Windows Update
scans succeeded with zero applicable non-hidden software updates. KB5131089
and KB5131090 still report November 14 installation. CBS/WU reboot flags
are clear. No update, reboot, cleanup, trust/security/access change or
backup operation was initiated this round. Existing November 15 notes are
preserved in the per-VM logs.

| VM | Last Boot (CET) | Current Health And Follow-Up |
| --- | --- | --- |
| BDC | November 15 14:20:43 | Both SSH aliases, five focused DC tests, SYSVOL/NETLOGON and all five inbound replication contexts pass. C: 63.41 GiB free. Thirty-four non-empty rename strings; initial servicing processes idle in a five-second sample. Broad SSH rule remains enabled. |
| Kuhnle | November 15 14:20:50 | SQLBase, local/domain SSH, SID lookup and machine-channel test pass. C: 19.89 GiB free. Repeated password-blocked ESET removal attempts persist; 1,542 non-empty rename strings, including 1,536 ESET entries. |
| LMR | November 15 14:20:49 | SQL/MySQL, both SSH aliases, SID lookup and machine-channel test pass. C: 25.77 GiB free. Thirty-five non-empty rename strings. Certificate warnings persist; October archive still absent from its recorded path. |

Domain access now works on both members, unlike November 15. The intervening
startup/recovery sequence was not observed and no durable RPC/NTLM policy
correction is established. EnableAuthEpResolution remains 1 on all three.
Consult the [existing policy audit](../kerberos-ntlm-gpo-audit-2026-09-13.md)
before proposing any configuration change. WinRM remains Stopped/Disabled.
Member broad SSH rules remain disabled and custom 22/5985 rules retain the
two trusted sources; BDC still has broad Allow-Any SSH. Both BDC aliases
authenticate as a single domain administrator, not independent local recovery.

Mounted volumes and disks are Healthy/Online. VSS writers (11/10/11) are
Stable/No error; all three use PDC time with leap 0, stratum 5. Existing
rename queues were not edited and are not Windows Update/CBS restart flags.
BDC's TiWorker/TrustedInstaller and Kuhnle's MSI worker were already present;
sampled CPU usage was zero, and no competing installer was started.

Kuhnle's dedicated seven-day query returned 252 ESET MSI error 5004 events,
all requesting an uninstall password. ESET and sampled Panda services run.
Its 1,536 ESET rename entries contain 1,025 distinct path strings; none of
the source paths currently exists, and ekrn.exe is not queued. This does
not authorize queue deletion or protection removal. Identify the initiating
management task and intended protection policy before remediation. No
PluginLauncher event 1000 returned in the bounded post-October 21 query.

Fresh Veeam task-log evidence shows primary and NAS4 copy Success for all
three on November 28, superseding November 14's interrupted-task status.
Replication tasks succeeded November 27. This confirms logged task recovery,
not a restore test or native recovery-point audit. Veeam E: is Healthy at
9.95% free; capacity follow-up stays in its separate thread. Only an
infrastructure-rescan manager was observed; no Veeam job or setting changed.

LMR's October 31 archive/manifest remains absent at its recorded D: path;
the previous broader search is November 15 evidence, not a new full-drive
scan. The October 21 IMOS backup remains on C: and a second, November 16
backup is now present. Custody/history of the missing archive remains open.
Three expired personal certificates still warn; active RDP certificate is
valid through February 3, 2027. No seven-day NTFS 134 recurrence returned.
Direct ESX-C host SSH was refused; host inventory, firmware outcome and
application transactions were not verified. Only sanitized findings saved.

## Safety Rules

- Treat all ESX-C VMs as production until proven otherwise.
- Use discovery-first operations and record current state before any change.
- Do not reboot, snapshot, migrate, power off, update Windows, change GPOs, delete data, alter firewall policy, or change SSH/WinRM configuration until current state and blast radius are documented.
- Keep secrets, passwords, private keys, unredacted hashes, backup credentials, customer data, and sensitive logs out of this repo.
- Preserve any existing local break-glass SSH path if it works.
- For domain-managed Windows servers, verify existing access before aligning with the domain-admin remote-admin model.
- For domain controllers, avoid AD, DNS, DHCP, time sync, replication, SYSVOL, and GPO changes unless the scope and rollback path are documented first.

## Common Windows Remote Admin Target

For Windows member servers that are confirmed domain-joined and intended to follow the established model:

- local break-glass SSH alias: `win-<name>`
- domain-admin SSH alias: `winad-<name>`
- identity: `~/.ssh/windows-admin_ed25519`
- domain user: `format\Administrateur`
- AD group: `SSH Admins` (`sAMAccountName: sshadmins`)
- `sshd` service: `Automatic`, `Running`
- `WinRM` service: `Automatic`, `Running`
- WinRM HTTP listener: `5985`
- scoped inbound firewall for SSH `22` and WinRM `5985`:
  - `192.168.1.73`
  - `192.168.113.2`

Do not apply this baseline blindly. First verify current role, hostname, domain membership, access path, service state, listener state, firewall scope, update state, event logs, and disk state.

## Discovery Order

1. Confirm VMware inventory and VM power state from vCenter without changing power, snapshot, migration, or hardware settings.
2. Confirm local SSH alias behavior with non-mutating commands only.
3. Confirm domain SSH alias behavior only if already configured and expected.
4. For BDC, verify domain controller role and health before treating it as a normal Windows server.
5. For Kuhnle and LMR, verify production role and domain membership before changing remote-admin state.

## Files

- [bdc](bdc/README.md): BDC VM runbook
- [kuhnle](kuhnle/README.md): Kuhnle VM runbook
- [lmr](lmr/README.md): LMR VM runbook
