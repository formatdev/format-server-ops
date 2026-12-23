# format-dsk Maintenance Log

## 2026-12-23 - TIM 1.0.4 deployment

- On arrival, TIM was 0/1 and the origin returned 404. The update to the
  unavailable local `:latest` tag was paused. Restored 1.0.3 first and
  confirmed both routes responded before switching to 1.0.4.
- Transferred the published amd64 image by digest. The running image ID
  matches the manifest config `sha256:f52a8e4a62d002dd689c32fc152d8eb14007bd54a246204c03f457e1d72088ea`.
  Portainer stack 8, the Swarm service and its image label now reference
  `format-security/format-dsk-tim:1.0.4`. PM and Windows were unchanged.
- Brief origin 404s during routing convergence, then three consecutive
  successful home and API version probes. Public HTML, CSS, JS and API
  version returned 200. All 24 services ran 1/1. No TIM restarts or startup
  errors. Apache syntax, PHP module parity, both Firebird drivers and a
  read-only database query passed. No user login or pointage was attempted.
- Protected directory `/root/dsk-tim-1.0.4.okAmPWGW/` holds
  service snapshots, Compose versions and the gzip-tested 1.0.4 archive
  (SHA-256 `f1e8a6aab156a17940303a5292436917f7ca2c87a131487e1cc61ab015bcecd5`).
  Retained the local 1.0.3 image and verified its December 18 archive
  checksum and gzip integrity. For emergency rollback restore `compose.103.yml`
  to Portainer stack 8 and switch only TIM and its stack image label to
  `format-security/format-dsk-tim:1.0.3` without pulling. Recheck both
  routes after convergence. Do not restore `compose.initial.yml` (`:latest`).

## 2026-12-23 - TIM and PM 1.0.4 security release (publication only)

- DSK commits `39c65d2` and `7d9bd05` updated 11 TIM API packages and
  three legacy TIM packages. Slim 4.16.3, PSR-7 1.9.0 and Twig 3.32.1
  resolved nine Composer advisories (three high). Updated the middleware
  to use the standard User-Agent header required by PSR-7 1.9. Both locked
  audits and strict validations passed. Dependabot alerts were disabled.
- Refreshed and pinned the PHP 8.4.29 Apache Bookworm base, verified the
  Firebird extension revision and required libexpat1 2.5.0-1+deb12u6 or
  newer. Removed Git and build dependencies after compiling the drivers.
  Updated pinned Actions and retained manual dispatch only.
- Local amd64 builds, PHP lint on shipped files, Apache, both Firebird
  drivers, TIM home and API version, PM version, header handling, Twig
  escaping, legacy PDF roundtrip, Compose validation and actionlint passed.
  Excluded non-runtime vendor tests and a PHP 8-incompatible code sniffer.
