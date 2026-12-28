# Duplicati FC1 Maintenance Log

## 2026-12-28 - Stable Upgrade And Isolated Restore

- Confirmed scheduled Synology backup 347 succeeded without warnings/errors
  and that the server was idle. Checked readability of the backup source roots.
  Upgraded `2.4.1.0` to [2.4.1.2 stable](https://github.com/duplicati/duplicati/releases/tag/v2.4.1.2_stable_2026-11-30)
  using the verified published digest
  `sha256:c0bd06e8175b40ace43c3bfe1a4ba3e2f4e37127a27bd91a1b92846a35946937`.
- Server schema 12, job schema 22, and 259 restore points remained unchanged;
  both SQLite `quick_check` results were OK. The scheduled job's SFTP target,
  host key pin, source filters, retention, and schedule were unchanged.
- Synced only the image field in saved Portainer stack 25 after a stopped-state
  archive. Compose validation passed and Portainer's status API returned
  `2.45.6`. All 24 Swarm services returned to 1/1; Duplicati origin UI returned
  200, its unauthenticated origin API returned 401, and public access still
  redirected to Cloudflare Access.
- Restored only `mariadb-all-databases-2026-12-28-180001.sql.gz` (7,322,227
  bytes) from Synology fileset 347. Used the pinned SFTP key, a copied catalog,
  a read-only container filesystem with isolated writable scratch, and no
  production source mounts or local-block reuse. CLI exit 0; two backend
  reads completed and no backend writes were logged. Byte comparison, gzip
  integrity, and SQL completion-marker checks passed. No database import or
  overwrite. Removed the test output, copied catalog and temporary credentials.
- Local root-only rollback artifacts are under
  `/var/backups/duplicati-fc1-20261228.1tMDtH/`: stopped Duplicati volume and
  Portainer archives (both gzip-verified), previous stack definitions, and the
  restore verification record. The previous image was retained.
- Follow-up: verify the first scheduled backup on `2.4.1.2` (December 29 at
  `18:30 UTC`). This release stops the backup if a source folder cannot be
  read. No manual backup or retention job ran during this test.

## 2026-11-29 - Verified Scheduled Backups After Key Pin

- First pinned run (November 15, operation 304) and November 28 run
  (operation 317) succeeded with zero warnings/errors and verified remote
  manifests. Both catalogs include the same-day MariaDB and PePs dumps and
  Portainer archive. The November 28 local files passed gzip verification.
- No upgrade, manual backup or restore. See the
  [maintenance record](../_host/maintenance-2026-11-29.md#duplicati-and-synology).

## 2026-11-15 - Scheduled SFTP Host Key Pin

- Pinned the scheduled Synology job to the already trusted Ed25519 host key
  used in the isolated restore and removed unconditional key acceptance.
- Read-only connection tests passed before and after saving. Schedule,
  sources, filters, credentials and retention are unchanged. No backup was
  started; the next scheduled result still needs verification.
- [Change and recovery record](../_host/maintenance-2026-11-15.md#duplicati-synology-host-key-pin).

## 2026-11-15 - Isolated Synology Restore Test

- Restored one 7,317,710-byte MariaDB dump from the November 14 scheduled
  backup in a disposable container, with a copied catalog and local-block
  reuse disabled. Exit 0, byte-for-byte match, gzip and SQL completion checks
  passed.
- Test output and credentials removed. No SQL import, original file overwrite,
  scheduled job or retention change. The test pinned the SFTP key; harden the
  scheduled job's fingerprint setting separately.
- [Full restore record](../_host/maintenance-2026-11-15.md#tim-twig-patch-and-isolated-restore-follow-up).

## 2026-10-31 - Backup Schedule Alignment

- Peter authorized fixing the schedule. Moved the root cron MariaDB dump from
  `20:00` to `18:00 UTC` and Portainer archive from `20:10` to `18:10 UTC`.
  Duplicati remains daily `18:30 UTC` (`19:30 CET` / `20:30 CEST`).
- Old root crontab backed up; the candidate passed syntax validation and
  installed-content comparison. Commands, retention, Duplicati sources/filters,
  and the Duplicati schedule were unchanged. Cron is active; no service restart.
- Today's fresh SQL dump and cold archive are visible inside Duplicati and pass
  gzip checks. Actual inclusion in the next scheduled remote backup is pending;
  no manual remote backup or restore was triggered.
- [Reviewed crontab](../_host/backup-schedule.cron) and
  [full change/rollback record](../_host/maintenance-2026-10-31.md#backup-schedule-follow-up).

## 2026-10-31 - End-Of-Month Maintenance

- Upgraded `2.4.0.1` -> `2.4.1.0 stable`; pinned published digest and running
  changelog verified. Full stopped-state archive passed gzip before update.
- Server and job SQLite `quick_check` results are `ok`. Job schema remains 19;
  the new job-format migration is deferred until a backup uses it.
- October 30 remote backup: Success, zero warnings/errors. No post-update
  backup or restore test was run; check next job and then schedule a restore test.
- Saved Compose ID 25 matches the new pin. Origin `200`, public Access `302`;
  live MariaDB/Portainer exclusions remain. Fresh error sample quiet.
- Backup cron/remote schedule alignment was corrected in the follow-up above.
- [Full round record, archive, and downgrade caveat](../_host/maintenance-2026-10-31.md).

Use this log for Duplicati checks during the combined Hetzner platform maintenance run on the 15th and the last day of each month.

Do not record encryption keys, backup destination credentials, SSH private keys, Duplicati UI credentials, exported job definitions containing secrets, SQL dumps, or other secrets here.

## 2026-10-10 - Stable Patch Upgrade

- Updated `2.4.0.0` to `2.4.0.1_stable_2026-10-07`, retaining digest pinning:
  `sha256:e32e280cc30e98ac5cea8d2b339cd19810b1b39e638fb9d39253786630104de0`.
  Container changelog confirmed the version; startup listened on port 8200.
- Cold data-volume archive passed `gzip -t`:
  `/data/backups/duplicati-maintenance/duplicati-data-20261010-044019.tar.gz`.
  This root-only maintenance archive is separate from scheduled retention.
- Before patching, read-only SQLite result inspection confirmed successful
  remote backups on October 7, 8, and 9. Latest finish: `18:41:51 UTC` on
  October 9; 87,601 examined files totaling 12,565,000,023 bytes.
- Last recorded restore remains April 18. No new restore or post-patch
  remote backup was performed during this maintenance window.
- Follow-up: Verify the next scheduled remote backup and perform a separate
  restore test. Retain the pre-upgrade archive until recovery is verified.

Source: [Duplicati stable patch release](https://github.com/duplicati/duplicati/releases/tag/v2.4.0.1_stable_2026-10-07).

## 2026-09-13 - Post-Upgrade Backup Verification

Date: 2026-09-13 12:08 CEST

Maintainer: Codex with Peter

- Image unchanged: stable `2.4.0.0`, pinned digest
  `sha256:eb0c1298a1974048332745b393897ae3cc1c20258e4fc26a796f2b5d75eb6218`.
  The registry `latest` manifest still matches; newer canaries were skipped.
- Service recovered to `1/1` after the host reboot. Origin route returned
  `200`, with no matching errors in the fresh container log sample.
- Inspected the server Metadata table and backup database LogData result
  records using SQLite read-only connections. No destination credentials or
  encryption settings were retrieved.
- The last five recorded results, dated September 8 through 12, all report
  `ParsedResult: Success`. The latest backup ran from `18:30:00` to
  `18:34:27 UTC` on September 12, examining 87,345 files totaling
  12,581,533,390 bytes. Metadata records 151 target filesets.
- The September 5 follow-up to verify remote backups after upgrading is
  complete based on recorded job results. No new restore was attempted;
  the last recorded restore remains `2026-04-18`.
- Follow-up: Schedule the next restore test separately to verify recovery,
  beyond successful backup job results.

## 2026-09-05 - Duplicati Stable Upgrade

Date: 2026-09-05 09:34 CEST

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati@sha256:01f8cb81ad7d548b7ceec61d696bb5d27d8057fee0ddee37c2b8a0ff1f1729f7`

Stack version after: `duplicati/duplicati@sha256:eb0c1298a1974048332745b393897ae3cc1c20258e4fc26a796f2b5d75eb6218`

Checks:

- Latest upstream release checked: OK. `v2.4.0.0_stable_2026-09-03` superseded the previous `2.3.0.4` stable release.
- Breaking permission change reviewed: OK. The actual application data directory `/data/Duplicati` was root-owned with mode `0700`, matching the new strict requirement.
- Container and metadata checked: OK. The service is `1/1`, and both the live image and stack label use the tested digest `sha256:eb0c1298a1974048332745b393897ae3cc1c20258e4fc26a796f2b5d75eb6218`.
- Mounted paths checked: OK. The existing named data volume and read-only host source mounts remained configured.
- Route checked: OK. `duplicati-fc1.format.lu` returned `200` after a brief Traefik discovery delay.
- Logs reviewed: OK. Duplicati started and listened on port `8200` without permission, configuration, migration, or database errors.
- Update applied: Yes.
- Follow-up: Confirm the next scheduled remote backup completes in the Duplicati UI and retain the normal restore-test cadence.

## 2026-07-19 - Duplicati Image Refresh

Date: 2026-07-19 09:44 CEST

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati@sha256:50555cd2cf1cd140ee240996cc3b94afb0254d07f6bccc5495561530a6c3d6ab`

Stack version after: `duplicati/duplicati@sha256:01f8cb81ad7d548b7ceec61d696bb5d27d8057fee0ddee37c2b8a0ff1f1729f7`

Checks:

- Container health checked: OK. `duplicati-fc1_duplicati_fc1` is `1/1`.
- Running image checked: OK. Live image digest is `sha256:01f8cb81ad7d548b7ceec61d696bb5d27d8057fee0ddee37c2b8a0ff1f1729f7`.
- Stack image metadata checked: OK. `com.docker.stack.image` reports the same pinned digest as the live service image.
- Latest upstream release checked: OK. Latest stable release observed during this run is `v2.3.0.4_stable_2026-07-09`.
- Duplicati version checked: OK. Container changelog starts with `2026-07-09 - 2.3.0.4_stable_2026-07-09`.
- Mounted paths checked: OK. Service started with the existing mounts and listened on port `8200`.
- Route checked: OK. Local host-header route for `duplicati-fc1.format.lu` returned `200`.
- Logs reviewed: OK. Startup log showed the server listening on port `8200`.
- Update applied: Yes.
- Notes: The service remains pinned by digest after pulling the current `duplicati/duplicati:latest` image.
- Follow-up: Check the Duplicati UI for last successful backup, verification status, destination health, and last restore test.

## 2026-06-14 - Duplicati Image Refresh

Date: 2026-06-14 18:16 CEST

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Stack version after: `duplicati/duplicati@sha256:50555cd2cf1cd140ee240996cc3b94afb0254d07f6bccc5495561530a6c3d6ab`

Checks:

- Container health checked: OK. `duplicati-fc1_duplicati_fc1` is `1/1`.
- Running image checked: OK. Live image digest is `sha256:50555cd2cf1cd140ee240996cc3b94afb0254d07f6bccc5495561530a6c3d6ab`.
- Stack image metadata checked: OK. `com.docker.stack.image` now reports the same pinned digest as the live service image.
- Latest upstream release checked: OK. Latest stable release observed during this run remains `v2.3.0.1_stable_2026-04-24`.
- Mounted paths checked: OK. Service started with the existing mounts and listened on port `8200`.
- Route checked: OK. Local host-header route for `duplicati-fc1.format.lu` returned `200`.
- Logs reviewed: OK. Startup log showed the server listening on `0.0.0.0:8200`.
- Update applied: Yes.
- Notes: The service remains pinned by digest after pulling the current `duplicati/duplicati:latest` image. Metadata label reconciliation caused a brief recycle; the service returned to `1/1`.
- Follow-up: Check the Duplicati UI for last successful backup, verification status, destination health, and last restore test.

## 2026-04-18 - Initial Runbook And Version Check

Date: 2026-04-18

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Stack version after: `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Checks:

- Container health checked: OK. `duplicati-fc1_duplicati_fc1` is running `1/1`.
- Public route checked: OK. `https://duplicati-fc1.format.lu/` redirects to Cloudflare Access.
- Running image checked: OK. Live image is `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`.
- Registry digest checked: OK. Docker registry `duplicati/duplicati:latest` currently resolves to the same index digest.
- Duplicati version checked: OK. Container changelog shows `2.3.0.0_stable_2026-04-14`.
- Latest upstream release checked: OK. GitHub latest release is `v2.3.0.0_stable_2026-04-14`.
- Mounted paths checked: OK. `/data`, `/source-data`, `/source-etc`, `/source-root`, and `/sshkeys` exist in the running container.
- SSH key mount checked: OK. `/sshkeys/synology_backup_ed25519` exists in the running container.
- Settings encryption checked: OK. `SETTINGS_ENCRYPTION_KEY` is set in the running container. Value not recorded.
- Recent active logs checked: OK. No matching errors were observed in the last 10 minutes.
- Historical logs reviewed: Follow-up noted. Earlier restarts showed missing encryption key and missing `/sshkeys`; current container state shows both are now present.
- Backup metadata checked: Partial. `/data/Duplicati/Duplicati-server.sqlite` and one backup copy of the server database exist in the Duplicati data volume.
- Notes: Duplicati `2.3.0.0_stable_2026-04-14` includes a server database schema update to version 11, so rollback needs extra care.
- Follow-up: Check the Duplicati UI for last successful backup, verification status, destination health, and last restore test. Consider making `/data:/source-data` read-only if backup jobs do not need write access to that mount. Move secret values toward Docker secrets or another controlled process later.

## 2026-05-03 - Twice-Monthly Check

Date: 2026-05-03 08:31 CEST

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Stack version after: `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Checks:

- Container health checked: OK. `duplicati-fc1_duplicati_fc1` is `1/1`.
- Public route checked: OK. `https://duplicati-fc1.format.lu/` redirects to
  Cloudflare Access.
- Running image checked: OK. Live image digest is
  `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`.
- Registry digest checked: Follow-up needed. The current `latest` registry
  digest now resolves to `sha256:c5cc20fc744cce2957a61cb0b331ecdf333c9fcf28281f96cc587e11ed4536af`.
- Duplicati version checked: Partial. The deployed digest still corresponds to
  the older April stable build; GitHub now shows `v2.3.0.1_stable_2026-04-24`
  as the latest release.
- Upstream release checked: Update available. Latest release is
  `v2.3.0.1_stable_2026-04-24`.
- Mounted paths checked: OK. `/data`, `/source-data`, `/source-etc`,
  `/source-root`, and `/sshkeys` are present as expected.
- SSH key mount checked: OK. `/sshkeys/synology_backup_ed25519` exists.
- Settings encryption checked: OK. `SETTINGS_ENCRYPTION_KEY` is set.
- Backup jobs checked in UI: Not checked from CLI.
- Last successful backup checked: Partial. Duplicati metadata records
  `LastBackupDate=20260502T183000Z`.
- Verification/restore test checked: Not verified in this run.
- Logs reviewed: Follow-up needed. Duplicati notifications show repeated backup
  warnings because `/source-data/portainer/data/portainer.db` is locked during
  backup, and the database also reports that `v2.3.0.1` is available.
- Update applied: No.
- Rollback notes: Keep the current server database and backup definitions intact
  if a future Duplicati image update is tested.
- Notes: Backup coverage for Portainer is currently partial because the live
  `portainer.db` file is skipped when locked.
- Follow-up: Check the Duplicati UI for job health and restore-test status,
  decide whether to upgrade to `2.3.0.1`, and create a consistent backup path
  for Portainer state instead of relying on the locked live database file.

## 2026-05-03 - Portainer Live Data Exclusion

Date: 2026-05-03 09:25 CEST

Maintainer: Codex with Peter

Checks:

- Duplicati configuration backup created: OK. Backed up
  `Duplicati-server.sqlite` before changing the job filter list.
- Backup job filter updated: OK. Added `/source-data/portainer/data/` as an
  exclusion for `format-cloud-1 to Synology`.
- Filter verification checked: OK. The live filter list now excludes database
  dumps, the live Portainer data directory, Traefik logs, and `/root/.cache/`.
- Warning source addressed: OK. Future runs should stop trying to copy the
  locked live `portainer.db` file and instead rely on the quiesced archive
  under `/source-data/backups/portainer/`.
- Service restart applied: No. The Duplicati container was left running.
- Follow-up: Confirm after the next scheduled backup that the previous
  `portainer.db` locked-file warning no longer appears in Duplicati
  notifications.

## 2026-05-03 - Image Pinning

Date: 2026-05-03 12:04 CEST

Maintainer: Codex with Peter

Stack version before: `duplicati/duplicati:latest@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Stack version after: `duplicati/duplicati@sha256:d63ea5b2524b7e73889f3c7b9bee48690cc6dc4ae7f46f48d9c70d265e2f99ce`

Checks:

- Pinning target chosen: OK. Pinned Duplicati to the currently tested image
  digest rather than a mutable `latest` tag.
- Unpullable tag attempt reviewed: OK. The human-readable version-style tag
  `2.3.0.0_stable_2026-04-14` was not available from Docker Hub and caused a
  brief paused update state before the digest pin was applied.
- Service recovery checked: OK. `duplicati-fc1_duplicati_fc1` returned to `1/1`
  on the pinned digest.
- Route check after pinning: OK. `https://duplicati-fc1.format.lu/` still
  returns the expected Cloudflare Access challenge path.
- Startup logs checked: OK. Recent logs show the server listening on port
  `8200`.
- Notes: This change improves rollout predictability without changing the tested
  Duplicati build itself.
- Follow-up: When a future Duplicati upgrade is chosen, move from this digest
  pin to the next explicitly tested digest or documented pullable tag.

## Maintenance Template

Date:

Maintainer:

Stack version before:

Stack version after:

Checks:

- Container health checked:
- Public route checked:
- Running image checked:
- Registry digest checked:
- Duplicati version checked:
- Upstream release checked:
- Mounted paths checked:
- SSH key mount checked:
- Settings encryption checked:
- Backup jobs checked in UI:
- Last successful backup checked:
- Verification/restore test checked:
- Logs reviewed:
- Update applied:
- Rollback notes:
- Notes:
- Follow-up:
