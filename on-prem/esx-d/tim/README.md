# TIM Runbook

Runbook for the `Tim` VM on ESX-D.

Last updated: 2026-12-18

## Known State

- VM name in vCenter: `Tim`
- Expected Windows hostname: `TIM`
- Expected IP from local SSH config: `192.168.1.12`
- Expected SSH aliases: `win-tim`, `winad-tim`
- Role: TiM, Firebird, DSKnet V2 (HTTP 80) and Datafox receiver (HTTP 81).
- `DSKApache` loads PHP 8.2.37 from `C:\DSK\WebSrv24_php82\PHP8`.
  This is separate from the [public TIM container](../../../hetzner/format-cloud-1/format-dsk/README.md).
- For PHP checks and recovery, see the December 18 [maintenance entry](maintenance-log.md#2026-12-18---dsk-php-security-update).

## First Checks

```sh
ssh win-tim hostname
ssh winad-tim hostname
```

```powershell
hostname
whoami
Test-ComputerSecureChannel -Verbose
Get-Service sshd,WinRM
Get-Volume
```

Record verified facts in [maintenance-log.md](maintenance-log.md).

