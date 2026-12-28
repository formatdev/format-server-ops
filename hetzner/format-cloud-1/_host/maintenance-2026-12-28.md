# December 28 Maintenance

Scope: `format-cloud-1` via `hetzner-cloud-1`. The initial inspection and
host package updates did not restart workloads. The later approved reboot
and three rollouts are recorded below. No restore or backup policy change.

## Host Updates

- Refreshed APT and applied `sudo` `1.9.15p5-3ubuntu5.24.04.6`,
  `linux-image-virtual` `6.8.0-163.163`, and the corresponding kernel image
  and modules. No removals; no pending APT upgrades or `dpkg --audit` findings.
- Running `6.8.0-155-generic` is unchanged. The new image and initramfs were
  generated, GRUB includes `6.8.0-163-generic`, and the previous kernel remains
  available. Reboot is still required for the kernel and the December 26 libc
  update; affected daemon restarts were deferred. Ubuntu lists the critical
  [CVE-2026-139281](https://ubuntu.com/security/CVE-2026-139281) as fixed in
  `6.8.0-163.163` for Ubuntu 24.04. Installing it alone does not activate the fix.
- Docker `29.10.2` and containerd `2.4.3` match their configured APT candidates.
  No failed systemd units. UFW, Fail2ban, AppArmor and cron are active; SSH
  remains key-only. Root filesystem was 62% used before maintenance.

## Service And Backup Checks

- 24/24 Swarm services at 1/1, four passing container health checks, and
  unchanged container IDs. Eight public checks returned HTTP 200 and five
  protected routes returned the expected HTTP 302. Both Chargy Horizon
  workers were running and both Redis services replied `PONG`.
- PePs `0.3.0` is live on all five app roles and set explicitly in the
  saved Portainer YAML. Read-only deployment verification passed with mail
  test mode still enforced. Chargy `2.4.0`, Floc `v3.0.18`, and the two
  timesheet apps match the checked registry tags. PePs, Chargy and Floc had
  successful build or release workflows for the running revisions. No new
  dependency audit was run in this round.
- Duplicati's December 26-28 Synology operations (345-347) finished with zero
  warnings/errors. Operation 347 finished at 18:54 UTC. Its catalog includes
  the December 28 MariaDB dump, PePs dump and Portainer archive with matching
  lengths. All three local gzip files passed integrity checks. No independent
  off-site restore was attempted.

## Stack Findings Before Rollout

| Workload | Running | Candidate / next action |
| --- | --- | --- |
| Vaultwarden | `1.37.5` | [1.38.0](https://github.com/dani-garcia/vaultwarden/releases/tag/1.38.0) is published and includes two security fixes plus changes to account recovery and minimum client versions. Back up the vault and check client compatibility before rollout. |
| PePs MySQL | RPM `8.4.13-1.el9` | [8.4.13.1](https://dev.mysql.com/doc/relnotes/mysql/8.4/en/news-8-4-13-1.html) is a critical security patch. Compare/pin the reviewed image digest and schedule a database rollout after a fresh dump. Floc already runs RPM `8.4.13.1-1.el9`; `mysqld --version` prints `8.4.13` in both containers. |
| Shared MariaDB | `11.8.9` | [11.8.10](https://mariadb.com/docs/release-notes/community-server/11.8/11.8.10) is available on Docker Hub with security and InnoDB fixes. Schedule separately and check dependent applications. |
| Duplicati | `2.4.1.0` | [2.4.1.2](https://github.com/duplicati/duplicati/releases/tag/v2.4.1.2_stable_2026-11-30) is available on Docker Hub with restore and catalog repair fixes. Back up the job config and test an isolated restore after upgrading. |
| Traefik | `3.7.23` | Current `3.7` registry tag resolves to the same amd64 image config as the running task. [3.8.3](https://github.com/traefik/traefik/releases/tag/v3.8.3) is a separate minor upgrade; the [December advisory](https://github.com/traefik/traefik/security/advisories/GHSA-7vpc-68c2-vjw4) lists both versions as patched. |
| PePs app | `0.3.0` | `0.4.0` is published as a [prerelease](https://github.com/formatdev/PePs/releases/tag/v0.4.0). Leave production on `0.3.0` pending an explicit rollout. |

Portainer `2.45.6 LTS` and Cloudflared `2026.12.2` remain the latest vendor
releases checked. The exact Redis `7.4.12-alpine3.21` tag still matches the
deployed digest. PHP runtimes match the December 17 patch levels on their
respective branches: `8.3.38` (NoLimits/phpMyAdmin), `8.4.29` (TIM), and
`8.5.14` (PePs, Chargy, Floc). NoLimits live WordPress core remains `7.2`.
The upstream phpMyAdmin `5.2` image now also contains PHP `8.3.38`; validate
its Apache configuration, modules and connectivity before replacing the
local runtime-patched build.

## Approved Reboot And Sequential Rollout

- Rebooted at 21:09 UTC. New boot ID, kernel `6.8.0-163-generic`, no reboot
  marker, no failed systemd units. All 24 services and four container health
  checks recovered before starting the database and vault rollouts.

| Workload | Running after rollout | Pinned manifest digest |
| --- | --- | --- |
| PePs MySQL | `8.4.13.1-1.el9` (RPM) | `sha256:40cbe63f35f4ebcf8261d4bf3eceabce8a7d0043fef38b36315206a0c91a60ea` |
| Vaultwarden | `1.38.0`, Web Vault `2026.11.5` | `sha256:56a42f2a8c00a9cdc4ba9e4bcbbe752799d2fa602544b380aa487ca1013ff950` |
| Shared MariaDB | `11.8.10-MariaDB-ubu2404` | `sha256:2b25eed044d8a905fc485627cd479a424b44561ae5f5a39b63cc3e89edbb20d8` |

- PePs: took a fresh transaction-consistent dump. Three queue workers briefly
  restarted while MySQL was unavailable, then stabilized without failed jobs.
  The web and scheduler tasks were not replaced, all app roles stayed on
  `0.3.0`, and the read-only deployment check, `/up` and `/login` passed.
- Vaultwarden: stopped only its service to create a cold data archive. SQLite
  `quick_check` passed before and after; user, cipher, organization and
  attachment counts matched. Public signup remains disabled and the admin
  token remains hashed. No organization policies were enabled before the
  update; no configuration settings were changed. The origin 404 during
  route discovery cleared and public `/` and `/api/config` returned 200.
  The operator confirmed authenticated login and client sync after the
  upgrade. Startup reported deprecated icon-blocking settings; review them
  separately.
- MariaDB: took a locked all-databases SQL dump because the instance has both
  InnoDB and MyISAM tables, then archived the stopped data directory. Before
  and after checks reported 412 tables OK and zero other results. Both Chargy
  instances and NoLimits successfully ran authenticated read-only queries
  against `11.8.10`. MariaDB still publishes no ports.
- Cold-archived Portainer, synchronized only the saved image fields for stack
  IDs 27, 11 and 1, validated the Compose files, and verified the origin status
  API on `2.45.6`. No application tasks were restarted by the Portainer sync.
- Final verification at 21:18 UTC: 24/24 services, four passing health checks,
  both Chargy Horizon workers running, both Redis services returning PONG,
  four Cloudflared registrations, and all 13 public/protected route checks
  passing. The daily backup schedule was not changed.

Gzip-verified rollback files are in the root-only directory
`/root/maintenance-20261228-rollout.RZ9kx8/`:

- `peps-before-mysql-8.4.13.1-20261228T211153Z.sql.gz`
- `vaultwarden-before-1.38.0-20261228T211413Z.tar.gz`
- `mariadb-11.8.9-before-20261228T211655Z.sql.gz`
- `mariadb-cold-before-11.8.10-20261228T211655Z.tar.gz`
- `portainer-before-image-pins-20261228T211818Z.tar.gz`

Previous images and specifications were retained. No restore was performed.
Before a data rollback, preserve the current data and review compatibility;
do not blindly start an older image on a newer on-disk schema.
