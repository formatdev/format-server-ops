# LMR Runbook

Starter runbook for the `LMR` VM on ESX-C.

Last updated: 2026-12-28

## Known State

- Current maintenance: see [December 28 post-restart verification](maintenance-log.md#2026-12-28---post-restart-verification). Elevated Disk Cleanup finished; C: and D: were Healthy, and SQL Server, MySQL and ESET were Running. SSH access, Windows Update and SQL archive checks remain follow-ups.

- VM name in vCenter: `LMR`
- Expected Windows hostname: `LMR`
- Expected IP from local SSH config: `192.168.1.8`
- Expected local break-glass SSH alias: `win-lmr`
- Expected domain-admin SSH alias: `winad-lmr`
- Expected SSH identity: `~/.ssh/windows-admin_ed25519`
- Role: production format.lu member server hosting IMOSSQL2019 and MySQL_CSF2_Master.
- Verified live state: confirmed domain-joined Windows member server on 2026-04-18.
- Previous round: see [December 12 inspection](maintenance-log.md#2026-12-12---maintenance-and-update-inspection). SQL/MySQL and both SSH aliases work. C: 20.74 GiB free. The October archive remains absent from its recorded location and certificate warnings persist.
- November 29 baseline follows. See the December 12 log for current servicing, backup and event findings.
- Boot November 15 14:20:49 CET, build 20348.5870. Fresh scan offered zero updates; CBS/WU flags clear. SQL/MySQL are Running/Automatic. C: 25.77/119.40 GiB free/total; D: 894.08/1023.99 GiB, both Healthy/Online.
- Local/domain SSH, domain SID lookup and secure-channel test now pass, superseding November 15's failed domain SSH. Recovery sequence was not observed; RPC endpoint authentication remains 1 and no permanent policy correction was tested. WinRM remains Stopped/Disabled.
- Thirty-five non-empty rename strings: ESET 26, Edge 5, temporary 1, TeamViewer 1, other 2. No installer processes or FormatOps tasks at preflight; queues left intact.
- October 31 archive and manifest remain absent at their recorded D: path. The October 21 IMOS .bak is retained and a second .bak modified November 16 is present on C:. Archive custody and historical recovery coverage remain unknown; no new full-drive search or restore was performed.
- Primary and NAS4 copy tasks succeeded November 28, replication November 27, superseding November 14 backup-task failures. Eleven VSS writers Stable/No error; no NTFS 134 in the bounded seven-day query. Three expired personal certificates still warn; active RDP certificate valid through February 3, 2027. No cleanup, move, policy or certificate change this round.
- September 5 cleanup ended with a terminated task result; reclaimed space is unverified. The stopped task and profile were removed on September 13.

## Safety Rules

- Treat as a Windows production VM until proven otherwise.
- Use discovery-first checks before any change.
- Do not reboot, snapshot, migrate, power off, update Windows, change GPOs, delete data, alter firewall policy, or change SSH/WinRM configuration until current state and blast radius are documented.
- Preserve local `win-lmr` break-glass SSH if it works.
- If domain-joined, align with the established Windows remote-admin model only after current access is verified.

## First Discovery Checks

From the Mac, use non-mutating checks:

```sh
ssh -o BatchMode=yes win-lmr hostname
ssh -o BatchMode=yes win-lmr whoami
ssh -o BatchMode=yes winad-lmr hostname
ssh -o BatchMode=yes winad-lmr whoami
nc -vz -G 5 192.168.1.8 22
nc -vz -G 5 192.168.1.8 5985
```

On the server, use read-only PowerShell first:

```powershell
hostname
whoami
Get-ComputerInfo | Select-Object CsName,CsDomain,CsDomainRole,WindowsProductName,OsVersion
Test-ComputerSecureChannel -Verbose
nltest /sc_query:format.lu
Get-Service sshd,WinRM
winrm enumerate winrm/config/listener
Get-NetFirewallRule -DisplayName 'Allow remote Admin - SSH 22','Allow remote Admin - WinRM 5985' -ErrorAction SilentlyContinue |
  Get-NetFirewallAddressFilter
Get-Volume
Get-PSDrive -PSProvider FileSystem
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 10
Get-EventLog -LogName System -EntryType Error,Warning -Newest 30
Get-EventLog -LogName Application -EntryType Error,Warning -Newest 30
```

## Remote Admin Target To Verify

If `LMR` is confirmed domain-joined and intended to follow the established model:

- local `win-lmr` alias remains available as break-glass
- domain `winad-lmr` alias uses `format\Administrateur`
- domain SSH access goes through the `SSH Admins` AD group
- `sshd` and `WinRM` are `Automatic` and `Running`
- SSH `22` and WinRM `5985` firewall access is scoped to:
  - `192.168.1.73`
  - `192.168.113.2`

## Files

- [maintenance-log.md](maintenance-log.md): ongoing maintenance history
