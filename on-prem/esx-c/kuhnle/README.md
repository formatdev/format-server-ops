# Kuhnle Runbook

Starter runbook for the `Kuhnle` VM on ESX-C.

Last updated: 2026-12-28

## Known State

- Current maintenance: see [December 28 post-restart verification](maintenance-log.md#2026-12-28---post-restart-verification). Elevated Disk Cleanup finished; C: and D: were Healthy, and SQLBase and ESET were Running. SSH access, Windows Update and the WatchGuard/ESET issue remain follow-ups.

- VM name in vCenter: `Kuhnle`
- Expected Windows hostname: `Kuhnle`
- Expected IP from local SSH config: `192.168.1.14`
- Expected local break-glass SSH alias: `win-kuhnle`
- Expected domain-admin SSH alias: `winad-kuhnle`
- Expected SSH identity: `~/.ssh/windows-admin_ed25519`
- Role: production Windows member server for format.lu; SQLBase_SERVER1 is Running/Automatic.
- Verified live state: confirmed domain-joined Windows member server on 2026-04-18.
- Previous round: see [December 12 inspection](maintenance-log.md#2026-12-12---maintenance-and-update-inspection). SQLBase and both SSH aliases work. C: 16.25 GiB free. WatchGuard's third-party uninstall task logs ESET removal activity aligned with MSI error 5004. ESET remains running.
- November 29 baseline follows. See the December 12 log for current servicing, backup and event findings.
- Boot November 15 14:20:50 CET, build 20348.5870. Fresh scan offered zero updates; CBS/WU flags clear. C: 19.89/49.37 GiB free/total; D: 33.68/49.98 GiB, both Healthy.
- SQLBase, local/domain SSH, SID lookup and secure-channel test now pass. This supersedes November 15's access failure; the recovery sequence was not observed. RPC endpoint authentication remains 1; no durable policy correction or further restart recovery was tested.
- ESET and sampled Panda services are Running/Automatic. Dedicated seven-day query returned 252 ESET Server Security MSI 5004 events, all password-blocked uninstall attempts. No bypass, removal or security-policy change was attempted; initiating management task remains unknown.
- Rename queue: 1,542 non-empty strings, including 1,536 ESET-related (1,025 distinct), all sampled ESET sources absent and current ekrn.exe not queued. Existing MSI worker was CPU-idle in a five-second sample. No queue entry was removed and no competing installer started.
- ESET Server Security 13.0.12007.0 remains; Management Agent is now 13.4.1028.0, installed November 24. WatchGuard Agent 1.25.14.0000 / EDR Core 8.00.26.0012 remain. No PluginLauncher crash returned in the bounded query since October 22; cloud health/successful scheduled execution remain unverified.
- Primary/NAS4 copy tasks succeeded November 28, replication November 27. WinRM remains Stopped/Disabled and custom remote-admin firewall scopes retain the two trusted sources.
- September 5 cleanup ended with a terminated task result; reclaimed space is unverified. The stopped task and profile were removed on September 13.

## Safety Rules

- Treat as a Windows production VM until proven otherwise.
- Use discovery-first checks before any change.
- Do not reboot, snapshot, migrate, power off, update Windows, change GPOs, delete data, alter firewall policy, or change SSH/WinRM configuration until current state and blast radius are documented.
- Preserve local `win-kuhnle` break-glass SSH if it works.
- If domain-joined, align with the established Windows remote-admin model only after current access is verified.

## First Discovery Checks

From the Mac, use non-mutating checks:

```sh
ssh -o BatchMode=yes win-kuhnle hostname
ssh -o BatchMode=yes win-kuhnle whoami
ssh -o BatchMode=yes winad-kuhnle hostname
ssh -o BatchMode=yes winad-kuhnle whoami
nc -vz -G 5 192.168.1.14 22
nc -vz -G 5 192.168.1.14 5985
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

If `Kuhnle` is confirmed domain-joined and intended to follow the established model:

- local `win-kuhnle` alias remains available as break-glass
- domain `winad-kuhnle` alias uses `format\Administrateur`
- domain SSH access goes through the `SSH Admins` AD group
- `sshd` and `WinRM` are `Automatic` and `Running`
- SSH `22` and WinRM `5985` firewall access is scoped to:
  - `192.168.1.73`
  - `192.168.113.2`

## Files

- [maintenance-log.md](maintenance-log.md): ongoing maintenance history
