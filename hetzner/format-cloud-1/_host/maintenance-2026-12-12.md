# December 12 Maintenance Round

Target: production `format-cloud-1` via `hetzner-cloud-1`. All 24 Swarm
services were 1/1 before and after the round. The manager was Ready/Active/Leader.
No failed systemd units or dpkg audit findings. UFW, Fail2ban, AppArmor, and
cron were active. Root filesystem: 55% used, about 66 GB free.

## Host Packages

- Refreshed APT and initially applied only `tmux` (`3.4-1ubuntu0.3`), with
  no new packages or removals. Held Docker and the reboot for approval.
- Before the approved outage, Docker was `29.10.1` and the running kernel
  was `6.8.0-151-generic`. The reboot marker named installed kernel
  `6.8.0-155-generic`, libc6, dbus, and linux-base.

### Approved Host Update And Reboot

- Confirmed Duplicati was idle, the December 11 backups passed gzip integrity
  checks, and all 24 services were 1/1. Installed all seven remaining
  standard upgrades with no additions or removals: Docker Engine/CLI/rootless
  extras `29.10.2`, containerd `2.4.3`, nftables/libnftables
  `1.0.9-1ubuntu0.2`, and QEMU guest agent `1:8.2.2+ds-0ubuntu1.20`.
- The package restart temporarily left Swarm tasks unready. Requested the
  reboot at 07:48:59 UTC (08:48:59 CET); SSH returned at 07:49:33 UTC.
  Running kernel `6.8.0-155-generic`; boot ID
  `a4e705b0-6149-4915-87db-6e69a5dcc836`. No reboot marker, failed systemd
  units or dpkg audit findings. UFW, Fail2ban, AppArmor, and cron are active.
  APT reports zero eligible upgrades and 13 phased updates left untouched.
- The Swarm manager returned to Ready/Active/Leader and all 24 services
  converged to 1/1 with unchanged image references. All four container
  health checks passed. Seven origin and 12 public HTTP probes passed,
  including both Chargy login pages and PePs `/up`. Both Chargy Horizon
  workers were running with no file-based maintenance flags; both Redis
  services answered PONG. Portainer reported 2.45.5 and Cloudflared registered
  four connections. No authenticated workflow was exercised.
- Duplicati was idle after reboot. The next scheduled backup is unchanged
  at 18:30 UTC (19:30 CET); its result has not been verified. No manual backup,
  restore, cleanup, application redeploy, or EC4 change was made during the
  outage. The upgrade log and pre-reboot snapshots are in
  `/root/maintenance-20261212/`.

## Container Updates

| Service | Before | After | Published image digest |
| --- | --- | --- | --- |
| Traefik | 3.7.20 | 3.7.22 | `sha256:35f381f250fd96d26d1147cd0a16142febfe80722d512eacaaf634ba19996918` |
| Cloudflared | 2026.11.2 | 2026.12.0 | `sha256:cfe98613e211b393c5dd7dfd7adc4d302a16d87d7601b5f193edf343cc1e0254` |
| Portainer CE | 2.45.4 | 2.45.5 LTS | `sha256:5511b5ce4f5d40edc4cacb639e1e901cb13483caebbe921fd8b2818bfe556d6a` |
| Portainer Agent | 2.45.4 | 2.45.5 LTS | `sha256:e6415d010372784d42693789b3d5f4931aa7d5edf9fa2fd3490755fedb0325da` |

- Reviewed the [Traefik migration notes](https://doc.traefik.io/traefik/v3.7/migrate/v3/#v3722)
  and stayed on 3.7. This includes the fix first shipped in 3.7.21 for
  [GHSA-h422-c34x-hh7w](https://github.com/traefik/traefik/security/advisories/GHSA-h422-c34x-hh7w).
  Runtime version and seven origin routes passed. Cloudflared registered four
  tunnel connections. The saved Cloudflared image in Portainer stack ID 26
  was updated as an image-only change and the Compose file validated.
- Portainer's origin status API reported 2.45.5 and both running image IDs
  matched. [2.45.5](https://github.com/portainer/portainer/releases/tag/2.45.5)
  tightens origin checks for authenticated console sessions; no authenticated
  console smoke test was performed.
- Root-only, gzip-verified rollback archives in `/root/maintenance-20261212/`:
  `traefik-certificates-074238.tar.gz` and
  `portainer-before-2.45.5-074333.tar.gz` (cold backup). Previous images
  were kept. No Vaultwarden, database, Redis, or Duplicati redeployment.
- Configured container checks passed for MariaDB, Vaultwarden, and PePs
  web/MySQL. Both Chargy login pages returned 200, both Horizon workers were
  running, and both Redis services answered PONG. Public paths returned
  expected 200/301/302 statuses including TIM's API version route, PePs
  `/up`, and the protected admin routes.

## Backup Verification

- FC1 Duplicati job 1: the first scheduled run after the November 29 reboot
  (operation 318) and December 11 (operation 330) both succeeded with zero
  warnings/errors. The December 11 verified remote fileset includes the
  same-day MariaDB dump, PePs dump, and Portainer archive. All three local
  files passed gzip tests and their sizes matched the catalog.
- Duplicati was running and idle; schedule remains 18:30 UTC (19:30 CET).
  The published [2.4.1.2 stable](https://github.com/duplicati/duplicati/releases/tag/v2.4.1.2_stable_2026-11-30)
  is available; retain 2.4.1.0 until the source-readability and rollback
  checks for the 2.4.1.1 behavior changes have been reviewed.
- Separately, EC4's first scheduled job after the exact Prometheus lock
  exclusion (November 29, operation 221) and December 11 run (operation
  233) both succeeded with zero warnings/errors. The exact filter is still
  present. No EC4 configuration change, manual backup, or restore test.

## Application Follow-Up

- Confirmed running TIM `1.0.1` with PHP `8.4.28`, Twig `3.31.1`, and Slim
  `4.15.3`; FLOC `v3.0.14` with PHP `8.5.13`; both Chargy `2.3.6` with
  PHP `8.3.36`. Local production-only Composer audits found no advisories
  in the TIM, FLOC, or Chargy working copies; not all were compared
  byte-for-byte to the deployed locks.
- PePs still runs `0.2.0`. The deployed Composer lock matched Git tag
  `v0.2.0` byte-for-byte. Its production audit reported Laravel, Symfony,
  Guzzle, CommonMark, and Carbon findings. Prioritize a separately tested
  PePs rebuild; this audit did not establish runtime reachability.
  No custom application release or redeploy was performed.
