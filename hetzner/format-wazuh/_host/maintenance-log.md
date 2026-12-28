# format-wazuh Host Maintenance Log

Use this log for host-level checks, package maintenance, firewall/SSH posture,
Wazuh health checks, and reboot decisions for `format-wazuh`.

Do not record passwords, API tokens, backup passwords, registry credentials,
certificate private keys, enrollment secrets, or other secrets here.

## 2026-12-28 - Ubuntu Security Updates And Wazuh 4.14.12

Scope: `format-wazuh` only. Confirmed the SSH alias and live hostname,
Ubuntu 24.04.5 LTS, the package/systemd deployment, and the indexer data bind
mount. No changes to firewall, endpoints, retention, AD, or mail routing.

### Ubuntu And Reboot

- Installed Sudo `1.9.15p5-3ubuntu5.24.04.6`
  ([USN-9928-1](https://ubuntu.com/security/notices/USN-9928-1)) from the
  configured mirror. Installed curl and both libcurl variants
  `8.5.0-2ubuntu10.18`
  ([USN-9929-1](https://ubuntu.com/security/notices/USN-9929-1)) from a
  one-shot, signature-verified Canonical Noble security source because the
  Hetzner mirror lagged. No persistent APT source change.
- Staged kernel `6.8.0-163-generic` and matching `linux-libc-dev`
  ([USN-9900-1](https://ubuntu.com/security/notices/USN-9900-1)). The
  metapackage required the new image and modules, which were the only new
  packages. Verified initramfs and the GRUB entry; kept the previous kernel.
- The kernel before reboot was `6.8.0-155-generic`. The updated libc packages
  ([USN-9923-1](https://ubuntu.com/security/notices/USN-9923-1)) were already
  on disk, with a reboot marker from December 25. The reboot was pending
  at the end of the package upgrade; see the separately approved reboot below.
- Matched the fixed binary/source versions in 20 published Noble notices
  from December 19 through 28. No remaining installed-package version gaps
  in those matches after upgrading. This does not cover bundled software
  or certify that the running kernel has the staged fixes.

### Wazuh Upgrade

- Verified the root-only configuration archive
  `/root/wazuh-maintenance-20261228-U1P5rH/config-before.tgz` and exported
  the live OpenSearch security configuration. Neither is an index-data
  backup. No current index snapshot repository or verified restore was
  found; the historical August 2025 archive was not modified.
- Followed the [Wazuh 4.14 upgrade guide](https://documentation.wazuh.com/4.14/upgrade-guide/upgrading-central-components.html).
  Verified the existing Filebeat module archive and live alert template
  match the 4.14.12 assets. Preserved the indexer's custom 3 GiB heap.
- Upgraded manager, indexer and dashboard to
  [4.14.12](https://documentation.wazuh.com/current/release-notes/release-4-14-12.html)
  (`4.14.12-1` packages), including manager hardening and dependency fixes.
  Filebeat remained `7.10.2-2`. Temporarily limited shard allocation to
  primaries, flushed with no failed shards, upgraded the indexer first,
  and restored the original allocation settings before starting ingestion.
  The manager's analysis configuration test passed. Service interruption
  was approximately 21:05-21:12 UTC.
- Verified OpenSearch `2.19.8` and Security plugin `2.19.8.0`, which
  include the fixes tracked under
  [GHSA-qgf2-2v5x-g775](https://github.com/opensearch-project/security/security/advisories/GHSA-qgf2-2v5x-g775)
  and [GHSA-94rx-w76m-99pj](https://github.com/opensearch-project/security/security/advisories/GHSA-94rx-w76m-99pj).
  Bundled Temurin `21.0.13.1` includes the
  [October trust-store fix](https://adoptium.net/news/2026/10/temurin-october-2026-emudhra/).
  The comparison of pre/post live indexer security exports found no changes.
- **Still open:** The running dashboard is still on bundled Node.js
  `22.23.4`, short of the
  [December security release](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases)
  `22.24.0`. Public 443 negotiated HTTP/1.1; this does not establish that
  all December issues are inapplicable. Track a vendor package and consider
  restricting dashboard access to trusted admin networks without affecting
  agent ingestion on TCP 1514. No firewall change was made.

### Verification

- All four Wazuh services, UFW and Fail2ban active. No failed units, dpkg
  audit output, pending APT upgrades or package removals. Dashboard returned
  302; unauthenticated API/indexer requests returned 401. Filebeat output
  and TLS verification passed. Public IPv4 TCP 1514 reachable and 1515
  timed out.
- All 415 primaries active with 31 unassigned single-node replicas and no
  pending or in-progress shard work. Verified new indexed alerts from BDC,
  PDC and Exchange3 after the services restarted. All 90 alert indices
  retain their 90-day policy without failures; the local retention job ran
  successfully. All four historical November routine group-change alerts
  remain searchable.
- All nine server agents and Mac `043 MBP-PCZ` (agent `4.14.11`) active.
  Roster at verification: 14 remote agents active and 21 disconnected,
  none never connected. Revoked agent 045 remains absent.
- Manager configuration, agent keys, enrollment password, rule 110310,
  firewall and Filebeat configuration matched their pre-upgrade checksums.
  Wazuh email remains off and Postfix stopped/disabled.
- The vulnerability feed used about 11 GiB of temporary space during
  refresh. Decompression and scanner startup completed at 21:14:33 UTC,
  and Wazuh cleared the temporary files. Post-upgrade root usage 65% (26 GiB
  available); indexer volume usage 42% (44 GiB available).

### Approved Reboot

- Peter approved the reboot. Requested it at 21:17:12 UTC; the new boot
  started at 21:17:25 UTC. Verified SSH recovery, a changed boot ID, the
  running kernel `6.8.0-163-generic`, and the cleared reboot marker. No
  failed systemd units, boot journal errors or dpkg audit findings.
- Manager, indexer, dashboard and Filebeat recovered on Wazuh 4.14.12.
  Filebeat output/TLS passed, the dashboard returned 302 after index
  warm-up, and unauthenticated API/indexer probes returned 401.
  The indexer bind mount was in place. All 415 primaries recovered, with
  31 unassigned single-node replicas and no shard work pending.
- Verified searchable alerts timestamped after boot from BDC (21:19:41
  UTC), PDC (21:19:09 UTC) and Exchange3 (21:19:44 UTC). All nine server
  agents and Mac 043 active; final roster 13 active remote agents and 22
  disconnected. All 90 indices retained their 90-day policy without
  failures; the four historical routine AD test events remained searchable.
- The vulnerability scanner started, the local retention timer was active,
  and protected configuration checksums matched. Public IPv4 TCP 1514
  remained reachable and 1515 timed out. No changes to firewall, enrollment,
  rule 110310 or mail. Final root usage 64% (26 GiB available); index volume
  usage 42% (44 GiB available).

## 2026-12-18 - CVE Review And Ubuntu Security Updates

Scope: `format-wazuh` only. No endpoint, enrollment, firewall, retention,
AD, or alert mail changes.

### Applied Or Already Fixed

- Ubuntu 24.04.5 LTS; live kernel `6.8.0-155-generic` matches the fixed
  generic build `6.8.0-155.155` in [USN-9768-1](https://ubuntu.com/security/notices/USN-9768-1).
- Installed seven security updates directly from Canonical's signed
  Noble security repository: curl and both installed libcurl variants
  to `8.5.0-2ubuntu10.17` ([USN-9886-1](https://ubuntu.com/security/notices/USN-9886-1)),
  and Perl plus its installed base/modules/library packages to
  `5.38.2-3.2ubuntu0.9` ([USN-9884-1](https://ubuntu.com/security/notices/USN-9884-1)).
  These builds had not yet reached the configured Hetzner mirror. The
  one-shot APT source used the Ubuntu archive keyring; no persistent source
  or signature policy was changed.
- Applied the 14 now-eligible updates from the normal sources (GnuPG
  family, Landscape and tmux). No additions or removals. Final APT
  simulation reported no outstanding upgrades. Matched 278 published
  December 1-18 Noble notices against installed binary and source package
  names and fixed versions after updating; no remaining gaps in those
  matches. This does not cover unpublished fixes or bundled runtimes.
- Wazuh manager, dashboard and indexer remain on `4.14.11-1`; Filebeat
  remains `7.10.2-2`. Recent Wazuh advisories
  [GHSA-prv5-356m-qgq3](https://github.com/wazuh/wazuh/security/advisories/GHSA-prv5-356m-qgq3),
  [GHSA-h457-3f3g-8f79](https://github.com/wazuh/wazuh/security/advisories/GHSA-h457-3f3g-8f79),
  [GHSA-4v7x-g9q3-j6w2](https://github.com/wazuh/wazuh/security/advisories/GHSA-4v7x-g9q3-j6w2)
  and [GHSA-qj85-fhjg-c6jw](https://github.com/wazuh/wazuh/security/advisories/GHSA-qj85-fhjg-c6jw)
  list manager fixes in 4.14.10. The running 4.14.11 manager is newer.

### Bundled Components To Track

- **Dashboard Node.js:** The running bundled binary is `22.23.4`, older
  than the [December Node.js security release](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases)
  `22.24.0`. The dashboard is public on TCP 443 and negotiated HTTP/1.1
  when offered both protocols; this is not evidence that all December
  advisories are inapplicable. Consider restricting 443 to trusted admin
  networks while waiting for a vendor package; do not restrict agent
  ingestion on 1514 as part of that change.
- **Indexer:** OpenSearch `2.19.7` and Security plugin `2.19.7.0` match
  upstream ranges for [GHSA-qgf2-2v5x-g775](https://github.com/opensearch-project/security/security/advisories/GHSA-qgf2-2v5x-g775)
  and [GHSA-94rx-w76m-99pj](https://github.com/opensearch-project/security/security/advisories/GHSA-94rx-w76m-99pj).
  They require specific document- or field-level restrictions. The indexer
  listens on loopback only, and none of the 45 roles returned by the live
  roles API had those restrictions configured. The bundled Temurin JDK
  `21.0.12.1` also predates the [October trust-store fix](https://adoptium.net/news/2026/10/temurin-october-2026-emudhra/).
  Track vendor package updates rather than replacing bundled binaries
  or plugins in place.
- The configured 4.x repository offered no newer central packages.
  [4.14.12 RC2](https://github.com/wazuh/wazuh/releases/tag/v4.14.12-rc2)
  is a prerelease, and [Wazuh 5.0](https://documentation.wazuh.com/current/release-notes/release-5-0-0.html)
  is a separate deployment and data migration, not an in-place patch.
  Validate the bundled versions of any candidate in staging.

### Verification

- Verified the root-only configuration archive at
  `/root/wazuh-maintenance-20261218-9AVdW0/config-before.tgz` before updates.
  This is not a full index-data backup. Manager config, agent keys,
  enrollment password, rule 110310, firewall and Filebeat config matched the
  baseline checksums after the updates.
- Restarted idle PackageKit to clear its old libcurl mappings. Did not
  restart the Wazuh services or reboot. No reboot marker or package audit
  findings. UFW rules unchanged; public IPv4 ingestion port 1514 reachable
  and enrollment port 1515 timed out.
- Dashboard login redirect normal, Filebeat TLS/output passed, and fresh
  indexed alerts from BDC, PDC and Exchange3 verified. All 411 primaries
  active, 31 unassigned single-node replicas, no shard work pending.
  All 90 indices retain their 90-day policy without failures, and the
  local retention job ran successfully. All nine server agents active;
  final remote roster 17 active and 18 disconnected. Mac `043 MBP-PCZ`
  active on agent 4.14.11; no endpoint upgrades performed this round.
  November routine AD group test alerts still searchable. VO credentials
  still absent and alert mail off.
- Root 66% used (25 GiB available); index volume 47% used (40 GiB available).

## 2026-12-12 - Ubuntu Updates And Wazuh Health Check

- Confirmed SSH alias, hostname, public addresses, Ubuntu 24.04.5 LTS and
  package/systemd deployment. Docker and Compose were not found. The
  manager, indexer and dashboard remain on `4.14.11-1`, Filebeat on
  `7.10.2-2`; no newer candidates in the configured Wazuh repository.
- Created and validated the root-only configuration recovery archive at
  `/root/wazuh-maintenance-20261212-sIYiel/config-before.tgz` (417 KiB).
  Verified all four preserved October incident artifacts against saved
  checksums. No current full index-data backup or restore was verified.
- Refreshed APT metadata, simulated and downloaded the eligible upgrades.
  Upgraded `nftables` and `libnftables1` to `1.0.9-1ubuntu0.2` and
  `qemu-guest-agent` to `1:8.2.2+ds-0ubuntu1.20`, without adding or removing
  any packages. Final simulation deferred only 14 phased packages; no
  dpkg audit findings. UFW stayed active and the separate nftables unit
  stayed disabled/inactive. Firewall rules and protected configuration
  checksums matched before and after the update.
- All four Wazuh services, UFW and Fail2ban were active, with no failed
  units. Dashboard/API/indexer checks returned 302/401/401, and Filebeat
  passed its TLS/output test. The indexer reported expected single-node
  yellow: 409 active primary shards, 31 unassigned replicas, no initializing
  shards or pending tasks. Latest alert was six seconds old at verification;
  BDC, PDC and Exchange3 were sending fresh events.
- All 90 alert indices retained the 90-day policy without failures.
  Local retention ran successfully at 03:41:51 UTC and the timer is active.
  The deployed policy script/units and rule `110310` matched Git. The
  four November 15 routine group-change test records remained searchable
  at level 5. No AD changes or tests were made this round.
- Agent inventory: 14 active and 21 disconnected remote agents, none never
  connected. All nine server agents and Mac `043 MBP-PCZ` (agent 4.14.10)
  active; revoked agent 045 still absent. Root 64% used (27 GiB free),
  index volume 47% used (40 GiB free).
- Confirmed public IPv4 ingestion port 1514 reachable and enrollment
  port 1515 timed out; IPv4/IPv6 rules unchanged. Enrollment still
  password-protected with duplicate replacement disabled; certificate
  valid until October 31, 2027. SSH remains key-only with forwarding off.
- No VO sender staged, no Wazuh email integration enabled, and Postfix
  disabled/inactive. No email sent, storage cleanup, or service policy
  changes.
- Reboot was already required on arrival. Running kernel remains
  `6.8.0-151-generic`; kernel `6.8.0-155-generic`, initramfs and GRUB entry
  verified. Left the reboot pending until separately approved.

### Approved Reboot And Recovery

- After Peter approved, rechecked configuration archive and configuration
  checksums, verified fresh ingestion and flushed the indexer with no
  failed shards. Requested reboot at 07:43:48 UTC (08:43:48 CET).
- New boot recorded at 07:44:02 UTC on `6.8.0-155-generic`. No reboot
  marker, failed units, dpkg audit findings or boot-journal errors.
- Dashboard temporarily returned 503 during shard recovery, then returned
  the normal 302 login redirect. All four Wazuh services active; Filebeat
  output and TLS verification passed. Indexer settled to the expected
  single-node yellow with 409 active primary shards, 31 unassigned
  replicas, and no initializing shards or pending tasks.
- At 07:46 UTC, verified searchable alerts timestamped after boot from
  BDC, PDC and Exchange3, with no failed search shards. All nine server
  agents and Mac `043 MBP-PCZ` active; roster remained 14 active and 21
  disconnected. All 90 indices retained their 90-day policy without
  failures; the local retention timer and vulnerability scanner were active.
- Configuration checksums and UFW rules matched the pre-update baseline.
  Public IPv4 TCP 1514 reachable; TCP 1515 still timed out. Postfix and
  Wazuh alert mail remained disabled. Final root 62% used, index volume 46%.

## 2026-11-29 - Wazuh 4.14.11 And Kernel Reboot

Window: approximately 18:08-18:22 CET. Wazuh host only; no cloud-service,
Windows endpoint, AD, GPO, VPN, or mail-routing changes.

- Confirmed SSH alias, hostname, public addresses, Ubuntu 24.04.5 LTS and
  package/systemd deployment. Docker/Compose absent. All four Wazuh services,
  UFW and Fail2ban active; no failed units. Kernel `6.8.0-149-generic`
  running, with kernel 151 already installed and a pending reboot marker.
- Root initially 65% used with 26 GiB available; index volume 47% used with
  40 GiB available. Memory available 3.5 GiB, swap used 1.6 GiB. Wazuh
  manager/indexer/dashboard were `4.14.10-1`; Filebeat `7.10.2-2`.
- Created and inspected the root-only, 445 KiB configuration archive
  `/root/wazuh-maintenance-20261129-52I4e0/config-before.tgz`.
  It includes Wazuh/Filebeat configuration, certificates and agent keys,
  firewall/SSH/GRUB, retention units, and the inactive mail handler/relay
  configuration. Verified all four retained October incident artifacts against
  their saved checksums. No current full index-data backup or restore verified;
  the historical August 2025 archive remains untouched.
- Refreshed APT metadata and simulated the upgrade: 16 upgrades, no package
  additions/removals, no holds or deferrals. Downloaded all packages first.
  Upgraded indexer first, then manager/dashboard to `4.14.11-1`, followed by
  13 Ubuntu updates covering systemd/udev, SQLite and snapd. Preserved existing
  configuration and disallowed removals. The existing Filebeat module 0.5
  and template already matched the official 4.14.11 assets; no replacement.
- Temporarily limited shard allocation to primaries and flushed with zero
  failed shards. Stopped manager/Filebeat/dashboard for the indexer upgrade;
  all 405 primaries recovered before continuing. Restored the original
  allocation setting, retained the custom 3 GiB JVM heap, and validated the
  manager configuration and rule `110310` before restarting ingestion.
- Peter explicitly approved the reboot. Verified startup and fresh indexed
  alerts before rebooting at 17:18:17 UTC. Confirmed the new boot ID and
  kernel `6.8.0-151-generic`. No pending reboot marker, dpkg audit findings,
  remaining APT upgrades, failed units or boot-journal errors.
- After index recovery, dashboard returned its normal 302 redirect and
  unauthenticated API/indexer requests returned 401. Filebeat output/TLS test
  passed. Cluster settled to the expected single-node yellow: 405 active
  primary shards, 31 unassigned replicas, no initializing/relocating shards or
  pending tasks. Latest indexed alert at final check was seven seconds old.
  Confirmed fresh post-reboot BDC, PDC and Exchange3 events.
- All 90 alert indices retain `wazuh-alert-retention-90d`, with no policy
  failures. Local cleanup completed successfully at 03:42:53 UTC before
  maintenance; timer active after reboot. The deployed cleanup script/units
  and privileged-group rule match Git. All four November 15 routine membership
  test records remain searchable at level 5. No new AD test changes.
- Vulnerability-feed refresh decompressed approximately 10 GiB of temporary
  data after restart. It completed at 17:21:26 UTC, the scanner started at
  17:21:27, and Wazuh cleared its temporary files automatically. Final root
  62% used (28 GiB available), index volume 46% used (41 GiB available),
  memory available 2.9 GiB and swap approximately 1 MiB.
- Final agent inventory: 13 active remote agents, 22 disconnected, no
  never-connected registrations. All nine server agents and `043 MBP-PCZ`
  active; the Mac reports agent 4.14.10. Revoked agent 045 remains absent.
- Manager configuration, agent keys, enrollment password, custom privileged
  rule, firewall and Filebeat configuration preserved by checksum. Enrollment
  still password-protected with duplicate replacement disabled; TLS certificate
  valid through October 31, 2027. Public IPv4 1514 reachable, 1515 timed out;
  IPv4/IPv6 firewall allowlists unchanged. SSH remains key-only, no forwarding.
- Mail follow-up remains pending: no VO credentials staged, no active Wazuh
  email integration, Postfix disabled/stopped, no SMTP listener. Existing
  credentials stay root-only. No credentials reused or test email sent in
  this round; see [email setup status](rules/README.md#email-delivery-pending).
- No manual log/index/backup/kernel deletion, Docker prune, retention change,
  endpoint upgrade, or privileged AD membership change.

[Wazuh 4.14.11 release notes](https://github.com/wazuh/wazuh/releases/tag/v4.14.11)
and [central component upgrade guide](https://documentation.wazuh.com/current/upgrade-guide/upgrading-central-components.html).

## 2026-11-15 - Privileged AD Group Alerting

- Deployed level 12 rule `110310` for 18 verified privileged AD groups on
  BDC and PDC. Routine group events continue to use their native rules and
  existing 90-day search retention. No new email or chat routing.
- Passed 43 isolated Windows EventChannel cases and validated production
  configuration. Restarted only the manager. BDC, PDC and Exchange3 were
  Active; a fresh non-privileged BDC add/remove indexed at level 5.
- See the [rule runbook](rules/README.md) for the SID list, search filters,
  test evidence and rollback. The existing manager configuration and
  pre-existing custom rule matched their original checksums.

## 2026-11-15 - Wazuh 4.14.10 And Kernel Reboot

Window: 09:23-09:35 CET. The dedicated cloud-host maintenance was handled
separately; no cloud services were changed by this Wazuh round.

- Confirmed SSH alias and hostname, Ubuntu 24.04.5 LTS, package/systemd
  deployment, no failed units, and all four Wazuh services active before the
  upgrade. Running kernel was `6.8.0-147-generic`; kernel 149, linux-base
  and libc already required a reboot. Boot image, initramfs and GRUB entry
  for kernel 149 were present.
- Created and verified a root-only, 425 KiB configuration archive at
  `/root/wazuh-maintenance-20261115-fc3hCe/config-before.tgz`. It contains
  Wazuh/Filebeat configuration, enrollment keys and certificates, the Filebeat
  module, firewall configuration and GRUB defaults. No current full index
  backup or restore was verified. All four preserved October incident
  artifacts matched their saved checksums.
- APT simulation showed six upgrades, no additions or removals, and one
  phased deferral. Downloaded packages first, flushed the indexer with zero
  failed shards, and stopped manager/Filebeat for the upgrade. Preserved
  existing configuration and disallowed removals. Upgraded manager, indexer
  and dashboard to `4.14.10-1` plus `distro-info`, `python3-distro-info`
  and `libsqlite3-0`. Filebeat remains `7.10.2-2`; its deployed module
  and template already matched the official 0.5 and 4.14.10 files.
- Confirmed startup before one controlled reboot. Verified the new boot ID
  and kernel `6.8.0-149-generic`. No pending reboot marker, dpkg audit
  findings, or failed systemd units. Only `snapd` remains deferred by phasing.
- Manager, dashboard, indexer and Filebeat active. Dashboard temporarily
  returned 503 while shards recovered and then returned its normal 302
  redirect; unauthenticated API/indexer requests returned 401. Filebeat
  TLS/output check passed. Single-node indexer settled to yellow, with all
  401 primaries active, 31 unassigned replicas, no initializing shards or
  pending tasks. Latest alert at 08:33:59 UTC was eight seconds old at
  verification; no search shard failures.
- All 90 alert indices (August 18 through November 15) have the
  `wazuh-alert-retention-90d` policy with no reported failures. Local
  cleanup ran successfully at 03:44:32 UTC, the timer is active, and the
  deployed script and units match the repository checksums.
- UFW and Fail2ban active; key-only SSH and no SSH forwarding remain in
  effect. External TCP 1514 succeeded; 1515 timed out. No IPv6 enrollment
  allow rule, though the external probe used IPv4. Manager configuration,
  password and client-key checksums unchanged; password permissions remain
  `0640 root:wazuh`. A TLS-verified local test rejected passwordless
  enrollment; no test registration was created. Agent 045 remains absent
  and the existing source block remains in place.
- Final roster: 13 active remote agents and 22 disconnected, plus the local
  manager. All nine server agents and Mac `043 MBP-PCZ` (agent 4.14.9)
  active. `024 NUC-HHA` was active before maintenance but had not
  reconnected at final check; its last keepalive was 08:10:28 UTC.
- Root 65% used (26 GiB available); index volume 45% used (42 GiB available).
  No ad hoc deletion of logs, index data, backups or kernels was performed.

[Wazuh 4.14.10 release notes](https://github.com/wazuh/wazuh/releases/tag/v4.14.10)

## 2026-10-31 - Security Case Closed

- Peter requested closure after reviewing the investigation, containment and
  enrollment hardening. No provider abuse report was requested or sent.
- Case closed as contained and hardened, not as a forensic clearance. Keep
  the source deny, revoked agent key, closed public enrollment and protected
  evidence. No further incident investigation is scheduled by this closure.
- Routine follow-ups remain separate: Mac agent startup reliability/update,
  recovery coverage and enrollment certificate renewal before October 31, 2027.
- Wazuh-only documentation commit/push authorized; unrelated repository edits
  are excluded.

## 2026-10-31 - October 27 Review And Enrollment Hardening

Maintainer: Codex with Peter; explicitly authorized after the initial containment.

Investigation:

- Correlated preserved manager/API logs, registration snapshot, retained alert
  indices and journals. Source `46.55.225.40` probed API port 55000 at
  October 27 01:01:30 UTC (firewall blocked), enrolled agent 045 at 01:01:45,
  and last reported at 01:01:54. The only indexed alert for 045 was a
  disconnect at 01:14:44.856 UTC.
- No matching source in the reviewed API/SSH logs, and no level-10-or-higher
  manager alerts in the October 26-28 window. The only manager FIM alert
  matched the October 28 Ubuntu library-update timestamp. Inspected config
  hashes already matched the October 10 archive before hardening.
- No evidence of successful host compromise in the reviewed records, but it
  cannot be ruled out. Unalerted raw messages were not retained; no full
  disk/memory forensic acquisition was performed. See the
  [security review](security-review-2026-10-31.md) for exact scope/limitations.

Hardening:

- Preserved pre-hardening configuration, enrollment cert/key, client keys and
  firewall status under the protected maintenance directory's
  `review/enrollment-before-hardening/`.
- Required an enrollment password, generated directly into the manager's
  `authd.pass` with `0640 root:wazuh`; disabled automatic duplicate-agent
  replacement. No enrollment secret was printed or added to Git.
- Replaced expired enrollment-only TLS certificate/key; new certificate valid
  through 2027-10-31 13:59:33 UTC. Dashboard/indexer TLS unchanged.
- Authd configuration validation passed; restarted only the manager around
  13:59 UTC. Passwordless and wrong-password requests were rejected. Correct
  password authenticated but an existing agent name was rejected by duplicate
  protection. TLS certificate/name verification passed, no test agent was
  created, and all 35 valid remote-agent keys were unchanged.
- Agent 045 remains absent from valid keys/roster. Its void row was no longer
  present in live keys by the pre-hardening snapshot; original evidence remains.
- Public enrollment remains blocked for IPv4/IPv6, source deny retained;
  external 1515 probe timed out and 1514 succeeded. External IPv6 not probed.
- Existing SSH policy disables forwarding; tested tunnel was rejected. Kept
  that policy and documented manual agent-key enrollment through SSH instead.

Post-change verification:

- Manager/indexer/dashboard/Filebeat active, no failed units or new manager
  service-journal warnings. HTTP checks `302/401/401`, Filebeat TLS/output OK.
- 397 primary shards active, 31 expected single-node replicas unassigned.
  Latest alert 14:01:07 UTC at 14:01:11 verification. Sixteen active remote
  agents, 19 disconnected; all nine servers and Mac 043 active.
- No additional reboot, package changes or data deletion in this follow-up.
  No reboot required. The earlier maintenance/upgrade is recorded below.
- Root-only evidence and test results remain under
  `/root/wazuh-maintenance-20261031-8Iy6j8/review/`; no off-host copy or
  restore test was performed. Renew enrollment TLS before October 31, 2027.

## 2026-10-31 - Maintenance And Unrecognized Enrollment Containment

Date: 2026-10-31, 14:36-14:48 CET

Maintainer: Codex with Peter

Host before:

- SSH alias confirmed as `root@116.203.114.188:22`; hostname/public IPv4/IPv6
  match the runbook. Ubuntu 24.04.5 LTS, kernel `6.8.0-146-generic`, uptime
  21 days 8 hours 57 minutes. Kernel 147 was already installed with reboot pending.
- Wazuh manager/indexer/dashboard `4.14.8-1`, Filebeat `7.10.2-2`;
  package/systemd deployment, Docker/Compose commands absent.
- All four core services active, no failed units or recent service journal
  warnings. Dashboard/API/indexer responses `302`/`401`/`401`, single-node
  yellow with 397 active primary shards.
- Root 63% used (45G used, 28G available), index volume 45% used
  (33G used, 42G available). Memory available 3.2 GiB, swap used 1.2 GiB.
- Alert tree 4.5G, queue 17G; historical 9.6G archive and October 10
  configuration recovery archive present. No current full index backup verified.

Security finding and containment:

- Found disconnected agent `045 poc-f9b33373`; Peter did not recognize the
  test. Preserved logs show enrollment from `46.55.225.40` on October 27
  at 01:01:45 UTC and last keepalive nine seconds later.
- Preserved configuration/client keys, online SQLite registration snapshot,
  agent metadata and manager logs in
  `/root/wazuh-maintenance-20261031-8Iy6j8/` before key invalidation/upgrade.
- Added a first-priority UFW deny for that source and removed the public
  TCP 1515 allow rules on IPv4 and IPv6. Existing event ingestion on 1514
  remains allowed; remote probes confirm 1514 reachable and 1515 blocked.
- Stopped manager and invalidated only agent 045 using a documented void
  client-key entry (`!` prefix on the name), retaining the key record and
  protected original evidence. It is absent from the valid post-restart roster.
- This is an unrecognized remote enrollment; broader host compromise has
  neither been established nor ruled out. See the dedicated
  [security review](security-review-2026-10-31.md) for evidence and follow-up.

Maintenance performed:

- Refreshed apt metadata; upgrade and full-upgrade simulations both showed
  17 upgrades, zero additions/removals/held packages. Dpkg audit clean.
- Applied apt upgrade with removals prohibited and modified package
  configuration preserved. Wazuh manager/indexer/dashboard advanced to
  `4.14.9-1`; Filebeat stayed `7.10.2-2`.
- Other upgrades covered AppArmor, cloud-init, GLib, open-iscsi, open-vm-tools,
  Snap, tmux and Ubuntu Pro. Previously phased iSCSI updates were now eligible.
- Flushed indexer before stopping ingestion. Filebeat module and alerts
  template already matched official 0.5/v4.14.9 files, so no refresh was needed.
- Rebooted once into `6.8.0-147-generic`.

Verified result:

- All core services active, dashboard/API/indexer `302`/`401`/`401` after
  normal cold-start recovery. Filebeat TLS/output test passed; a fresh indexed
  alert was timestamped 13:48:00 UTC at the 13:48:06 UTC verification.
- All 397 primary shards active, 31 expected single-node replicas unassigned,
  no initializing shards or pending tasks.
- All 90 alert indices, 2026-08-03 through 2026-10-31, managed by
  `wazuh-alert-retention-90d` with no reported action/retry failures.
- Local cleanup succeeded at 03:40:33 UTC; timer active after reboot, and
  deployed script/service/timer hashes match the repository.
- Root 58% used (42G used, 31G available), index volume 43% used
  (32G used, 43G available). Memory available 2.9 GiB; swap used 768 KiB.
- UFW, fail2ban and AppArmor active. SSH remains key-only, MaxAuthTries 3;
  API/indexer listeners remain loopback. AppArmor's installer again printed
  `Illegal number: yes`, but the service was active before/after reboot.
- No failed units, boot error entries, pending apt upgrades or reboot marker.
- Final valid roster: 16 active remote agents, 19 disconnected, none never
  connected, plus local manager. All nine server agents are active, and
  `021 NUC-MTX3` has returned since the previous recorded check.
- Mac 043's five local 4.14.8 processes were stopped. Started them and verified
  the manager reports it Active after reboot. Its launchd wrapper remains alive
  after a failed start without retrying; the original startup failure cause
  remains unverified. Route uses en0 via 10.10.10.1.
- No manual index, alert-log, queue-data or historical-backup deletion.

PHP follow-up (read-only, separate cloud host):

- TIM still runs PHP 8.4.27; NoLimits and phpMyAdmin still run PHP 8.3.36.
  All 18 `format-cloud-1` services were 1/1. The protected patched-image archive
  remains present. Local-only images still require registry-publication follow-up.
- No cloud-host package maintenance or application image replacements were
  performed in this Wazuh round.

Follow-up:

- October 27 review and authenticated, restricted enrollment were completed
  in the later October 31 follow-up above. Keep public 1515 closed.
- Review the Mac agent startup failure and consider its 4.14.9 update separately.
- Commit the Wazuh runbook, maintenance log and security review after review.

## 2026-10-10 - Wazuh 4.14.8 Upgrade And Kernel Reboot

Date: 2026-10-10 06:32-06:41 CEST

Maintainer: Codex with Peter

Host before:

- SSH alias confirmed as `root@116.203.114.188:22`; hostname and addresses
  match the runbook. Ubuntu 24.04.5 LTS, running kernel `6.8.0-139-generic`,
  uptime 26 days 18 hours 25 minutes.
- Kernel `6.8.0-146.146` already installed; reboot pending for installed
  kernel packages. Wazuh manager/indexer/dashboard at `4.14.7-1`, Filebeat
  at `7.10.2-2`; package/systemd deployment with no Docker/Compose binaries
  or Docker/Portainer services found.
- Core services active, no failed units, dashboard/API/indexer
  `302`/`401`/`401`; single-node yellow with 391 active primary shards.
- Root 61% used (44G used, 29G available), index volume 43% used
  (32G used, 43G available). Memory available 3.4 GiB; swap used 1.5 GiB.
- Local alerts 4.5G, queue 16G; historical 9.6G archive present at
  `/root/wazuh-backup-2025-08-03.tar.gz`. No current index-data backup verified.

Maintenance performed:

- Refreshed apt metadata and simulated upgrade/full-upgrade. Both showed
  17 upgrades, no additions or removals, and two phased deferrals.
- Created a root-only, 424K configuration recovery archive at
  `/root/wazuh-maintenance-20261010-zkKURQ/config-before.tgz` and verified
  that its member listing is readable. It contains manager/API, indexer,
  dashboard and Filebeat configuration, certificates/keys and Filebeat module
  files; it is not a full backup or tested restore of index data.
- Flushed the indexer (zero failed shards), stopped manager/Filebeat for the
  upgrade, and applied apt upgrade with removals prohibited and existing
  modified package configuration preserved.
- Upgraded Wazuh manager, indexer and dashboard to `4.14.8-1`, plus 14 Ubuntu
  packages covering AppArmor, audit libraries, Kerberos, Netplan, dmidecode
  and sosreport. Filebeat remained `7.10.2-2`.
- Updated the official Wazuh Filebeat 0.5 module and v4.14.8 alert template
  after reviewing differences; preserved connection settings. Loaded ingest
  pipelines and index template. Configuration and TLS output tests passed.
- Rebooted once into `6.8.0-146-generic`.

Verified result:

- All four Wazuh services active, no failed units or boot error entries.
  Dashboard/API/indexer returned `302`/`401`/`401` after shard recovery.
- All 391 primary shards active, 31 replica shards unassigned as expected
  on this single-node indexer, no initializing shards or pending tasks.
- Filebeat TLS/output test passed after reboot. Today's alert index contained
  a fresh alert timestamp of 04:41:11 UTC at the 04:41:17 UTC verification.
- Root 58% used (42G used, 31G available), index volume 42% used
  (31G used, 44G available); memory available 2.9 GiB, swap used 768 KiB.
- UFW and fail2ban active; unchanged public 443/1514/1515 TCP, rate-limited
  SSH, loopback API/indexer. SSH remains key-only with MaxAuthTries 3.
- AppArmor installer emitted `[: Illegal number: yes`; package configuration
  succeeded and post-reboot checks confirmed active service, loaded module
  and 123 loaded profiles. Dpkg audit was clean.
- All 90 alert indices dated 2026-07-13 through 2026-10-10 remain managed
  by `wazuh-alert-retention-90d`, with no reported action/retry failures.
- Local retention timer enabled/active, last cleanup succeeded at
  03:40:25 UTC; deployed script/service/timer hashes match the repository.
- No manual alert, index, queue or historical backup deletion performed.
- No reboot marker remains. Only `libopeniscsiusr` and `open-iscsi` remain
  deferred by Ubuntu phasing; these were not forced.

Agents and follow-up:

- Initial full inventory: 13 remote agents active, 22 disconnected.
  Final inventory: 14 active, 21 disconnected, none never connected, plus
  the active local manager. All nine listed server agents are active.
- `043 MBP-PCZ` was disconnected with all five local agent processes stopped.
  Its launchd job was loaded/running, so that alone did not prove agent health.
  Started the installed 4.14.7 agent; all five processes ran, and the manager
  confirmed it Active after the server reboot. The reason for the earlier
  failed startup remains unverified. No agent re-enrollment was needed.
- Mac route to Wazuh used en0 via 10.10.10.1 and TCP 1514 was reachable.
- `021 NUC-MTX3` remains disconnected, last keepalive 2026-10-10 04:10:18 UTC,
  before this maintenance round. Its newer contact confirms it has reported
  since September; current workstation state remains unverified.
- Recheck phased updates and Mac agent startup on the next round. Consider
  upgrading the Mac agent separately from its current 4.14.7 version.

References:

- [Wazuh 4.14.8 release notes](https://documentation.wazuh.com/current/release-notes/release-4-14-8.html)
- [Central component upgrade guide](https://documentation.wazuh.com/current/upgrade-guide/upgrading-central-components.html)

## 2026-09-13 - Routine Updates, Reboot, And Retention Verification

Date: 2026-09-13 12:04 CEST

Maintainer: Codex with Peter

Host before:

- Verified SSH alias `format-wazuh` targets `root@116.203.114.188:22`;
  hostname and public IPv4/IPv6 match the runbook.
- Ubuntu 24.04.4 LTS, kernel `6.8.0-139-generic`, uptime 8 days 2 hours
  43 minutes. A reboot marker already existed for `libc6`.
- Wazuh remains package/systemd-managed at `4.14.7-1`, with Filebeat
  `7.10.2-2`. No Docker/Compose binaries or Docker/Portainer units found.
- Root 59% used (42G used, 30G available); index volume 36% used
  (27G used, 48G available). Memory available 3.4 GiB; swap used 971 MiB.
- All core Wazuh services active; no failed units or Wazuh service journal
  warnings in the preceding 24 hours.

Maintenance performed:

- Refreshed apt metadata. Both upgrade simulations showed six upgrades,
  zero additions, zero removals, and zero held packages; dpkg audit was clean.
- Applied `apt-get upgrade` with removals prohibited and existing modified
  package configuration preserved:
  `base-files` and `motd-news-config` to `13ubuntu10.5`;
  `python-apt-common` and `python3-apt` to `2.7.7ubuntu5.3`;
  `python3-distupgrade` and `ubuntu-release-upgrader-core` to `1:24.04.29`.
- Rebooted once to complete the pre-existing library restart requirement.
  No distribution release upgrade was run.

Host after and checks:

- Ubuntu now identifies as 24.04.5 LTS after the base-files update.
  Kernel remains `6.8.0-139-generic`; Wazuh and Filebeat versions unchanged.
- All four core services active. Dashboard/API/indexer responses recovered to
  `302`/`401`/`401`; Filebeat output test passed, including TLS verification.
- Indexer recovered from startup red to expected single-node yellow: all
  382 primary shards active, 30 replicas unassigned, no initializing shards
  or pending tasks. Manager indexer connectors logged successful initialization.
- No failed systemd units. Final boot error scan contained one SSH connection
  reset entry; startup indexer warnings resolved as recovery completed.
- UFW remains active with public 443/1514/1515 TCP and rate-limited SSH.
  Fail2ban sshd jail active with three banned sources. SSH remains key-only
  with password/keyboard-interactive authentication disabled and MaxAuthTries 3.
- Listener scope unchanged: dashboard and agents public; API and indexer
  bound to loopback. Local Mac route uses en0 through 10.10.10.1;
  agent endpoint TCP 1514 and 1515 reachable after reboot.
- Root 57% used (41G used, 31G available); index volume 36% used
  (27G used, 48G available). Memory available 2.9 GiB; swap used 512 KiB.
- Retention timer enabled and active; today's 03:36:17 UTC run succeeded.
  Deployed script/service/timer hashes match the tracked files.
- All 90 alert indices, 2026-06-16 through 2026-09-13, managed by
  `wazuh-alert-retention-90d`; no reported ISM action/retry failures in preflight.
- Preflight alert tree 3.7G and queue 16G. Historical archive
  `/root/wazuh-backup-2025-08-03.tar.gz` remains present at 9.6G; existence
  does not establish a current tested backup. No manual data deletion performed.
- Final apt simulation: zero upgrades/additions/removals/held packages.
  No reboot marker remains.

Agent inventory and follow-up:

- Full inventory initially showed 13 remote agents active and 22 disconnected;
  final inventory showed 12 active, 23 disconnected, no never-connected agents,
  plus the active local manager. The prior round's `-lc` command filtered to
  connected agents and did not establish that every enrolled agent was active.
- Mac `043 MBP-PCZ` and all nine listed server agents are active. A duplicate
  MBP-PCZ enrollment request was rejected during startup; canonical 043
  reconnected and its registration was left unchanged.
- `021 NUC-MTX3` (Windows 11 Pro, agent 4.14.6) last keepalive was
  2026-09-13 09:56:34 UTC, before this round began. It initially displayed
  Active but later Disconnected. No matching rejection was found in the
  inspected recent manager log; workstation power/network/service state
  remains unverified and should be checked separately.
- Continue verifying both retention policies during future maintenance rounds.

## 2026-09-05 - Routine Maintenance And Kernel Reboot

Date: 2026-09-05 09:20 CEST

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-138-generic`; installed kernel meta-package already
  pointed to `6.8.0-139.139` and a reboot was pending.
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and `wazuh-dashboard` at
  `4.14.7-1`; `filebeat` at `7.10.2-2`.
- Uptime: about 12 days, 17 hours, 42 minutes.
- Root filesystem: 75G total, 43G used, 30G free, 60% used.
- Wazuh data volume: 79G total, 28G used, 47G free, 37% used.
- Memory: 7.6 GiB total, about 3.2 GiB available, 1.0 GiB swap used.

Maintenance performed:

- Refreshed apt package metadata and simulated both `upgrade` and
  `full-upgrade`; both showed the same nine upgrades with no additions,
  removals, or held packages.
- Upgraded Byobu, procps libraries and tools, Python 3.12 runtime packages,
  and `open-vm-tools`. Existing package configuration was preserved.
- Rebooted once to activate the already-installed `6.8.0-139-generic`
  kernel and complete deferred service restarts.

Host after:

- Running kernel: `6.8.0-139-generic`.
- Wazuh and Filebeat package versions unchanged.
- Root filesystem: 75G total, 42G used, 31G free, 58% used.
- Wazuh data volume: 79G total, 27G used, 48G free, 37% used.
- Memory after warm-up: 7.6 GiB total, about 3.0 GiB available, no swap used.

Checks:

- SSH checked: OK. The `format-wazuh` alias resolved to
  `root@116.203.114.188` and worked before and after reboot.
- Firewall checked: OK. `ufw` remains active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp` for IPv4 and IPv6.
- Fail2ban checked: OK. The `sshd` jail is active.
- System health checked: OK. No failed systemd units or boot-level error
  messages were reported after reboot.
- Wazuh deployment model checked: OK. Wazuh remains package/systemd-managed;
  Docker, Compose, Swarm, and Portainer remain absent.
- Wazuh services checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active.
- Wazuh endpoints checked: OK. After normal startup recovery, the dashboard
  returned `302`, while the API and indexer returned expected `401` responses.
- Indexer health checked: OK. The single-node cluster is expected yellow with
  all 381 primary shards active and 31 replica shards unassigned.
- Agents checked: OK. All listed agents were active, including
  `043 MBP-PCZ`.
- Agent endpoint checked: OK. `wazuh-agent.format.lu` accepted TCP connections
  on `1514` and `1515`; the Mac route to the server remained on `en0`.
- Retention checked: OK. The local timer is enabled and active, its September
  5 run succeeded, and deployed script and unit hashes match the tracked files.
- Index retention checked: OK. All 90 alert indices, dated 2026-06-08 through
  2026-09-05, are managed by `wazuh-alert-retention-90d`.
- Local storage retention checked: OK. Local alerts use about 3.8G, queue data
  uses about 15G, and neither was manually deleted during maintenance.
- Backup archive checked: Present and untouched at
  `/root/wazuh-backup-2025-08-03.tar.gz` (9.6G).
- Remaining apt upgrades checked: None. A final full-upgrade simulation showed
  zero changes.
- Reboot requirement checked: No reboot marker remains.

Notes:

- The dashboard and indexer briefly returned `503` while primary shards were
  restoring after reboot. They recovered without intervention.
- No Wazuh index, alert file, queue data, configuration, certificate,
  enrollment key, or backup archive was manually deleted.

Follow-up:

- Continue checking the 90-day index policy and daily local retention timer in
  each maintenance round.
- Decide separately whether the historical 9.6G archive should remain on the
  host.

## 2026-08-23 - OS Maintenance, Reboot, And Agent Route Repair

Date: 2026-08-23 15:45 CEST

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-136-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and `wazuh-dashboard` at `4.14.7-1`
- `filebeat` package: `7.10.2-2`
- Uptime: about 18 days, 22 hours, 19 minutes.
- Root filesystem: 75G total, 61G used, 12G free, 85% used.
- Wazuh data volume: 79G total, 61G used, 15G free, 82% used.
- Memory: 7.6 GiB total, about 3.4 GiB available, 1.4 GiB swap used.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-138-generic`
- Wazuh packages unchanged at `4.14.7-1`
- `filebeat` package unchanged at `7.10.2-2`
- Root filesystem after retention enforcement: 75G total, 43G used, 30G free, 60% used.
- Wazuh data volume after retention enforcement: 79G total, 28G used, 48G free, 37% used.
- Memory after reboot and warm-up: 7.6 GiB total, about 2.8 GiB available, 14 MiB swap used.

Checks:

- SSH checked: OK. The `format-wazuh` alias still resolves to `116.203.114.188` and worked before and after reboot.
- Firewall checked: OK. `ufw` remains active with inbound `443/tcp`, `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. The `sshd` jail is active; one source was banned at inspection time.
- System health checked: OK. No failed systemd units were reported before or after maintenance.
- Wazuh deployment model checked: OK. Wazuh remains package/systemd-managed; Docker is absent.
- Wazuh services checked: OK. `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` are active.
- Wazuh endpoints checked: OK. Final local checks returned `302` from the dashboard, `401` from the API, and `401` from the indexer.
- Indexer health checked: OK. The single-node cluster recovered to expected yellow with all 692 primary shards active and 31 replica shards unassigned.
- Searchable alert retention applied: Created ISM policy `wazuh-alert-retention-90d` with a `wazuh-alerts-*` template, attached it to all 195 existing alert indices, and verified the newest retained index is managed.
- Initial index retention enforced: Deleted the exact 104 daily alert indices dated 2026-02-10 through 2026-05-24. The remaining 91 indices run from 2026-05-25 through 2026-08-23 and are all managed by the 90-day policy.
- Local alert retention applied: Installed and enabled `wazuh-local-alert-retention.timer`, scheduled daily around 03:35 UTC with randomized delay. Its first successful run removed 694 dated alert and checksum files older than 30 days, reclaiming 18.36 GiB.
- Local alert safety checked: OK. Live `alerts.log` and `alerts.json` remained present, the oldest retained dated file is from 2026-07-24, and the local alert tree now uses about 4.6 GiB.
- Internal and queue retention checked: OK. `monitord.keep_log_days=31` remains unchanged, and `/var/ossec/queue` remained untouched at about 16 GiB.
- Agent checked: OK after route repair. `043 MBP-PCZ` returned to `Active` after the Mac route for `116.203.114.188` was changed from OpenVPN interface `utun7` to the local Wi-Fi gateway.
- Persistent VPN route checked: OK. The OpenVPN Connect profile now ignores only the server-pushed route for `116.203.114.188` and adds that host through `net_gateway`. After a full VPN disconnect and reconnect, the Wazuh host used gateway `10.115.56.1` on `en0`, while `188.245.43.92` remained routed through `192.168.113.1` on `utun7`. TCP ports `1514` and `1515` remained reachable and agent `043 MBP-PCZ` was `Active` on the manager.
- Listening ports checked: OK. SSH `22`, dashboard `443`, agent traffic `1514`, enrollment `1515`, local API `55000`, and local indexer `9200`/`9300` remain as expected.
- Apt upgrade applied: Yes. Applied 19 routine OS and security updates covering Apport, console setup, Kerberos libraries, QEMU guest agent, Snap, Vim, Wget, and related packages. Wazuh itself was already current and was not upgraded.
- Pending apt upgrades checked: One phased `open-vm-tools` update remains. It was not forced outside Ubuntu's rollout phase.
- Reboot requirement checked: OK. Rebooted into `6.8.0-138-generic`; no reboot marker remained.

Notes:

- The pre-existing unused ISM policy `60` had no template and managed zero indices. It was removed after the new policy was attached and verified.
- The 9.6G historical archive at `/root/wazuh-backup-2025-08-03.tar.gz` remains untouched.
- The Mac route exception is persistent in the OpenVPN Connect profile using `pull-filter ignore` for the Wazuh host route plus an explicit `net_gateway` route. A timestamped local backup of the original profile was retained before editing.
- Deletion was limited to the 104 previewed alert indices older than 90 days and dated local alert/checksum files older than 30 days. No queue data, current logs, configuration, certificate, enrollment key, or backup archive was deleted.

Follow-up:

- Monitor the ISM policy and local retention timer during future maintenance rounds.
- Recheck the Wazuh route and agent status if the OpenVPN profile is replaced or re-imported in the future.
- Decide separately whether the 9.6G historical archive should remain on the host.

## 2026-08-04 - Wazuh Upgrade And Reboot

Date: 2026-08-04

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-136-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and `wazuh-dashboard` at `4.14.6-1`
- `filebeat` package: `7.10.2-2`
- Uptime: about 2 weeks, 2 days, 7 hours, 21 minutes.
- Root filesystem: 75G total, 59G used, 13G free, 83% used.
- Wazuh data volume: 79G total, 56G used, 19G free, 76% used.
- Memory: 7.6 GiB total, about 3.4 GiB available, 1.2 GiB swap used.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-136-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and `wazuh-dashboard` at `4.14.7-1`
- `filebeat` package: `7.10.2-2`
- Root filesystem after package-cache cleanup: 75G total, 57G used, 16G free, 79% used.
- Wazuh data volume: 79G total, 55G used, 20G free, 74% used.
- Memory after reboot and warm-up: 7.6 GiB total, about 3.1 GiB available, negligible swap used.

Checks:

- SSH checked: OK. `ssh format-wazuh` resolves to `116.203.114.188` and worked through the configured alias.
- Firewall checked: OK. `ufw` remains active with inbound `443/tcp`, `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail are active; three sources were banned at inspection time.
- System health checked: OK. `systemctl --failed` reported 0 failed units.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker remains absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` are active. Local checks returned `302` from `https://127.0.0.1/`, `401` from `https://127.0.0.1:55000/`, and `401` from `https://127.0.0.1:9200/`.
- Agent list checked: OK. `agent_control -lc` listed the local manager and enrolled active agents, including `043 MBP-PCZ`.
- Public/listening ports checked: OK. Listening ports remain SSH `22`, Wazuh enrollment `1515`, Wazuh agent events `1514`, dashboard `443`, Wazuh API local `127.0.0.1:55000`, and indexer local `127.0.0.1:9200`/`9300`.
- Apt upgrade applied: Yes. Upgraded `wazuh-manager`, `wazuh-indexer`, and `wazuh-dashboard` to `4.14.7-1`, `libssl3t64` and `openssl` to `3.0.13-0ubuntu3.12`, `tzdata` to `2026c-0ubuntu0.24.04.1`, and `distro-info-data` to `0.72-0ubuntu0.24.04.1`.
- Pending apt upgrades checked: OK. No package upgrades remained after maintenance.
- Upgrade simulation checked: OK. `apt-get -s upgrade` and `apt-get -s full-upgrade` both reported 7 upgraded, 0 newly installed, 0 removed, and 0 not upgraded.
- Reboot requirement checked: OK. Reboot completed and no reboot marker remained afterward.

Notes:

- No Wazuh indices, configuration, certificates, logs, or backup archives were deleted.
- During post-reboot warm-up the indexer was red while primary shards recovered in batches of four. Allocation diagnostics reported temporary recovery throttling with in-sync shard stores. The cluster recovered to yellow with all 630 primary shards active, 30 replica shards unassigned as expected for this single-node indexer, and the dashboard returned to HTTP `302`.
- Clearing downloaded apt package installers after the successful upgrade reduced root usage from a transient 90% to 79%.
- A historical 10G archive remains at `/root/wazuh-backup-2025-08-03.tar.gz`; it was identified but left untouched.

Follow-up:

- Continue monitoring Wazuh index growth and retention; the data volume is 74% used.
- Decide separately whether the 10G historical archive in `/root` should be retained or moved off-host.

## 2026-07-19 - Mid-Month Maintenance Round

Date: 2026-07-19

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-134-generic`
- Installed kernel package: `linux-image-virtual=6.8.0-136.136`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` at `4.14.6-1`
- `filebeat` package: `7.10.2-2`
- Uptime: about 14 days, 15 hours.
- Root filesystem: 75G total, 54G used, 18G free, 75% used.
- Wazuh data volume: 79G total, 50G used, 25G free, 68% used.
- Memory: 7.6 GiB total, about 3.4 GiB available, 1.5 GiB swap used.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-136-generic`
- Wazuh packages unchanged at `4.14.6-1`
- `filebeat` package unchanged at `7.10.2-2`
- Root filesystem: 75G total, 54G used, 19G free, 75% used.
- Wazuh data volume: 79G total, 50G used, 25G free, 67% used.
- Memory after warm-up: 7.6 GiB total, about 2.9 GiB available, about 9.8 MiB
  swap used.

Checks:

- SSH checked: OK. `ssh format-wazuh` worked through the configured alias
  before and after reboot.
- Local route checked: OK after cleanup. Removed stale local OpenVPN host
  routes for `188.245.43.92` and `116.203.114.188`; both routed through `en0`
  at final verification.
- Firewall checked: OK. `ufw` remains active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail are active.
- System health checked: OK. `systemctl --failed` reported 0 failed units.
- SSH hardening checked: OK. Password authentication remains disabled,
  public-key authentication remains enabled, and `MaxAuthTries` remains 3.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker,
  Compose, Swarm, and Portainer remain absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active after reboot. Final local
  checks returned `401` from `https://127.0.0.1:55000/`, `401` from
  `https://127.0.0.1:9200/`, and `302` from `https://127.0.0.1/`.
- Agent list checked: OK. `043 MBP-PCZ` remained `Active`, and the local Mac
  Wazuh agent processes were running.
- Agent endpoint checked: OK. `wazuh-agent.format.lu` accepted TCP connections
  on `1514` and `1515` after stale local routes were removed.
- Apt upgrade applied: Yes. Ran `apt-get update`, `apt-get upgrade`, and
  `apt-get full-upgrade`.
- Remaining apt upgrades checked: OK. No package upgrades remained after
  maintenance.
- Reboot requirement checked: OK. Rebooted into `6.8.0-136-generic`; no
  reboot marker remained afterward.

Package changes:

- `apport` and related Python packages `2.28.2-0ubuntu0.1`
- `plymouth` packages `24.004.60-1ubuntu7.2`
- `linux-image-virtual` `6.8.0-136.136`

Notes:

- Wazuh application packages did not change in this pass.
- The dashboard returned temporary HTTP `503` for several minutes after reboot
  while the indexer and dashboard finished warming up. It later returned the
  normal HTTP `302`.
- Wazuh disk use is still worth watching: root stayed around 75%, and the Wazuh
  data volume is now around 67%.
- The local OpenVPN host routes returned again and had to be removed again
  before final checks.

Follow-up:

- Keep watching Wazuh disk growth before it crosses the comfort line.
- Watch for OpenVPN recreating stale Hetzner host routes; this has now caused
  Wazuh verification or agent connectivity trouble repeatedly.

## 2026-07-04 - Maintenance Round

Date: 2026-07-04

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-124-generic`
- Installed kernel package: `linux-image-virtual=6.8.0-134.134`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` at `4.14.5-1`
- `filebeat` package: `7.10.2-2`
- Uptime: about 19 days, 23 hours
- Root filesystem: 75G total, 54G used, 19G free, 75% used.
- Wazuh data volume: 79G total, 46G used, 29G free, 62% used.
- Memory: 7.6 GiB total, about 3.3 GiB available, 1.2 GiB swap used.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-134-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` at `4.14.6-1`
- `filebeat` package unchanged at `7.10.2-2`
- Uptime at final verification: about 1 minute when service checks were green.
- Root filesystem: 75G total, 55G used, 18G free, 76% used.
- Wazuh data volume: 79G total, 46G used, 29G free, 62% used.
- Memory: 7.6 GiB total, about 3.2 GiB available, 0B swap used.

Checks:

- SSH checked: OK. `ssh format-wazuh` worked through the configured alias.
- Firewall checked: OK. `ufw` remains active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail are active.
- System health checked: OK. `systemctl --failed` reported 0 failed units.
- SSH hardening checked: OK. Password authentication remains disabled,
  public-key authentication remains enabled, and `MaxAuthTries` remains 3.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker,
  Compose, Swarm, and Portainer remain absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active after the upgrade and reboot.
  Final local checks returned `401` from `https://127.0.0.1:55000/`, `401`
  from `https://127.0.0.1:9200/`, and `302` from `https://127.0.0.1/`.
- Agent list checked: OK after local repair. `043 MBP-PCZ` returned to
  `Active`.
- Local Mac agent checked: OK after route and launchd repair. The local Wazuh
  agent was installed at `/Library/Ossec` but stopped; stale host routes through
  OpenVPN interface `utun7` caused TCP 1514/1515 timeouts. Removing the
  `116.203.114.188/32` and `188.245.43.92/32` routes restored direct `en0`
  routing and port connectivity. A direct foreground `wazuh-agentd -fddd` test
  connected and received agent ACKs, and `launchctl kickstart -k
  system/com.wazuh.agent` then restored the normally supervised agent stack.
- Apt upgrade applied: Yes. Ran `apt-get update`, `apt-get upgrade`, and
  `apt-get full-upgrade`.
- Remaining apt upgrades checked: OK. No package upgrades remained after
  maintenance.
- Reboot requirement checked: OK. Rebooted into `6.8.0-134-generic`; no
  reboot marker remained afterward.

Package changes:

- Wazuh `4.14.6-1` for `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard`
- `iproute2` `6.1.0-1ubuntu6.4`
- `kpartx` and `multipath-tools` `0.9.4-5ubuntu8.2`
- `qemu-guest-agent` `1:8.2.2+ds-0ubuntu1.17`
- `linux-image-virtual` already installed at `6.8.0-134.134`; reboot moved
  the running kernel to `6.8.0-134-generic`

Notes:

- Recent warning logs are dominated by expected internet background noise:
  UFW blocks and failed root SSH attempts. `ufw limit` and fail2ban are active.
- Local workstation routes for both Hetzner public IPs initially pointed
  through OpenVPN interface `utun7` via `192.168.113.1`; removing those host
  routes restored direct `en0` routing.
- The dashboard returned temporary HTTP `503` for several minutes after reboot
  while the indexer and dashboard finished warming up. It later returned the
  normal HTTP `302`.
- Disk usage on the Wazuh host continues to climb: root moved from about 68%
  after the 2026-06-14 reboot to 76%, and the Wazuh data volume moved from
  about 54% to 62%.

Follow-up:

- Keep watching Wazuh disk growth before it crosses the comfort line.
- Watch for OpenVPN recreating stale Hetzner host routes; this has now caused
  Wazuh verification or agent connectivity trouble more than once.

## 2026-06-14 - June Maintenance

Date: 2026-06-14

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-124-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` already at `4.14.5-1`
- `filebeat` package: `7.10.2-2`
- `systemctl --failed` reported 0 failed units before maintenance.
- `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` were
  active before maintenance.
- Root filesystem was about 70% used; Wazuh data volume was about 54% used.
- Pending apt work included `apparmor`, `cloud-init`, `libapparmor1`, and
  `libxmlb2`.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-124-generic`
- Wazuh packages unchanged at `4.14.5-1`
- `filebeat` package unchanged at `7.10.2-2`
- Root filesystem after reboot: 75G total, 49G used, 24G free, 68% used.
- Wazuh data volume after reboot: 79G total, 40G used, 35G free, 54% used.
- Uptime at verification: about 8 minutes.

Checks:

- SSH checked: OK. `ssh format-wazuh` worked before reboot and after the local
  workstation's OpenVPN route to the host was removed.
- Firewall checked: OK. `ufw` remained active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail remained active.
- System health checked: OK. `systemctl --failed` reported 0 failed units
  after maintenance.
- Disk checked: OK. Root and Wazuh indexer volume still have free space.
- Memory checked: OK. About 2.9 GiB remained available after reboot and swap
  use dropped to about 1 MiB.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker,
  Compose, Swarm, and Portainer remain absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active. Final local checks returned
  `401` from `https://127.0.0.1:55000/`, `401` from
  `https://127.0.0.1:9200/`, and `302` to `/app/login` from
  `https://127.0.0.1/`. `agent_control -lc` showed `MBP-PCZ` as active
  agent `043`.
- Docker checked: OK. Still not installed.
- Portainer checked: OK by deployment evidence. Still not present.
- Public port exposure checked: Not re-run externally during this pass; local
  endpoint and listening behavior remained consistent with the documented
  exposure model.
- Apt upgrade applied: Yes. Ran `apt-get update`, `apt-get upgrade`, and
  `apt-get full-upgrade`.
- Remaining apt upgrades checked: OK. No packages remained upgradable after the
  maintenance pass.
- Reboot requirement checked: OK. `apparmor` required a reboot after the
  package run; no reboot was required after the reboot.

Notes:

- Ubuntu package maintenance updated AppArmor packages to
  `4.0.1really4.0.1-0ubuntu0.24.04.7`, `cloud-init` to
  `26.1-0ubuntu1~24.04.1`, and `libxmlb2` to
  `0.3.24-1~ubuntu0.24.04.1`. Wazuh application package versions did not
  change in this pass.
- `apparmor.postinst` printed `Illegal number: yes` while reloading profiles,
  but apt completed successfully and `apparmor.service` was active after
  reboot.
- During startup, the dashboard again returned temporary HTTP `503` while the
  indexer and saved-object migrations finished initializing. Once warm, it
  returned the normal HTTP `302` redirect to `/app/login`.
- Local OpenVPN routes initially made the host appear unreachable from the
  workstation after reboot; removing the `116.203.114.188/32` and
  `188.245.43.92/32` tunnel routes restored direct verification access.

Follow-up:

- Keep `043 MBP-PCZ` as the canonical Mac agent identity.
- Remember to remove or avoid the local OpenVPN host routes before future
  Wazuh/Hetzner verification checks.

## 2026-05-31 - End-Of-Month Maintenance

Date: 2026-05-31

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-117-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` already at `4.14.5-1`
- `filebeat` package: `7.10.2-2`
- `systemctl --failed` reported 0 failed units before maintenance.
- `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` were
  active before maintenance.
- Root filesystem was about 68% used; Wazuh data volume was about 48% used.
- Pending apt work included `linux-libc-dev`, `snapd`, and a kept-back
  `linux-image-virtual` upgrade.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-124-generic`
- Wazuh packages unchanged at `4.14.5-1`
- `filebeat` package unchanged at `7.10.2-2`
- Root filesystem after reboot: 75G total, 49G used, 24G free, 68% used.
- Wazuh data volume after reboot: 79G total, 36G used, 40G free, 48% used.
- Uptime at verification: roughly 5 minutes when the full service checks were
  green.

Checks:

- SSH checked: OK. `ssh format-wazuh` worked before reboot, disappeared during
  reboot, then took a longer-than-usual recovery window before returning.
- Firewall checked: OK. `ufw` remained active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail remained active.
- System health checked: OK. `systemctl --failed` reported 0 failed units
  after maintenance.
- Disk checked: OK. Root and Wazuh indexer volume still have free space.
- Memory checked: OK. Memory remained within the same general range after
  reboot; swap use dropped back to negligible levels.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker,
  Compose, Swarm, and Portainer remain absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active. Final local checks returned
  `401` from `https://127.0.0.1:55000/`, `401` from
  `https://127.0.0.1:9200/`, and `302` to `/app/login` from
  `https://127.0.0.1/`. After Mac agent cleanup, `agent_control -lc` showed
  `MBP-PCZ` as active agent `043`.
- Docker checked: OK. Still not installed.
- Portainer checked: OK by deployment evidence. Still not present.
- Public port exposure checked: Not re-run externally during this pass; local
  endpoint and listening behavior remained consistent with the documented
  exposure model.
- Apt upgrade applied: Yes. Ran `apt-get update`, `apt-get upgrade`, and
  `apt-get full-upgrade`.
- Remaining apt upgrades checked: OK. No packages remained upgradable after the
  maintenance pass.
- Reboot requirement checked: OK. No reboot required after reboot.

Notes:

- Ubuntu package maintenance updated the host kernel to `6.8.0-124-generic`,
  `linux-libc-dev` to `6.8.0-124.124`, and `snapd` to
  `2.75.2+ubuntu24.04`, but Wazuh application package versions did not change
  in this pass.
- During startup, the dashboard again returned temporary HTTP `503` while the
  indexer and saved-object migrations finished initializing. Once warm, it
  returned the normal HTTP `302` redirect to `/app/login`.
- SSH remained unavailable longer than in the previous maintenance pass, but no
  manual repair was needed once the host completed its startup sequence.
- The Mac agent identity was normalized to `MBP-PCZ`: macOS `HostName`,
  `LocalHostName`, and runtime `hostname` now match, and Wazuh agent `043`
  is active as `MBP-PCZ`.
- Stale Wazuh agent records were removed: `040 p-65787` was registered on
  2026-04-30 but never connected, and `042 MBP-PCZ.local` was the prior Mac
  registration.
- `wazuh-agent.format.lu` remains the intended DNS-only Cloudflare hostname for
  Wazuh agents.

Follow-up:

- Continue using `wazuh-agent.format.lu` for agent enrollment and connectivity
  instead of the dashboard hostname.
- Keep `043 MBP-PCZ` as the canonical Mac agent identity.

## 2026-05-16 - Monthly Maintenance

Date: 2026-05-16

Maintainer: Codex with Peter

Host before:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-111-generic`
- Wazuh packages: `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard` already at `4.14.5-1`
- `filebeat` package: `7.10.2-2`
- `systemctl --failed` reported 0 failed units before maintenance.
- `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` were
  active before maintenance.
- Root filesystem was about 66% used; Wazuh data volume was about 43% used.
- Pending apt work included `distro-info-data`, `open-vm-tools`,
  `linux-libc-dev`, `libheif*`, and a kept-back `linux-image-virtual`
  upgrade.

Host after:

- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-117-generic`
- Wazuh packages unchanged at `4.14.5-1`
- `filebeat` package unchanged at `7.10.2-2`
- Root filesystem after reboot: 75G total, 47G used, 26G free, 65% used.
- Wazuh data volume after reboot: 79G total, 32G used, 44G free, 42% used.
- Uptime at verification: about 5 minutes.

Checks:

- SSH checked: OK. `ssh format-wazuh` worked before reboot, was briefly
  unavailable during startup, then returned normally.
- Firewall checked: OK. `ufw` remained active with inbound `443/tcp`,
  `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`.
- Fail2ban checked: OK. `fail2ban` and the `sshd` jail remained active.
- System health checked: OK. `systemctl --failed` reported 0 failed units
  after maintenance.
- Disk checked: OK. Root and Wazuh indexer volume still have free space.
- Memory checked: OK. Memory remained within normal range after reboot.
- Wazuh deployment model checked: OK. Still package/systemd-managed; Docker,
  Compose, Swarm, and Portainer remain absent.
- Wazuh health checked: OK. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` are active. Local checks returned
  `401` from `https://127.0.0.1:55000/`, `401` from
  `https://127.0.0.1:9200/`, and `302` to `/app/login?` from
  `https://127.0.0.1/` after warm-up. `agent_control -lc` showed active
  agents including `MBP-PCZ` as agent `041`.
- Docker checked: OK. Still not installed.
- Portainer checked: OK by deployment evidence. Still not present.
- Public port exposure checked: Not re-run externally during this pass; local
  listening shape remained consistent with the documented exposure model.
- Apt upgrade applied: Yes. Ran `apt-get update`, `apt-get upgrade`, and
  `apt-get full-upgrade`.
- Remaining apt upgrades checked: OK. No packages remained upgradable after the
  maintenance pass.
- Reboot requirement checked: OK. No reboot required after reboot.

Notes:

- Ubuntu package maintenance updated the host kernel and base OS packages, but
  Wazuh application package versions did not change in this pass.
- During startup, the dashboard temporarily returned HTTP `503` while the
  indexer finished initializing. Once warm, it returned the normal HTTP `302`
  redirect to `/app/login?`.
- SSH briefly returned `connection refused` during late boot before `sshd`
  finished coming back; no manual repair was needed.
- `wazuh-agent.format.lu` remains the intended DNS-only Cloudflare hostname for
  Wazuh agents.

Follow-up:

- Continue using `wazuh-agent.format.lu` for agent enrollment and connectivity
  instead of the dashboard hostname.

## 2026-04-18 - Initial Documentation

Date: 2026-04-18

Maintainer: Codex with Peter

Host before:

- Not inspected in this documentation pass.

Host after:

- Documentation created only.
- Hostname: `format-wazuh`
- SSH alias: `format-wazuh`
- Primary workload: Wazuh
- Portainer: assumed absent until verified

Checks:

- SSH checked: Not checked.
- Firewall checked: Not checked.
- Fail2ban checked: Not checked.
- System health checked: Not checked.
- Disk checked: Not checked.
- Memory checked: Not checked.
- Wazuh deployment model checked: Not checked.
- Wazuh health checked: Not checked.
- Docker checked: Not checked.
- Portainer checked: Not checked; assumed absent until verified.
- Public port exposure checked: Not checked.
- Apt upgrade applied: No.
- Remaining apt upgrades checked: Not checked.
- Reboot requirement checked: Not checked.

Notes:

- Created the initial host runbook for the Wazuh VPS.
- First live maintenance thread should verify hostname, SSH alias, public IP, OS,
  kernel, firewall, Wazuh deployment model, backup paths, and whether Docker or
  Docker Compose is used.

Follow-up:

- Open a dedicated thread from the `format-server-ops` repo and run the
  discovery-first health check before changing the server.

## 2026-04-18 - Discovery-First Host Inspection

Date: 2026-04-18

Maintainer: Codex with Peter

Host before:

- Local SSH alias `format-wazuh` was not defined/resolvable on this workstation.
- Local SSH config contains `hetzner-wazuh` pointing to `116.203.114.188` as
  `root` with `/Users/czibulapeter/.ssh/hetzner-wazuh_ed25519`.
- Connected with `ssh hetzner-wazuh`; remote hostname verified as
  `format-wazuh`.

Host after:

- Hostname: `format-wazuh`
- Provider/model: Hetzner vServer, KVM virtual machine.
- Public IPv4: `116.203.114.188`
- Public IPv6: `2a01:4f8:1c1c:9a62::1/64`
- OS: Ubuntu 24.04.4 LTS
- Running kernel: `6.8.0-107-generic`
- Uptime at inspection: 13 days, 10 hours.
- Root filesystem: `/dev/sda1`, 75G total, 44G used, 29G free, 61% used.
- Hetzner volume: `/dev/sdb`, mounted at `/mnt/HC_Volume_104575658`, 79G
  total, 24G used, 51G free, 33% used.
- Wazuh indexer data is bind-mounted from
  `/mnt/HC_Volume_104575658/wazuh-indexer` to `/var/lib/wazuh-indexer`.
- Memory: 7.6Gi total, 4.2Gi used, 235Mi free, 3.5Gi buff/cache, 3.4Gi
  available; swap 4.0Gi total, 1.4Gi used.

Checks:

- SSH checked: Yes. Effective `sshd` settings show
  `permitrootlogin without-password`, `passwordauthentication no`,
  `kbdinteractiveauthentication no`, `pubkeyauthentication yes`,
  `maxauthtries 3`.
- Firewall checked: Yes. `ufw` active with default deny incoming, allow
  outgoing. Allowed inbound: `443/tcp`, `1514/tcp`, `1515/tcp`, and
  `22/tcp` rate-limited, for IPv4 and IPv6.
- Fail2ban checked: Yes. `fail2ban` active; `sshd` jail active with 7 IPs
  banned at inspection.
- System health checked: Yes. `systemctl --failed` reported 0 failed units.
- Disk checked: Yes. Root and Wazuh indexer volume have available space.
- Memory checked: Yes. Memory pressure acceptable, with swap in use.
- Wazuh deployment model checked: Yes. Wazuh is package/systemd-managed, not
  Docker-based. Active services: `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat`.
- Wazuh health checked: Yes. `wazuh-control status` showed core manager
  services running. Expected inactive components included `wazuh-clusterd`,
  `wazuh-maild`, `wazuh-agentlessd`, `wazuh-integratord`, `wazuh-dbd`, and
  `wazuh-csyslogd`. `agent_control -lc` listed the local manager and active
  enrolled agents. Dashboard on `https://127.0.0.1` returned HTTP 302 to
  login. Wazuh API on `https://127.0.0.1:55000/` returned expected
  unauthenticated JSON. Indexer on `https://127.0.0.1:9200/` returned
  `Unauthorized`.
- Docker checked: Yes. `docker` command not found; no Docker Compose or Swarm
  detected.
- Portainer checked: Yes by deployment evidence. No Docker installation and no
  Portainer deployment found.
- Public port exposure checked: Yes. Listening ports include SSH on `22`,
  Wazuh enrollment on `1515`, Wazuh agent events on `1514`, dashboard on
  public `443`, Wazuh API on local `127.0.0.1:55000`, and indexer on local
  `127.0.0.1:9200`/`9300`.
- Apt upgrade applied: No. No package upgrades were requested or applied.
- Remaining apt upgrades checked: Yes, via `apt list --upgradable`; 16
  packages were listed, mainly `systemd`, `udev`, `apparmor`, `rsyslog`,
  `snapd`, and `ubuntu-drivers-common`. Wazuh packages were already at
  candidate version `4.14.4-1`.
- Reboot requirement checked: Yes. `/var/run/reboot-required` exists.
  Reported packages: `linux-image-6.8.0-110-generic` and `linux-base`.

Notes:

- Wazuh package versions installed: `wazuh-manager 4.14.4-1`,
  `wazuh-indexer 4.14.4-1`, `wazuh-dashboard 4.14.4-1`, and
  `filebeat 7.10.2-2`.
- Wazuh paths verified: `/var/ossec`, `/etc/wazuh-indexer`,
  `/etc/wazuh-dashboard`, `/usr/share/wazuh-indexer`,
  `/usr/share/wazuh-dashboard`, and `/var/lib/wazuh-indexer`.
- Backup/data locations observed: `/var/ossec/backup` exists and is small
  (~60K). Indexer data lives on the Hetzner volume at
  `/mnt/HC_Volume_104575658/wazuh-indexer`. No separate full backup location
  was verified during this pass.
- Recent warning logs were mostly UFW blocks and public internet scan noise.
  Dashboard logs also showed unauthenticated/scanner requests against public
  `443`.
- Current workstation should either add a `format-wazuh` SSH alias pointing to
  the verified host or update this repo's docs to use the existing
  `hetzner-wazuh` alias consistently.

Follow-up:

- Decide whether to install the pending Ubuntu package updates. If updates are
  applied, re-check Wazuh services and plan a reboot window because a reboot is
  already required.
- Verify the intended backup strategy for Wazuh configuration and indexer data;
  the indexer data volume was located, but no full backup target was confirmed.

## 2026-04-18 - Package Maintenance and Reboot

Date: 2026-04-18

Maintainer: Codex with Peter

Host before:

- User confirmed maintenance could be performed immediately.
- User confirmed there is no backup of this host because it stores logging data
  only.
- Added local SSH alias `format-wazuh` pointing to `116.203.114.188` as `root`
  with `/Users/czibulapeter/.ssh/hetzner-wazuh_ed25519`.
- Pre-maintenance host state: Ubuntu 24.04.4 LTS, running kernel
  `6.8.0-107-generic`, uptime 13 days 10 hours.
- `systemctl --failed` reported 0 failed units before maintenance.
- `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` were
  active before maintenance.
- 16 apt upgrades were listed before maintenance.
- `/var/run/reboot-required` existed before maintenance for
  `linux-image-6.8.0-110-generic` and `linux-base`.

Maintenance performed:

- Ran `apt-get update`.
- Ran non-interactive `apt-get upgrade` with existing dpkg config preserved.
- Upgraded 15 packages:
  `apparmor`, `libapparmor1`, `libnss-systemd`, `libpam-systemd`,
  `libsystemd-shared`, `libsystemd0`, `libudev1`, `rsyslog`, `systemd`,
  `systemd-dev`, `systemd-resolved`, `systemd-sysv`, `systemd-timesyncd`,
  `ubuntu-drivers-common`, and `udev`.
- `snapd` was not upgraded because apt deferred it due to Ubuntu phased
  updates.
- Rebooted the host with `systemctl reboot`.

Host after:

- Host returned over SSH as `format-wazuh`.
- Running kernel after reboot: `6.8.0-110-generic`.
- Uptime at post-reboot verification: approximately 1 minute.
- Root filesystem after reboot: `/dev/sda1`, 75G total, 43G used, 30G free,
  59% used.
- Hetzner volume after reboot: `/dev/sdb`, 79G total, 24G used, 51G free,
  32% used.
- Memory after reboot: 7.6Gi total, 4.6Gi used, 1.5Gi free, 1.8Gi buff/cache,
  3.0Gi available; swap 4.0Gi total, 0B used.

Checks:

- SSH checked: Yes. `format-wazuh` alias works and SSH returned after reboot.
- Firewall checked: Yes. `ufw` active with the same allowed inbound ports:
  `443/tcp`, `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`, for IPv4 and
  IPv6.
- Fail2ban checked: Yes. `fail2ban` active; `sshd` jail active after reboot.
- System health checked: Yes. `systemctl --failed` reported 0 failed units
  after reboot.
- Disk checked: Yes. Root and Wazuh indexer volume have available space.
- Memory checked: Yes. Memory and swap state acceptable after reboot.
- Wazuh deployment model checked: Yes. Still package/systemd-managed.
- Wazuh health checked: Yes. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` active after reboot. `wazuh-control status`
  showed core manager services running. `agent_control -lc` listed the local
  manager and active enrolled agents. Wazuh API returned the expected
  unauthenticated JSON. Indexer returned expected `Unauthorized`. Dashboard
  initially returned temporary HTTP 503 during startup, then returned normal
  HTTP 302 to `/app/login?` after warm-up.
- Docker checked: Not rechecked during upgrade; prior same-day discovery found
  Docker absent.
- Portainer checked: Not rechecked during upgrade; prior same-day discovery
  found no Docker/Portainer deployment.
- Public port exposure checked: Yes. Listening ports after reboot: SSH `22`,
  Wazuh enrollment `1515`, Wazuh agent events `1514`, dashboard `443`, Wazuh
  API local `127.0.0.1:55000`, and indexer local `127.0.0.1:9200`/`9300`.
- Apt upgrade applied: Yes.
- Remaining apt upgrades checked: Yes. Only `snapd` remained listed, deferred
  by phased updates.
- Reboot requirement checked: Yes. No reboot required after reboot.

Notes:

- No entries were reported by `journalctl -b -p err..alert` after the reboot.
- Dashboard logs showed expected startup-time OpenSearch connection errors
  while the indexer was still coming up. The dashboard recovered and returned
  the normal login redirect after warm-up.
- No data cleanup, Docker prune, or Wazuh data deletion was performed.

Follow-up:

- Recheck `apt list --upgradable` later; `snapd` should become available once
  Ubuntu phased updates include this host.
- Keep the `format-wazuh` SSH alias in local SSH config as the primary alias.

## 2026-05-03 - Bi-Monthly Maintenance

Date: 2026-05-03

Maintainer: Codex with Peter

Host before:

- Maintenance started via `ssh format-wazuh`.
- Remote host verified as `format-wazuh` at `116.203.114.188`.
- Pre-maintenance system state: Ubuntu 24.04.4 LTS, kernel
  `6.8.0-110-generic`, uptime 14 days 12 hours.
- `systemctl --failed` reported 0 failed units before maintenance.
- `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and `filebeat` were
  active before maintenance.
- Firewall and fail2ban were active before maintenance.
- Docker remained absent; this is still a package/systemd Wazuh deployment.
- Available upgrades before maintenance:
  `iproute2`, `linux-image-virtual`, `linux-libc-dev`, `snapd`,
  `ubuntu-pro-client`, `ubuntu-pro-client-l10n`, `wazuh-manager`,
  `wazuh-indexer`, and `wazuh-dashboard`.
- No reboot was required before maintenance.

Maintenance performed:

- Ran `apt-get update`.
- Ran non-interactive `apt-get upgrade` with existing dpkg config preserved.
- First upgrade pass upgraded:
  `iproute2`, `linux-libc-dev`, `snapd`, `ubuntu-pro-client`,
  `ubuntu-pro-client-l10n`, `wazuh-manager`, `wazuh-indexer`, and
  `wazuh-dashboard`.
- `apt-get upgrade` kept back `linux-image-virtual`, so an `apt-get -s
  full-upgrade` simulation was run to confirm it would only advance the kernel
  meta-package and install the matching new kernel/modules.
- Ran non-interactive `apt-get full-upgrade` with existing dpkg config
  preserved.
- Full-upgrade installed `linux-modules-6.8.0-111-generic`,
  `linux-image-6.8.0-111-generic`, and upgraded `linux-image-virtual` to
  `6.8.0-111.111`.
- Rebooted the host with `systemctl reboot`.

Host after:

- Host returned over SSH as `format-wazuh`.
- Running kernel after reboot: `6.8.0-111-generic`.
- Uptime at post-reboot verification: approximately 1 minute.
- Root filesystem after reboot: `/dev/sda1`, 75G total, 44G used, 28G free,
  62% used.
- Hetzner volume after reboot: `/dev/sdb`, 79G total, 28G used, 47G free,
  38% used.
- Memory after reboot: 7.6Gi total, 4.4Gi used, 116Mi free, 3.4Gi buff/cache,
  3.2Gi available; swap 4.0Gi total, almost unused.

Checks:

- SSH checked: Yes. `format-wazuh` alias worked before and after reboot.
- Firewall checked: Yes. `ufw` active with the same allowed inbound ports:
  `443/tcp`, `1514/tcp`, `1515/tcp`, and rate-limited `22/tcp`, for IPv4 and
  IPv6.
- Fail2ban checked: Yes. `fail2ban` active; `sshd` jail active before and
  after reboot.
- System health checked: Yes. `systemctl --failed` reported 0 failed units
  before maintenance, after package upgrades, and after reboot.
- Disk checked: Yes. Root and Wazuh indexer volume have available space.
- Memory checked: Yes. Memory and swap state acceptable before and after
  maintenance.
- Wazuh deployment model checked: Yes. Still package/systemd-managed; Docker
  remains absent.
- Wazuh health checked: Yes. `wazuh-manager`, `wazuh-indexer`,
  `wazuh-dashboard`, and `filebeat` remained active after the package upgrades
  and again after reboot. `wazuh-control status` showed core manager services
  running. `agent_control -lc` listed the local manager and active enrolled
  agents. Wazuh API returned expected unauthenticated JSON. Indexer returned
  expected `Unauthorized`. Dashboard initially returned temporary HTTP 503
  during reboot warm-up, then returned normal HTTP 302 to `/app/login?`.
- Docker checked: Yes. `docker` command not found; no Docker Compose or Swarm
  present.
- Portainer checked: Yes by current deployment evidence. No Docker/Portainer
  deployment found.
- Public port exposure checked: Yes. Listening ports after reboot: SSH `22`,
  Wazuh enrollment `1515`, Wazuh agent events `1514`, dashboard `443`, Wazuh
  API local `127.0.0.1:55000`, and indexer local `127.0.0.1:9200`/`9300`.
- Apt upgrade applied: Yes.
- Remaining apt upgrades checked: Yes. None remained after full-upgrade and
  reboot.
- Reboot requirement checked: Yes. Reboot required after kernel install; no
  reboot required after the reboot completed.

Notes:

- Updated package versions verified after maintenance:
  `wazuh-manager 4.14.5-1`, `wazuh-indexer 4.14.5-1`,
  `wazuh-dashboard 4.14.5-1`, `filebeat 7.10.2-2`,
  `linux-image-virtual 6.8.0-111.111`, `linux-image-6.8.0-111-generic
  6.8.0-111.111`, `snapd 2.74.1+ubuntu24.04.4`, `iproute2 6.1.0-1ubuntu6.3`,
  and `ubuntu-pro-client 37.2ubuntu~24.04`.
- Dashboard logs again showed expected startup-time OpenSearch connection
  errors while the indexer was still coming up after reboot. The dashboard
  recovered and returned the normal login redirect after warm-up.
- The only `journalctl -b -p err..alert` entry after reboot was an SSH
  brute-force attempt that exhausted auth tries for an invalid user.
- No Docker cleanup, Wazuh data cleanup, or backup manipulation was performed.

Follow-up:

- Next routine maintenance should start from Wazuh `4.14.5` and kernel
  `6.8.0-111-generic` as the current baseline.
- Continue watching public dashboard exposure on `443/tcp`; the service is
  protected by authentication and UFW but still receives regular internet scan
  traffic.

## Maintenance Template

Date:

Maintainer:

Host before:

Host after:

Checks:

- SSH checked:
- Firewall checked:
- Fail2ban checked:
- System health checked:
- Disk checked:
- Memory checked:
- Wazuh deployment model checked:
- Wazuh health checked:
- Docker checked:
- Portainer checked:
- Public port exposure checked:
- Apt upgrade applied:
- Remaining apt upgrades checked:
- Reboot requirement checked:
- Notes:
- Follow-up:
