# December 18 Security Maintenance

Scope: production `format-cloud-1` via `hetzner-cloud-1`. All 24 Swarm
services were 1/1 at preflight and after maintenance. No failed systemd units
or dpkg audit findings. UFW, Fail2ban, AppArmor, and cron remain active.
No host reboot, Docker daemon restart, or database redeployment.

## Applied

| Component | Before | After | Published image digest |
| --- | --- | --- | --- |
| Traefik | 3.7.22 | 3.7.23 | `sha256:a403779c9b2fccbfb5f23155847e2d9ba316f452b695ca7652fb7598c442c502` |
| Cloudflared | 2026.12.0 | 2026.12.2 | `sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4` |
| Portainer CE | 2.45.5 | 2.45.6 LTS | `sha256:5f54937b7cd8db38d917f529153ad77bdd79752fc6beef9b34b45c6ef305ab9f` |
| Portainer Agent | 2.45.5 | 2.45.6 LTS | `sha256:ad0da6eb9c15136cbb31b4da6fd4cf0a28e47cdb37e2ed191f2be41af561c30d` |

- [Traefik 3.7.23](https://github.com/traefik/traefik/releases/tag/v3.7.23)
  includes three security fixes. Reviewed [migration notes](https://doc.traefik.io/traefik/v3.7/migrate/v3/#v3723)
  and stayed on 3.7. Seven origin smoke tests passed. No provider, router,
  or TLS policy was changed.
- [Cloudflared 2026.12.2](https://github.com/cloudflare/cloudflared/releases/tag/2026.12.2)
  includes a Go TLS update and enforces TLS 1.3 to the edge. All four tunnel
  connections registered. The saved Cloudflared stack at Portainer Compose
  ID 26 was updated to match; image-only change and Compose validation passed.
- [Portainer 2.45.6](https://github.com/portainer/portainer/releases/tag/2.45.6)
  includes access control and Go dependency fixes. The origin API reported
  2.45.6 and both running image IDs matched. Authentication workflows were
  not exercised.
- Applied the 13 now-eligible Ubuntu updates (GnuPG family and Landscape),
  without additions or removals. APT showed zero eligible updates afterward;
  no reboot marker. Running Docker remains `29.10.2`, containerd `2.4.3`,
  kernel `6.8.0-155-generic`.
- Cold Portainer and Traefik certificate archives passed gzip checks in
  `/root/maintenance-20261218/`:
  `portainer-before-2.45.6-125924.tar.gz` and
  `traefik-certificates-125814.tar.gz`. Previous images were retained.
- Four configured container health checks passed. Both Chargy Horizon
  workers were running and both Redis services answered PONG. Twelve public
  probes passed, including both Chargy login pages, TIM's API version route,
  Vaultwarden, PePs `/up`, and the protected admin redirects.

## PHP Security Follow-Up

- The [December 17 PHP releases](https://www.php.net/ChangeLog-8.php)
  include Apache fixes CVE-2026-151113 and CVE-2026-150630. TIM `1.0.3`
  already uses PHP `8.4.29`, FLOC `v3.0.17` uses `8.5.14`, and both
  Chargy `2.3.8` instances use `8.3.38`.
- NoLimits WordPress core is `7.2` on its live volume. Before the approved
  rollout, NoLimits and phpMyAdmin `5.2.3` used PHP `8.3.36` under Apache.
  Built same-application PHP `8.3.38` images with the local runtime-only
  Dockerfile (`php-runtime-20261218.Dockerfile`, not tracked in this round):

  | Candidate image (local only) | Verified image ID |
  | --- | --- |
  | `format-security/wordpress:6.9.4-php8.3.38-apache` | `sha256:8befc2d689dcf6fe6cfacfd72add8980eeafdc746d16d303fd86a5bb6f43d3d7` |
  | `format-security/phpmyadmin:5.2.3-php8.3.38-apache` | `sha256:d272d28f180168af81e1665346900be295386e8625ed67e578719288b7ed400c` |

  Compared build flags and ABI with the official amd64 Trixie donor; checked
  the PHP.net source checksum, CLI module lists, Apache config, linked
  libraries, and isolated Apache HTTP reporting `8.3.38`. No production
  volumes were used by the tests. The gzip-verified image archive is at
  `/root/maintenance-20261218/php-8.3.38-candidates.tar.gz`, SHA-256
  `a3e333433d8ef0d68e39310796593f3143ff763171ad0669df85890b5b37e1cf`.
- PePs still runs `0.2.0`, PHP `8.5.12`, and Laravel `13.39.0`.
  The deployed Composer lock matched Git tag `v0.2.0` byte-for-byte.
  The production audit returned 79 advisories across Laravel, Symfony and
  other packages; it did not test which features are reachable. Prioritize a
  separately tested PePs security release with PHP `8.5.14` or later.

### Approved PHP Rollout

- Deployed NoLimits first. Verified PHP `8.3.38`, the Apache PHP module,
  unchanged WordPress core `7.2`, and an authenticated database `SELECT 1`
  from the WordPress container. Origin and public routes showed the
  expected apex redirect, home page 200, XML-RPC 403 and REST user listing
  401. The public login route still redirects to Cloudflare Access.
- Deployed phpMyAdmin only after the NoLimits checks passed. Verified PHP
  `8.3.38`, Apache, `mysqli`, `uploadprogress`, the login page at origin,
  and TCP connectivity to MariaDB. The public route still redirects to
  Cloudflare Access. No authenticated phpMyAdmin login was attempted.
- Only the images and image labels changed in the two Swarm service
  definitions. All 24 services finished 1/1; neither new app task logged a
  PHP fatal or parse error in the startup sample. No app data, database,
  network or access policy change was made.
- Cold-archived Portainer, reconciled saved Compose IDs 4 and 2, validated
  both files and verified Portainer 2.45.6 recovered. Rollback files are in
  `/root/maintenance-20261218/php-rollout/`, including the two pre-change
  service specifications and `portainer-before-php-130636.tar.gz`.
  The prior local `8.3.36` images remain available for temporary rollback
  but lack the December PHP fixes.

## Other Security Findings And Backups

- Ubuntu's [CVE-2026-139281 tracker](https://ubuntu.com/security/CVE-2026-139281)
  still lists the 24.04 generic kernel as vulnerable with a fix in progress.
  The configured repository candidate remains the running `6.8.0-155`
  kernel. The host has a global-scope IPv6 address; there was no live exploit
  test and no network policy change. Track the Ubuntu fix and review upstream
  perimeter controls separately.
- Both Redis `7.4.12` services have no published Swarm ports. Their running
  image digest is `sha256:c5d34a98396a4775e223c74e929162c35c5a2182901ba26b50ade939941ce14b`
  (image metadata dated November 5). Reviewed the
  [December Redis supply-chain notice](https://redis.io/blog/security-incident-redis-development-systems-122026/);
  vendor findings are not a local attestation. No image refresh or port
  change was made. Vaultwarden remains at upstream stable `1.37.5`.
- The December 12 post-reboot run (operation 331) and December 17 Synology
  backup (operation 336) both succeeded with zero warnings/errors. The
  December 17 verified fileset includes the same-day MariaDB dump, PePs dump,
  and Portainer archive. All three local files passed gzip tests and their
  lengths matched the catalog. No restore was attempted; Duplicati remains
  on `2.4.1.0`, with its 18:30 UTC (19:30 CET) schedule unchanged.
