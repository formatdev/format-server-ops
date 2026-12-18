# format-dsk On format-cloud-1

This runbook documents the `format-dsk` custom app stack hosted through Portainer on `hetzner-cloud-1`.

## Live Services

- stack: `format-dsk`
- TIM service: `format-dsk_tim`
- TIM hostname: `dsk-tim.format.lu`
- TIM image: `format-security/format-dsk-tim:1.0.3`
- PHP `8.4.29`, Twig `3.31.1`, Slim `4.16.1`, Slim PSR-7 `1.8.2`,
  verified 2026-12-18
- Registry release: `esst/format-dsk-tim:1.0.3` at
  `sha256:eb124cc7dbb72fe4c8fba0118dc4a738dffc103a67831f03983ce85cb8a307c1`.
  The Swarm host uses a local copy of this exact image. Load the recovery
  archive before scheduling TIM on any replacement node until registry read
  access is available there.
- backend port: `80`
- reverse proxy: Traefik on external Docker network `proxy`

## Current Status

- `format-dsk_tim` remains live and routed at `https://dsk-tim.format.lu/`.
- `format-dsk_pm` is intentionally disabled and is no longer present as a live
  Swarm service.
- Public DNS for `dsk-pm.format.lu` was removed when PM was disabled.

## Version Check

TIM uses the published `1.0.3` build from DSK commit `05e0115`, transferred to
the host and verified by image ID. Keep the `1.0.2` local image and the
pre-change Compose file for rollback. See [maintenance-log.md](maintenance-log.md).

Source repo:

- local path: `/Users/czibulapeter/Documents/GitHub/dsk`
- remote: `https://github.com/formatdev/dsk.git`

## Dependency Freshness Check

The live TIM application is built from `tim-v3/Dockerfile`, whose base is PHP
8.4 Apache on Debian Bookworm. Check patched upstream availability before the
next regular build:

```bash
cd /Users/czibulapeter/Documents/GitHub/dsk
docker buildx imagetools inspect php:8.4-apache-bookworm
```

The older `tim/docker/Dockerfile` builds the legacy TIM tree. The published TIM
image uses `tim-v3/Dockerfile`. PM remains disabled.

Audit application dependencies from the active API path rather than the legacy
`tim/` directory:

```bash
cd /Users/czibulapeter/Documents/GitHub/dsk/tim-v3/API
composer audit --locked
```

The December 12 locked audits for `tim-v3/API` and legacy `tim/` both reported
no advisories. That round also applied upstream security fixes confirmed in the
Slim, Slim PSR-7 and FPDI release notes.

## Maintenance Checklist

1. Confirm `format-dsk_tim` is running `1/1`.
2. Confirm whether `format-dsk_pm` is intentionally disabled or expected to be
   live before treating its absence as a fault.
3. Record the live image tag and digest for `format-dsk_tim`, plus the PM image
   only if the PM service is enabled.
4. Record the current source repo commit.
5. Run the base-image freshness commands above and record whether updates are available.
6. Compare the live image with Peter's latest accepted build.
7. Check the TIM home page and `/API/dsknet/versionText`. Check PM routing
   only when PM is enabled.
8. Review logs for frontend errors, API failures, auth failures, and missing assets.
9. Confirm whether the live service has persistent data or depends on external APIs.
10. If updating, test the live TIM route before closing the maintenance window.
11. Record all results in [maintenance-log.md](/Users/czibulapeter/Documents/GitHub/format-server-ops/hetzner/format-cloud-1/format-dsk/maintenance-log.md).

## Files

- [stack.example.yml](/Users/czibulapeter/Documents/GitHub/format-server-ops/hetzner/format-cloud-1/format-dsk/stack.example.yml)
- [maintenance-log.md](/Users/czibulapeter/Documents/GitHub/format-server-ops/hetzner/format-cloud-1/format-dsk/maintenance-log.md)
