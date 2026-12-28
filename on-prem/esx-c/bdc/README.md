# BDC Runbook

Starter runbook for the `BDC` VM on ESX-C.

Last updated: 2026-12-28

## Known State

- Current maintenance: see [December 28 post-restart verification](maintenance-log.md#2026-12-28---post-restart-verification). Both SSH aliases, domain controller health and inbound replication passed. No Windows software update was offered and the restart markers cleared. Targeted system-file cleanup was still running at the last check.

- VM name in vCenter: `BDC`
- Expected Windows hostname: `BDC`
- Expected IP from local SSH config: `192.168.1.4`
- Existing alternate SSH alias: `win-bdc`; November 29 session identity is `FORMAT\Administrateur`, not a separately verified local break-glass account.
- Expected domain-admin SSH alias: `winad-bdc`
- Expected SSH identity: `~/.ssh/windows-admin_ed25519`
- Role: confirmed backup domain controller and DNS server for `format.lu`; domain-critical.
- Verified live state: confirmed backup domain controller for `format.lu` on 2026-04-18.
- Previous round: see [December 12 inspection](maintenance-log.md#2026-12-12---maintenance-and-update-inspection). Both SSH aliases and five focused DC checks pass, as do all five PDC inbound replication contexts. C: 59.92 GiB free. Broad SSH remains enabled.
- November 29 baseline follows. See the December 12 log for current servicing, backup and event findings.
- Boot November 15 14:20:43 CET, build 20348.5870. Fresh scan offered zero updates; KB5131089/KB5131090 remain installed November 14. CBS/WU flags clear. C: 63.41/89.40 GiB free/total; disk and volume Healthy.
- Both aliases work as the same domain administrator. Five focused DC tests, SYSVOL/NETLOGON and all five inbound replication contexts pass. PDC time and 11 VSS writers healthy.
- Thirty-four non-empty rename strings: Edge 5, ESET 26, temporary 1, other 2. TiWorker/TrustedInstaller already present at preflight; sampled CPU idle. No installer, reboot, queue edit or policy change performed. WinRM Stopped/Disabled; broad SSH rule remains enabled alongside scoped rules.
- Primary and NAS4 copy tasks succeeded November 28; replication November 27, superseding November 14 backup-task failures. This is log evidence, not a restore test. ESX-C host/firmware state remains unverified.
- September 5 cleanup ended with a terminated task result; reclaimed space is unverified. The stopped task and profile were removed on September 13.

## Safety Rules

- Treat as critical identity infrastructure until proven otherwise.
- Do not reboot, demote, change DNS, change DHCP, change time sync, seize or transfer FSMO roles, edit SYSVOL, edit GPOs, or change replication topology without explicit confirmation and documented blast radius.
- Preserve existing local `win-bdc` break-glass SSH if it works.
- Verify `winad-bdc` only because it is already expected/configured locally.
- Do not make AD, GPO, replication, DNS, DHCP, or time-service changes from this host until current domain state is documented.

## First Discovery Checks

From the Mac, use non-mutating checks:

```sh
ssh -o BatchMode=yes win-bdc hostname
ssh -o BatchMode=yes win-bdc whoami
ssh -o BatchMode=yes winad-bdc hostname
ssh -o BatchMode=yes winad-bdc whoami
nc -vz -G 5 192.168.1.4 22
nc -vz -G 5 192.168.1.4 5985
```

On the server, prefer read-only PowerShell and built-in domain-controller checks:

```powershell
hostname
whoami
Get-ComputerInfo | Select-Object CsName,CsDomain,CsDomainRole,WindowsProductName,OsVersion
Get-Service DNS,DHCPServer,NTDS,DFSR,W32Time,Netlogon,sshd,WinRM
dcdiag /q
repadmin /replsummary
repadmin /showrepl
netdom query fsmo
nltest /dsgetdc:format.lu
w32tm /query /status
dfsrdiag pollad
```

Use care with output: record concise findings only, not sensitive logs or secrets.

## AD/DNS/DHCP Notes To Verify

- Whether `BDC` is a domain controller for `format.lu`.
- Whether it is Global Catalog.
- Whether it hosts DNS zones for `format.lu`.
- Whether DHCP is installed or active.
- Whether SYSVOL and NETLOGON shares are present.
- Whether AD replication with `PDC` is healthy.
- Whether time source and offset are sane for a domain controller.

## Files

- [maintenance-log.md](maintenance-log.md): ongoing maintenance history