- [Manual workflow](https://github.com/formatdev/dsk/actions/runs/51279037148)
  published both 1.0.4 images at commit `7d9bd05`. Pulled each by digest,
  verified the amd64 manifests and repeated lint and smoke checks offline.
  - `esst/format-dsk-tim:1.0.4`: `sha256:6deb0c43696c9a9dc9378a6fd9a64c16585a8097516b6ab803b4dc1234c6e0df`.
  - `esst/format-dsk-pm:1.0.4`: `sha256:fc1c45c1e6f817445bd9cfafc705ce5d6d1b5c0647d6e928900d4055f81b76af`.
- Docker Scout reported no available package fixes on either published image.
  Each had 250 findings (3 critical, 30 high, 49 medium, 165 low, 3 unknown).
  Critical package alerts were Perl CVE-2026-151128 and CVE-2026-151129
  and Firebird CVE-2026-40342. The images contain Firebird client libraries,
  not the database server. Assess server exposure separately.
- Retire.js flagged Angular 17.3.5 and PDF.js 2.16.105 in the compiled TIM
  assets. Obtain a patched vendor frontend. Legacy TIM also bundles older
  jQuery, Moment and PDF.js. PM uses a separate Slim 2.6.3 copy. Review
  compatibility before any framework major upgrade or PM reactivation.
- Production check: TIM 1.0.3 at 1/1, public home and version HTTP 200.
  PM disabled. No deployment, stable tag change or Windows update.
  Verify authenticated workflows after a separately approved rollout.

## 2026-12-18 - TIM 1.0.3

- Applied the December 17 [PHP 8.4.29 security release](https://www.php.net/releases/8_4_29.php)
  to DSKnet V3 on the self-hosted Linux stack. [DSK 05e0115](https://github.com/formatdev/dsk/commit/05e011501cc7b96e5fe6737f321396965cd0e27d)
  pins the official Bookworm Apache base. Both locked Composer audits were
  clear. Packagist flagged the workstation Composer version for an update.
- [Manual TIM workflow](https://github.com/formatdev/dsk/actions/runs/50280038624)
  published `esst/format-dsk-tim:1.0.3` at
  `sha256:eb124cc7dbb72fe4c8fba0118dc4a738dffc103a67831f03983ce85cb8a307c1`.
  The host's registry pull was denied. Transferred the digest-pinned image
  from the authenticated workstation. Its amd64 config digest matches the
  live image ID `sha256:c0dd3da5febeac368729e9ebdc0c9da58261aa31ffe77a0142388acdf4919b50`.
- Isolated HTTP probes on the candidate and the published image confirmed
  PHP 8.4.29 through Apache and both Firebird drivers. Module comparison,
  Twig escaping and the API version response passed.
- The first origin check returned 404 and triggered rollback to 1.0.2.
  The second rollout passed three consecutive checks. Swarm runs 1/1
  and Portainer Compose ID 8 references `format-security/format-dsk-tim:1.0.3`.
  Both public and origin home and API version routes returned 200.
  Testing covered unauthenticated routes only.
- Protected pre-change Compose and service files are in
  `/root/dsk-tim-1.0.3.AvGMxgZE/`. Gzip-verified release archive
  `/root/dsk-tim-1.0.3.841UyAR1/format-dsk-tim-1.0.3.tar.gz` has SHA-256
  `b567cb9895a94858000403d5655b666d82ad6b38a0cf72bd0d12fad1b757f583`.
  The retained local 1.0.2 rollback image predates the December PHP fix.
- PM is disabled on this stack. Once VPN access was restored, the separate
  [Windows TIM server](../../../on-prem/esx-d/tim/maintenance-log.md#2026-12-18---dsk-php-security-update)
  serving DSKnet V2 and Datafox was updated from PHP 8.2.18 to 8.2.37.
  No separate PM virtual host was enabled there.

## 2026-12-12 - TIM 1.0.2

- DSK commit `ce13299` updates Slim to `4.16.1`, Slim PSR-7 to `1.8.2`
  and legacy TIM FPDI to `2.6.11`. Upstream release notes identified
  security fixes while both Composer audits reported no advisories.
  The published PHP 8.4 Bookworm base digest still matched the pinned digest.
- Composer validation, PHP lint and the legacy PDF generation and parsing
  smoke test passed. Apache, Twig, both Firebird drivers and the API version
  endpoint passed in the isolated TIM build and the exact published image.
- [Manual TIM workflow](https://github.com/formatdev/dsk/actions/runs/48948346783)
  published `esst/format-dsk-tim:1.0.2` at
  `sha256:f13506904fae7762f988c4dc11145c1f7d651c3c1fc4017050cee6010e5b5e77`.
  The authenticated workstation pulled and transferred the amd64 image
  after the Swarm host's direct pull was denied. The imported image ID matched
  the registry manifest's config digest
  `sha256:76289194565ceb797839871d6c13a53379038ca94ad0856d5641362d6a58635d`.
- Swarm runs TIM at 1/1 from `format-security/format-dsk-tim:1.0.2`.
  Portainer Compose ID 8 uses the same local tag. The home page and API
  version endpoint returned HTTP 200 on the origin and public routes.
  PM is disabled. Authenticated Firebird workflows were outside the smoke test.
- Protected recovery directory on the host: `/root/dsk-tim-1.0.2.odq1G22g`.
  It contains the prior service specification, prior Compose file and
  gzip-tested `format-dsk-tim-1.0.2.tar.gz` (SHA-256
  `d3171c696955402c86949e12b4f3114c689d9c405351b785aac0a2f3aa83f806`).
  To roll back, restore the saved TIM image reference and redeploy the
  retained `format-security/format-dsk-tim:1.0.1` local image.

## 2026-12-06 - TIM 1.0.1

- DSK commit [32cdeb6](https://github.com/formatdev/dsk/commit/32cdeb6d10375cc7987bf39bcff15db065f68e3f)
  pins PHP `8.4.28` on Bookworm and updates Twig to `3.31.1` for nine
  advisories. Legacy TIM FPDI moves to `2.6.10` for CVE-2026-45802.
  Both locked audits, Composer validation, PHP lint and the legacy PDF smoke
  test passed.
- [Manual TIM workflow](https://github.com/formatdev/dsk/actions/runs/47679144562)
  published `esst/format-dsk-tim:1.0.1` at
  `sha256:bb5454fa75d09a938eb04fce3ab45f84546ef17ef6c42d8f83986aaec123c24a`.
  The host was denied a direct Docker Hub pull. The authenticated workstation
  pulled the registry digest and transferred the amd64 image. The imported
  image ID matched the registry manifest's config digest
  `sha256:4296aec1bbee399c01346b40cd5028eef78f6a2f39ead6984321fadbeb505612`.
- Apache config, PHP modules, Firebird drivers, Twig escaping and the
  unauthenticated API version route passed in isolation. Swarm runs
  `format-dsk_tim` at 1/1 from `format-security/format-dsk-tim:1.0.1`;
  Portainer Compose ID 8 uses the same local tag. The origin and public root
  and API version routes returned HTTP 200 after rollout. PM is disabled.
  Authenticated Firebird workflows were outside the smoke test.
- Protected recovery directory on the host: `/root/dsk-tim-1.0.1.18Q7GgUv`.
  Contains the prior service specification, prior Compose file and gzip-tested
  `format-dsk-tim-1.0.1.tar.gz` (SHA-256
  `ff2a11c3eb0e5ed120510db4066713a2e48b5fd46e2cbf817fe87347be66c999`).
  To roll back, use the retained November 15 local image
  `format-security/format-dsk-tim:1.0.0-php8.4.27-twig3.30.0-slim4.15.3`
  and restore the saved TIM image reference. That image predates the December
  security fixes.

## 2026-11-15 - Slim Security Patch

- Updated Slim `4.15.1` to `4.15.3` in TIM source and the deployed image.
  The locked Composer audit and HTML error escaping regression check passed.
- Verified the live version, both TIM routes, and the saved Portainer stack.
  PHP, Twig, Firebird modules and PM status are unchanged.
- [Verification and rollback record](../_host/maintenance-2026-11-15.md#tim-slim-patch).

## 2026-11-15 - Twig Security Patch

- Updated Twig `3.24.0` -> `3.30.0` in active TIM source and the deployed
  local image, addressing CVE-2026-46633. No remaining Twig audit finding;
  Slim remains a separate follow-up.
- Retained PHP `8.4.27` and Firebird extensions. Isolated rendering and
  Apache tests passed. Live TIM `1/1`, public/origin `200`; PM unchanged.
- Cold-archived Portainer, reconciled saved TIM reference and validated
  Compose. Verified a recovery archive of the patched image.
- [Build, verification, and recovery details](../_host/maintenance-2026-11-15.md#tim-twig-patch-and-isolated-restore-follow-up).

## 2026-10-31 - End-Of-Month Maintenance

- Local-only patched TIM image retained; live PHP `8.4.27`, service `1/1`,
  public and origin `200`. Verified recovery image archive gzip integrity.
- Active build source `tim-v3/API` Composer audit has Slim/Twig advisories,
  including critical Twig CVE-2026-46633. Review deployed package versions and
  template trust boundaries; no production exploitability claim is made.
  The initial medium FPDI result was from legacy `tim/`, not the active path.
  Dependency rebuild/deployment and registry publication remain follow-ups.
- No app release or data cleanup performed.
- [Full round record](../_host/maintenance-2026-10-31.md).

Use this log for `format-dsk` checks during the combined Hetzner platform maintenance run on the 15th and the last day of each month.

Do not record credentials, tokens, customer data, or other secrets here.

## 2026-10-21 - PHP Critical Security Fix

- Replaced PHP 8.4.20 with fixed 8.4.27 for CVE-2026-109618/109619.
- Image: `format-security/format-dsk-tim:1.0.0-php8.4.27`, retaining application
  code from the pinned `esst/format-dsk-tim:1.0.0` image.
- Candidate Apache HTTP reported 8.4.27 via apache2handler. CLI extension list
  matched the original, including `interbase` and `PDO_Firebird`.
- Live image ID matched the candidate; service converged to 1/1 and TIM origin
  returned HTTP 200. No fatal PHP/linker errors in inspected startup logs.
- Portainer Compose file 8 reconciled to the patched image and validated.
- Image is local-only pending write-capable registry credentials; archive and
  rebuild inputs retained. Authenticated TIM/Firebird business workflows were
  not tested. PM remained disabled.
- See [emergency build and recovery record](../_host/php-security-20261021/README.md).

## 2026-05-03 - Twice-Monthly Check

Date: 2026-05-03 08:31 CEST

Maintainer: Codex with Peter

Repo/ref checked: `/Users/czibulapeter/Documents/GitHub/dsk`, branch `main`, commit `2648029f0df71a304a227a55380bc80f01ce6d7b`

Source commit recorded: Yes

Dependency freshness checked: Partial. The live Dockerfiles currently use
`php:8.4-apache-bookworm` for both PM and TIM, but the local Docker daemon was
not available on this workstation, so the base-image freshness pull/inspect step
was not completed.

Dependency updates available: Not confirmed in this run.

Stack version before: `esst/format-dsk-pm:1.0.0@sha256:03a1e4226effdffedaac89519c2b2e7bb572c2ac1979ac7e9d7577bc98568c7a`, `esst/format-dsk-tim:1.0.0@sha256:6def5a48e543832b29a357e199e3a9a3fad4a8bdb05f0c4a7381f2eadf2615bc`

Stack version after: `esst/format-dsk-pm:1.0.0@sha256:03a1e4226effdffedaac89519c2b2e7bb572c2ac1979ac7e9d7577bc98568c7a`, `esst/format-dsk-tim:1.0.0@sha256:6def5a48e543832b29a357e199e3a9a3fad4a8bdb05f0c4a7381f2eadf2615bc`

Checks:

- PM service health checked: Superseded. `format-dsk_pm` has since been
  intentionally disabled and removed from the live Swarm stack.
- TIM service health checked: OK. `format-dsk_tim` is `1/1`.
- PM image tag/digest checked: OK. Live image is the digest above.
- TIM image tag/digest checked: OK. Live image is the digest above.
- Latest approved repo/CI builds checked: OK. GitHub shows a successful
  `format-dsk-images` workflow run for the same commit.
- PM public route checked: Superseded. `https://dsk-pm.format.lu/` now returns
  Traefik `404`, which is expected while PM is intentionally disabled.
- TIM public route checked: OK. `https://dsk-tim.format.lu/` returns `200`.
- Logs reviewed: TIM OK in the original maintenance pass. The earlier PM
  document-root follow-up is no longer actionable while PM remains disabled.
- Update applied: No.
- Rollback images recorded: `esst/format-dsk-pm:1.0.0@sha256:03a1e4226effdffedaac89519c2b2e7bb572c2ac1979ac7e9d7577bc98568c7a`, `esst/format-dsk-tim:1.0.0@sha256:6def5a48e543832b29a357e199e3a9a3fad4a8bdb05f0c4a7381f2eadf2615bc`
- Notes: The local repo contains many untracked duplicate vendor files with
  ` 2` suffixes; they were not modified in this maintenance run.
- Follow-up: Keep PM documented as intentionally disabled unless it is brought
  back, and complete the base-image freshness check from a machine with a
  working Docker daemon.

## 2026-05-03 - PM Service Disabled Verification

Date: 2026-05-03 09:06 CEST

Maintainer: Codex with Peter

Checks:

- PM service state checked: OK. `format-dsk_pm` is no longer present as a live
  Swarm service.
- TIM service state checked: OK. `format-dsk_tim` remains `1/1`.
- PM public route checked: OK. `https://dsk-pm.format.lu/` returns Traefik
  `404`, which is expected with no matching live service/router backend.
- TIM public route checked: OK. `https://dsk-tim.format.lu/` still returns
  `200`.
- Notes: The earlier PM `index.php` follow-up is obsolete now that PM has been
  intentionally disabled rather than left broken in place.
- Follow-up: Leave the PM service documented as intentionally disabled until you
  decide to restore or delete that part of the stack more permanently.

## 2026-05-03 - PM DNS Cleanup

Date: 2026-05-03 09:09 CEST

Maintainer: Codex with Peter

Checks:

- Cloudflare DNS checked: OK. `dsk-pm.format.lu` still had a proxied CNAME
  record pointing to `format.lu`.
- Cloudflare DNS cleanup applied: OK. Deleted the stale DNS record for
  `dsk-pm.format.lu`.
- Post-delete verification checked: OK. Cloudflare now returns no remaining DNS
  records for `dsk-pm.format.lu`.
- Notes: This aligns public DNS with the current application state: PM is
  intentionally disabled and no longer exposed.
- Follow-up: Remove any stale PM-specific labels or stack-definition fragments
  later if you want the config to match the live footprint more tightly.

## Maintenance Template

Date:

Maintainer:

Repo/ref checked:

Source commit recorded:

Dependency freshness checked:

Dependency updates available:

Stack version before:

Stack version after:

Checks:

- PM service health checked:
- TIM service health checked:
- PM image tag/digest checked:
- TIM image tag/digest checked:
- Latest approved repo/CI builds checked:
- PM public route checked:
- TIM public route checked:
- Logs reviewed:
- Update applied:
- Rollback images recorded:
- Notes:
- Follow-up:
