# November 29 Maintenance Round

Target: production `format-cloud-1` via `hetzner-cloud-1`. All 24 Swarm
services were 1/1 before and after. No failed systemd units or dpkg audit
findings. SSH remains key-only; UFW, Fail2ban, AppArmor and cron are active.
Root filesystem: 52% used, about 70 GB free. Available memory: about 10 GiB.

## Host Packages

- Refreshed APT and simulated the standard upgrade: 20 upgrades, no additions
  or removals. Applied only `distro-info`, `python3-distro-info` (both
  `1.7ubuntu0.1`) and `libsqlite3-0` (`3.45.1-1ubuntu2.11`), with no
  automatic service restarts requested.
- Initially left 17 upgrades pending (Docker Engine/CLI/plugins/rootless extras,
  systemd/udev and snapd). Docker was `29.9.3`; candidate `29.10.1`.
  Ubuntu already installed `6.8.0-151-generic` (reboot marker also names
  linux-base). The running kernel was still `6.8.0-149-generic`.
- No Docker daemon restart or reboot in the first pass. The approved second
  pass below completed the package work and reboot. No autoremove or prune.

### Approved Host Update And Reboot

- Confirmed all 24 services were 1/1, Duplicati was idle with no queued
  tasks, and the November 28 dumps/archive passed gzip checks before updating.
  Applied the 17 remaining upgrades with no additions or removals. Docker
  Engine/CLI `29.10.1`, Compose `5.8.1`, Buildx `0.39.1`, systemd
  `255.4-1ubuntu8.19`, and snapd `2.78+ubuntu24.04` are installed.
- Requested the reboot at 17:33:43 UTC (18:33:43 CET); SSH returned at
  17:34:18 UTC. Running kernel `6.8.0-151-generic`, boot ID
  `b704f402-56ac-4258-aa1c-19ae0079801a`. No pending upgrades, reboot
  marker, dpkg findings, or failed systemd units after boot. Docker, cron,
  AppArmor, UFW and Fail2ban are active.
- The Docker restart temporarily left several tasks unready and some task
  history reported network sandbox rejections. After reboot, the node was
  Ready/Active/Leader and all 24 services converged to 1/1 without changing
  their image references. All four configured container health checks passed
  (MariaDB, PePs MySQL/web, Vaultwarden).
- Both Chargy roots redirected to `/auth/login` and returned 200 at origin
  and publicly; Horizon was running, no file-based maintenance markers were
  present, and both Redis instances answered PONG. Portainer's origin status
  API reported `2.45.4`, Cloudflared registered four connections, and Duplicati
  reported Running/idle with the next run unchanged at 18:30 UTC (19:30 CET).
  Final public routes returned expected 200/301/302 statuses, including PePs
  `/up`. No authenticated workflows or new backup/restore were run.
- Upgrade log and pre-reboot package, boot and service image snapshots are
  under `/root/maintenance-20261129/`.

## Container Updates

| Service | Before | After | Published image digest |
| --- | --- | --- | --- |
| Traefik | 3.7.19 | 3.7.20 | `sha256:8301d6f60957a422f98918aacf2b01482abde3e74ead3719aabdb7c64045fe28` |
| Cloudflared | 2026.11.0 | 2026.11.2 | `sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6` |
| Portainer CE | 2.45.3 | 2.45.4 LTS | `sha256:18616fff2998f8ca0e8ebe7f028658ae1682859cf43f212f81a849c1093ad639` |
| Portainer Agent | 2.45.3 | 2.45.4 LTS | `sha256:481254e877ca278b8d6e4ffd37e352ee221fbf712dfb4635edf93c6378ae8c35` |

- Applied the [Traefik security patch](https://github.com/traefik/traefik/releases/tag/v3.7.20)
  without moving to 3.8. Runtime version and seven origin routes matched
  expectations. Cloudflared reported its new version and four registered
  tunnel connections. Saved Portainer stack ID 26 was reconciled to the new
  Cloudflared tag; the image-only diff and Compose validation passed.
- Portainer's status API reported 2.45.4 and server/agent image IDs matched.
  [The release](https://github.com/portainer/portainer/releases/tag/2.45.4)
  tightens non-admin access to shared networks, which can affect later stack
  redeploys. No authenticated management operation was exercised.
- Root-only gzip-verified rollback archives in `/root/maintenance-20261129/`:
  `traefik-certificates-171226.tar.gz` and
  `portainer-before-2.45.4-171412.tar.gz` (cold archive, nested backups excluded).
  Previous images were not pruned.
- Vaultwarden remains `1.37.5`. Redis stays on `7.4.12`; MariaDB remains
  `11.8.9`. Both FLOC and PePs MySQL now report `8.4.13`; no DB or Redis
  redeploy was performed in this round.

## Duplicati And Synology

- Verified the saved job still pins the previously trusted Synology Ed25519
  key and does not accept arbitrary fingerprints. First scheduled run after
  the pin (November 15, operation 304) and latest completed run (November 28,
  operation 317) both report Success, zero warnings/errors, and verified
  remote manifests. Latest run: 18:30:00–18:35:36 UTC (19:30–19:35 CET).
- Both filesets catalog same-day MariaDB and PePs SQL dumps and a Portainer
  archive. For November 28 all three local files passed gzip integrity and
  their byte lengths matched the catalog. This was not a new restore test.
- Kept the scheduled 18:30 UTC job, retention, and Duplicati `2.4.1.0`
  unchanged. [2.4.1.1](https://github.com/duplicati/duplicati/releases/tag/v2.4.1.1_stable_2026-11-25)
  is available and changes how unreadable sources affect the job. Review
  source readability and test the upgrade with a stopped-state backup
  before changing production.

## Application Follow-Up

- Live TIM contains Twig `3.30.0` and Slim `4.15.3`. TIM's local production
  Composer audit reported nine new Twig findings; plan
  [Twig 3.31.1](https://symfony.com/blog/twig-3-31-1-released) or later,
  verifying the applicable features and keeping Slim and Firebird intact.
- Live FLOC `v3.0.13`, both Chargy `2.3.3` and PePs use Symfony components
  below the November security releases. FLOC and PePs report HTTP Kernel
  and Routing `8.1.11` / Mailer `8.1.10`; Chargy reports `7.4.23` /
  Mailer `7.4.22`. FLOC and Chargy local production Composer audits each
  reported five Symfony findings. Target
  [8.1.12](https://symfony.com/blog/symfony-8-1-12-released) or
  [7.4.24](https://symfony.com/blog/symfony-7-4-24-released), as appropriate,
  with a lockfile audit and tested application builds. FLOC and Chargy
  remain operator-deployed. Advisory version matches do not prove that an
  affected feature is reachable.
- Running PHP versions remain `8.3.36`, `8.4.27` and `8.5.12`. The
  [November PHP releases](https://www.php.net/releases/) publish
  `8.3.37`, `8.4.28` and `8.5.13`; no runtime rebuild was performed.
- Final public probes returned expected 200/301/302 responses, including
  PePs and the Access-protected admin routes. One PePs public probe made
  around the ingress restart returned 521; subsequent checks returned 302.
  Public responses do not verify authenticated workflows.
