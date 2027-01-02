<!-- markdownlint-disable MD024 -->
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.3.0] - Planned (2026-10-09)

### Proposed

- Design automatic remote Sony ICD-PX370 ingestion through either MacBook Air with a persistent offline outbox and authenticated transfer to mimir.
- Extend the existing SHA-256 SQLite ledger to provide server-authoritative deduplication, atomic durable upload receipts and resumable recovery across machines.
- Preserve the existing mimir/Odin/Obsidian processing path and direct-mimir one-week guarded recorder pruning; remote MacBooks never delete Sony recordings.
- Add backlog LGB-044 through LGB-047 and `docs/remote-ingestion.md` for design, security, acceptance and rollout.

**Release not promoted:** Remote ingestion is implemented on the feature branch
and described under Unreleased. No production deployment or tag; current
production version remains 1.2.3.

## [Unreleased]

### Changed

- Require a nonblank read token distinct from the action token before `serve-api`
  starts. Anonymous reads require explicit loopback-only opt-in. Configure the
  read token before restarting existing supervised installations.

### Fixed

- Validate read-only discovery of large existing source jobs in bounded pages;
  keep the complete repair-plan and per-window write limits unchanged.

### Fixed

- Wait briefly for the exact stopped recovery container to finish asynchronous
  removal, requiring a fresh empty volume check and refusing other consumers.

### Removed

- Stop tracking the root `secrets.yaml` recovery snapshot and ignore local
  copies. Back up any needed copy outside the checkout before updating.

### Changed

- Report bounded consumer identity/state when the post-recovery volume check
  refuses exclusivity; preserve its refusal and keep startup closed.

### Fixed

- Reuse the previously proven18GiB/2CPU named graph restore capacity with36GiB
  available-memory preflight and bounded120-attempt startup allowance. Preserve
  useful startup samples when an exited process remains briefly as a zombie.

### Fixed

- Preserve final living startup evidence when later polls find an exited recovery
  process; repeated missing-process errors no longer erase useful diagnostics.

### Fixed

- Match isolated named recovery to its one-CPU allowance with one recovery
  thread and preserve INFO startup evidence under the unchanged4GiB cap.

### Fixed

- Verify installed public source metadata in a private verifier copy and execute
  the freshly signed installer, allowing successive routine source updates
  under the existing standing maintenance policy without owner signatures.

### Changed

- Resume saved cold recovery through existing machine-only commands, reuse
  verified receipts, and preserve bounded startup diagnostics before process exit.

### Changed

- Explicit standing maintenance delegation replaces per-release owner signatures
  with verified automatic executor and immutable source updates on both hosts.
  Authority changes still require the owner; initial delegation is not activated.

### Fixed

- Bound named graph offline recovery at 4GiB with 8GiB available-memory preflight, preserving 1CPU/network isolation and journal verification; tolerate already-removed recovery containers only after confirming absence.

### Fixed

- Retry the existing fenced recovery watchdog on failure at most three times; enforce its 240-second execution deadline without restarting the repair or weakening transaction-drain checks.

- Check complete repair plans against the shared 5,000-record bound during read-only schema preflight; retain the separate 500-record write batch limit.

- Add a recovery-only SSH gateway profile for the source lock holder, permitting
  only status, outcome and safe cancellation without sharing repair-launch rights.
  The profile remains pending controlled installation.

- Align SOPS deployment settings, the example and backup guide with the verified restricted runtime backup identity, root and rsync mode; preserve the required 168-hour audio retention value during redeployment.

- Keep shared graph-policy validation inside the standalone standard-library-only
  installer so named bundle installation needs no installed project package.

- Process oversized signed graph source plans through successive create-only
  windows of at most 500 records. A new explicitly signed version-3 policy may
  allow source plans up to 5,000 records; existing policy limits are unchanged.
  This candidate does not activate production repair.

- Check required graph uniqueness constraints before arming a named repair guard.

- Allow the restricted repair operator to release a matching guard only after confirmed recovery.

- Prepare an inactive restricted operator handoff for the existing processing locks and recovery guard.

- Start the independent recovery monitor before requesting a graph repair.

- Add a bounded source-account handoff for automatic signed repair plans.

- Retry a closed WAL ledger snapshot with SQLite write-capable access when read-only backup cannot open its missing companion files.

- Prepare repair plans from private copies of contained transcript and insight inputs.

- Reject repair plans that omit a transcript referenced by the ledger.

- Bind transcript and insight evidence fingerprints to the same file contents used to build the graph plan.

- Add a checked, non-overwriting installer for an inactive plan producer; it grants no permissions and is not deployed.

- Refresh candidate repair proof automatically under locks before staging and persist matching recovery state.

- Add a fixed plan producer launcher that checks its installed code is root controlled before use; not deployed.

- Require a pre-seeded unique fixture marker before graph integration tests modify a database.

- Connect candidate named repair preparation to a fixed automated plan producer; separate installation and authority qualification remain outstanding.

- Require the candidate producer proof before named repair staging, preflight and launch; the producer remains unconnected and undeployed.

- Prepare automatic ledger-generated repair plan attestations; this candidate is not wired to production or independently protected.

- Prepare a restricted SSH gateway that forwards only the existing named repair commands without a shell; not deployed.

- Recheck prepared graph repairs against the current ledger under processing locks before staging; this candidate does not establish an independent security boundary.

- Prepare a fixed named-repair dispatcher with constrained actions and root-controlled paths; the candidate is not deployed and still requires independent authority and recovery qualification.

- Prepare a fixed named-repair bundle installer that checks a standing-policy signature and package digest instead of running installer code supplied by the operator; not deployed.

- Exercise a signed standing policy across experimental repair staging and preflight, and reject a changed policy before launch; no live graph access is involved.

- Bind the candidate standing repair policy to the exact repair bundle digest and produce repeatable bundles for the same reviewed revision and dependencies.

- Connect the experimental named-graph runner to the standing-policy check before staging and before launch; this remains undeployed and requires independent trust-boundary qualification.

- Add an unconnected candidate check for a signed standing graph-repair policy, allowing repeat checks without per-repair signatures; not a production authorization boundary.

- Add bounded recovery-only operator commands for an already staged named graph window.

- Connect named graph startup checks to the existing target-bound offline recovery code, without exposing a live operator entry.

- Prepare a persistent startup guard for the named Memgraph service; not activated.

- Add an experimental durable processing stop marker for fixture repair recovery.
- Allow the existing backup and restore commands to use a restricted Odin rsync identity without remote shell or delete permissions.

- Preserve verified completed fixture repair batches across a graph-host restart.

- Reopen a recovered fixture graph and release its lease after target and health checks.

- Add a fixture-only isolated rollback operation after a graph host restart.

- Check that a guarded fixture service supervises its selected graph container.

- Add an experimental fixture startup guard for interrupted graph maintenance.

- Package fixture repair dependencies from checksum-pinned distribution wheels.

- Check the fixture coordinator checkout and use the selected bundle bootstrap.

- Build experimental repair source from a selected Git commit and record the package digest.

- Expose guarded retry and confirmed outcome status for fixture repair runs.

- Reject unsafe ancestor directories when installing experimental graph repair bundles.

- Add an experimental single-batch graph repair path that saves a durable
  recovery identifier before applying a bounded create-only repair.

- Add an experimental independent lock holder that outlives the graph
  maintenance coordinator until remote recovery is confirmed.

- Add experimental cross-host maintenance coordination that checks recovery
  over a fresh connection while holding both Logbook locks.

- Fence IPv4 and IPv6 together during experimental graph maintenance, drain
  pre-existing transactions, and provide a wrapper for both Logbook locks.

- Add an experimental fenced graph-maintenance launcher with a gated worker
  and independent, setup-serialized recovery timer; it is not enabled live.

- Add fail-closed recovery for a fenced graph maintenance worker, stopping the
  worker and draining transactions before outside access is restored.

- Require a held local graph writer lock throughout guarded repair and rollback.

- Coordinate Logbook's graph sync and repair commands with a shared local
  write lock; an occupied lock returns an error for retry.

- Keep unreviewed recordings and recordings with missing final notes out of
  audio cleanup, even after their retention period has elapsed.

- Support a permanent local signing certificate for the Sony mount helper and
  remember it for later rebuilds, preserving its macOS permission identity.
  Verify each signed replacement before installing it; keep the existing helper
  if compilation, signing or verification fails.
- Mark recovered pipeline attempts in watch history and keep the failure filter
  focused on unresolved problems. Preserve the original failure records and
  distinguish historical attempt totals from current job failures.
- Ignore unrelated mount events when the onsite Sony volume is absent, while
  retaining errors for a connected recorder whose recordings cannot be read.

- Keep Odin health checks responsive during transcription and speaker labeling,
  preventing the supervisor from restarting a busy worker. Preserve one-at-a-time
  GPU processing.
- Preserve recorder validation warnings in monitor copy failures, so an absent
  or unreadable recorder folder has an explanation instead of only an exit code.

- Restore ingestion after the development checkout lost the deployed service
  modules. Pin the live supervisor and recorder helper to a validated source
  snapshot so development branch changes cannot remove their code; restore the
  queue recovery allowance and verify service health and completed processing.

- Keep recorder and recovery commands usable without loading the supervisor's
  HTTP client. Repair Mimir's legacy onsite mount helper to use the project
  environment, and document recovery without changing remote ingestion.
- Recognize both Memgraph storage-conflict spellings so production graph retries
  recover, and report only successful jobs in the graph synchronization count.

### Verified

- Transcribed five retained remote recordings on production Odin, published and
  verified the October 9–10 Obsidian logs, and completed their graph updates.
  Repeated processing produced no duplicates. Preserved all pilot audio, paused
  scheduled cleanup, and reconciled a previously deleted dead-letter note through
  the audit trail. See `docs/remote-acceptance.md` for evidence and remaining rollout
  checks. No release tag or version promotion.

### Changed

- Add an experimental, create-only graph repair batch and conflict-detecting
  transactional rollback for isolated evaluation. It is not enabled in the CLI
  or approved for the live graph; uniqueness and endpoint locking need broader
  concurrent-writer and rollout verification. Validate repair IDs and types
  against the existing canonical graph plan before allowing batch creation. Group
  graph operations and allow relationship-only batches for efficient repair.

- Add boot-time, unprivileged supervision for the receiver, API and queue worker,
  with bounded Odin recovery, persistent three-attempt budgets, startup grace,
  recovery history and explicit resets. Keep cleanup disabled and audio retained.
- Expose recovery status in observer snapshots, terminal/web watch and metrics;
  integrate the existing node exporter, Prometheus, Grafana and email alarm route.
  Include tested rules for exhausted recovery, stopped monitoring and stalled
  publication, plus a Logbook Operations dashboard.
- Opening live Mac remote watch retries retained uploads even with Sony unplugged;
  subsequent retries honor persisted backoff and share the scheduled agent's lock.
  The dashboard shows measured upload bytes, receipt waiting and retry countdown.
  Quitting safely leaves unfinished uploads resumable; `--once` remains read-only.
- Remote watch supports guarded eject with `e`, with progress and persistent
  result feedback. Removed the separate `scripts/remote-eject` wrapper.
- Mac buffer history records the last successful and failed activity and displays
  local dates/times, preserving failure history after recovery. Existing buffers
  without timestamps show `Not recorded` until new activity occurs.

- Live remote watch now uses an in-place curses dashboard on Mac agents and the
  existing production curses dashboard on mimir. Includes receipt progress,
  pending size, retry/error details, resize handling and q/Escape/Ctrl-C exit.
  `--once` and explicit `--ui compact` remain available for text output.

- `scripts/remote-watch` now selects the local Mac upload buffer or mimir's
  production watcher from available configuration. Supports explicit `--config`
  and `--env` selection and invocation from outside the checkout.

- Remote app builds select the native Mac compiler architecture explicitly, fixing
  Intel-shell/Apple-Silicon tool mismatches. Compile and verify the signed app in
  a staging directory before replacing an existing package.

- Remote Mac agent runs without a Dock icon while retaining mount/login triggers
  and automatic offline retries. Existing signed packages need rebuilding.

### Added

- Remote terminal watch and guarded eject commands. Eject verifies source and
  retained buffer checksums under the agent lock, works offline, and refuses
  missing, damaged or changing copies without deleting recorder audio.

- Short-command installer for the already-enrolled, separate Mac pilot, avoiding
  long pasted setup blocks and refusing to overwrite installed services.
- Optional automatic SSH tunnel through an existing jump-host alias, with login
  startup, connection health checks and launchd recovery. Package generation does
  not activate services; offline recording buffers remain independent.
- Verified the first traveling MacBook's signed recorder read and isolated SSH
  upload pilot: 25 recordings, matching server checksums, no incomplete uploads.
- Recorded an isolated real-HTTP remote ingestion pilot: two offline agent
  processes recovered into one verified central job, with both buffers retained.
- Redacted remote-device, upload and retry status through the existing observer,
  bounded upload sessions/request deadlines, credential revocation and audit counters.
- Persistent downstream retry state for remote vault and Memgraph synchronization.
- Installation templates, recovery guidance and a physical acceptance checklist.
- Mount-independent queued processing through the existing pipeline, with a shared
  worker lock and UUID-verified recorder association for remote-origin retention.
- Portable Mac agent with persistent offline buffering, read-only Sony access,
  resumable retries and a separately signed mount/login/interval launch package.
- Separate private remote ingestion API with device credential revocation, bounded
  resumable uploads, durable receipts, and central SHA-256 job deduplication.
  No production deployment or version promotion.

### Fixed

- Fix macOS app signing by keeping generated C source in Resources instead of
  the executable directory. Rebuilding repairs previously generated packages;
  a real macOS signing regression check covers fresh and repeated builds.
- Fix clean installation failing because the observer files were included twice
  in the Python package. Add a package-build regression check to the quality gate.
- Preserve finalized job state when previously pruned audio is rediscovered on Sony.
- Recognize the observed spoken-prefix transcription variants "a lock entry" and
  "locked entry" as diary entries, without broad fuzzy matching.
- Add `manage-dead-letters --skip-entity-linking` for a selected-date repair that
  does not rewrite unrelated daily notes; record that choice in the audit trail.

- Fixed the terminal watch dashboard so recently copied, transcribed, diarized,
  and inbox-written jobs appear in the recent finished section, and jobless
  pipeline failures show a run id instead of fake job `#0`.
- Changed the terminal watch dashboard's recent finished and failure rows to
  show readable date/time values instead of long elapsed durations or missing
  failure timestamps.
- Changed watch dashboard timestamps to render in the operator's local
  timezone instead of showing raw UTC snapshot values.
- Changed watch JSON/API snapshot timestamps to use the operator's local
  timezone while preserving Sony recorder timestamps as recorded local times.
- Made the Obsidian vault workflow recover clean fast-forward-only sync
  failures by merging `origin/main` before continuing generated-note writes.
- Excluded the local `.uv-cache` dependency cache from Markdown lint during
  the quality gate.
- Updated stale API and web-watch service version metadata to match the current
  project version.

## [1.2.3] - 2026-05-21

### Added

- Added the latest finished recording-job timestamp to the observer snapshot,
  Web watch header, and terminal watch dashboards.

### Changed

- Changed `scripts/watch` to launch the upgraded curses terminal dashboard by
  default instead of the compact text renderer.
- Changed terminal watch dashboard frames from primitive ASCII borders to
  Unicode box-drawing borders for xterm-compatible terminals.
- Changed the curses watch dashboard to fit the current terminal dimensions,
  preserve the right border column, and redraw immediately after terminal
  resize events.

### Fixed

- Added bounded retries around mounted-recorder transcription and diarization
  so transient odin network failures do not strand copied recordings.
- Made Obsidian CLI note writes verify the target Markdown file exists and fall
  back to atomic filesystem writes when the CLI returns before the file is
  visible to Git.
- Prevented historical vault-sync blockers from failing a mount ingestion run
  after the current run's generated jobs were successfully marked synced.

## [1.2.2] - 2026-05-21

### Added

- `logbook watch --ui curses` now shows local Sony recorder mount status and
  exposes a one-key `[e] eject` action only when the recorder is mounted and no
  pipeline run is active.
- Added tracked operator scripts for `scripts/eject-voice-recorder` and
  `scripts/watch`.

## [1.2.1] - 2026-05-20

### Added

- Added `.codex/lessons-learned.md` for durable Codex workflow, debugging, and
  collaboration lessons separate from the production incident log.

### Changed

- Changed source-audio cleanup to the approved one-week retention gate and made
  the hourly retention LaunchAgent run guarded local and recorder cleanup.

### Fixed

- `logbook watch` now reports recent failed pipeline runs in the failures panel
  and failed count, even when the affected recording jobs later recover.

## [1.2.0] - 2026-05-17

### Added

- Added a modern `logbook watch-web` observer UI served from FastAPI with a
  packaged React/Vite frontend, shadcn-style components, Lucide icons, compact
  progress/stat panels, and automatic day/night appearance from local time.
- Added `logbook watch --ui curses` for a full terminal-only observer dashboard
  with resize-safe panels, progress bars, filters, and live key controls.
- Added `mypy` to the quality gate and raised the changed-line coverage ratchet
  to 97%, guaranteeing more than 96% coverage for changed Python lines.

### Fixed

- Dead-letter assignment to the log route now removes the obsolete generated
  dead-letter note after the replacement log inbox note is written and audited.
- The curses watcher now displays an explicit `[q] quit` control hint and uses
  the same tested quit-key path for `q` and Escape.

### Changed

- Promoted project metadata, API metadata, web UI package metadata, release
  documentation, and packaged watcher assets to `1.2.0`.

## [1.1.0] - 2026-05-15

### Fixed

- Launchd packaging now runs the Sony recorder mount processor through a stable `LogbookMountRunner.app` bundle instead of bare Python, giving macOS privacy/TCC a durable app identity for removable-volume access.
- The deterministic log classifier now accepts `a log entry` as a log-entry trigger phrase and strips the full trigger from generated log content.
- `process-mounted-recorder` now consolidates routed log inbox entries into canonical daily logs before vault-sync marking, preventing log jobs from remaining stuck at `inbox_written`.
- `process-mounted-recorder` now continues local downstream recovery when recorder copy/discovery fails, so already copied, transcribed, or routed jobs can still be finalized even if launchd cannot read the removable volume.
- Vault-sync proof checks now block previously marked jobs if required generated paths are missing from pushed vault `HEAD`, preventing stale `vault_synced_at` evidence from hiding missing notes.
- `process-mounted-recorder` now publishes pending generated vault files before vault-sync marking, recovering final ledger jobs whose notes exist locally but are not yet committed or pushed.
- Fixed `ingest-dry-run` so recorder access failures are reported as controlled warnings instead of crashing on a missing result field.
- Added bounded retry around mounted-recorder copy/discovery so launchd can survive transient removable-volume readiness or access errors.
- Extended mounted-recorder retry coverage for slow Sony volume readiness before launchd gives up on the only mount-triggered run.
- Made non-server CLI commands importable without FastAPI so operator recovery commands can run from lighter Python environments.
- Bounded per-job Memgraph sync from `process-mounted-recorder` so ledger and vault success cannot hang indefinitely behind graph latency.
- Ensured proof-graph sync creates Logbook label `id` indexes, tolerates transient Memgraph index DDL storage locks, and scopes relationship health/repair checks to managed Logbook relationships.

### Added

- Documented the proposed LGB-039 independent pipeline observer/watch program, including read-only observer telemetry, compact CLI/API snapshot requirements, progress/ETA rules, and planned metrics.
- Implemented LGB-039 Phase 1 with a ledger-derived `GET /observer/snapshot`
  endpoint and compact `logbook watch --once` / `--json` output for recent
  outcomes, durable failures, dead letters, and duration statistics.
- Implemented LGB-039 Phase 2 with SQLite pipeline run/stage telemetry,
  mounted-recorder stage instrumentation, stale-run detection, background
  heartbeats for long stages, and active-run/stage fields in the observer
  snapshot.
- Implemented LGB-039 Phase 3 with materialized stage-duration history and
  estimated active-stage progress/ETA using p50 duration, p90 risk duration,
  sample count, confidence, and collecting-baseline output for sparse history.
- Implemented LGB-039 Phase 4 with measured progress events, chunked byte
  progress for recorder copy, and count-based mounted-recorder progress for
  route, consolidation, and vault-sync stages.
- Implemented LGB-039 Phase 5 with live terminal refresh, remote API snapshots,
  bearer-token lookup, status filters, failure/stale exit policies, automatic
  day/night appearance, theme overrides, JSON mode, no-color fallback, and an
  optional full terminal dashboard with live key controls.
- Added bounded read-only Odin and Memgraph reachability probes to observer
  snapshots so the watch UI reports configured service availability.
- Added dry-run-first `manage-dead-letters --action rescue --target meeting` for reassigning a dead letter to the meeting pipeline, including diarization, meeting-note routing, audit logging, and obsolete dead-letter note removal after success.
- Added a versioned pre-commit quality gate under `.githooks/` that runs Ruff,
  markdownlint-cli2, the full unittest suite under coverage, and a 96% changed
  Python line coverage ratchet through diff-cover.
- Promoted project metadata to `1.1.0`.

## [1.0.1] - 2026-05-05

### Added

- Added `process-mounted-recorder` for bounded StartOnMount ingestion from Sony recorder through local copy, `odin` transcription/meeting diarization, Obsidian routing, vault-sync marking, and Memgraph sync.
- Added `lessons-learned.md` to capture operational incidents, recoveries, and prevention guidance.

### Changed

- Updated launchd mount handling to run the bounded ingest pipeline instead of the read-only recorder discovery command.
- Updated README, launchd runbook, Codex workspace docs, durable status, backlog, and release notes for the `1.0.1` patch release.

### Fixed

- Converted recorder folder permission denials into actionable nonzero CLI failures instead of Python stack traces.
- Increased the live `odin` HTTP timeout for long meeting recordings, normalized MP3 audio to WAV before pyannote diarization, and hardened the vault workflow against Obsidian workspace state and missing generated-note roots.
- Made the mounted-recorder processor recover a final, pushed, but not-yet-marked vault-sync state instead of skipping it when no routing candidates remain.

## [1.0.0] - 2026-05-05

### Added

- Added `1.0.0` release notes and promoted the live recorder-to-Obsidian system from operational MVP to stable operational release status.
- Added fresh `saga` backup and restore-drill evidence for the current 39-job ledger.

### Changed

- Updated project version metadata, README status, release documentation, backlog, and durable Codex status for the `1.0.0` release.

### Fixed

- Corrected post-release status metadata to reflect that `v0.2.0` is tagged and pushed.
- Added `pyannote.audio` 4.x speaker-diarization output support in the `odin` worker so live meeting jobs can receive speaker labels.
- Loaded the Hugging Face diarization token from `odin` env-file config as well as process environment variables.

## [0.2.0] - 2026-05-03

### Added

- Added a dependency-free Python CLI for read-only Sony recorder discovery.
- Added configuration parsing, recorder validation, Sony filename parsing, sidecar filtering, and unit tests.
- Added SQLite ledger initialization, SHA-256 checksumming, and checksum-based ingest dry-run planning.
- Added safe local copy from recorder to `VoiceIngest/inbox` with checksum verification and idempotent ledger updates.
- Added the `odin` worker contract/client boundary, fake `odin` client, transcript JSON persistence, and ledger transition to `transcribed`.
- Added a deployable FastAPI `odin` worker app with health, job submission, result retrieval, and lazy faster-whisper loading.
- Added client-side `odin-health` and real `transcribe-copied` commands for validating the configured HTTP `odin` worker.
- Validated the live `odin` ASR worker on `192.168.1.3` with an isolated real `transcribe-copied` run through CUDA-backed `large-v3`.
- Added deterministic prefix classification, Obsidian-style path builders, atomic Markdown rendering, and test-vault transcript routing.
- Added Obsidian CLI vault preflight and workflow wrapping with serialized writes, configurable command templates, and a tracked `.env.example`.
- Added an `obsidian-cli create` note writer option for routed Markdown after a target vault is registered in Obsidian.
- Tightened vault preflight to verify the configured vault name is registered with `obsidian-cli`.
- Added single-job routing with `--job-id` for controlled first writes into the real vault.
- Added `--include-routed` for controlled backfills and Git vault workflow templates for pull, stage, status, commit, and push.
- Added daily log consolidation into canonical `06 - Timestamps` paths with timestamp-sorted entries and ledger updates.
- Added late-arrival rebuild support for already consolidated daily logs, preserving the single canonical log path and timestamp order.
- Added category note routing into `20 - Notes/00 - Inbox/{category}` with prefix-stripped content and ledger tracking.
- Added dead-letter note routing into `99 - Dead Letters` with review status, 28-day `delete_after`, and rescue guidance.
- Added a read-only FastAPI status API with Swagger UI, OpenAPI metadata, optional bearer-token auth, and endpoints for health, jobs, log inbox, latest consolidated log, and dead letters.
- Added bounded FastAPI action endpoints for job reprocess, dead-letter rescue, and daily log rebuild requests with `LOGBOOK_ACTION_TOKEN` auth, SQLite audit records, and optional idempotency keys.
- Added launchd packaging that renders a keepalive Logbook API service, a read-only `StartOnMount` recorder probe, and an hourly no-delete retention audit job.
- Added meeting diarization support that resubmits meeting-prefix transcripts to `odin` with `diarize=true`, persists speaker-labelled JSON, and tracks diarization metadata in SQLite.
- Added speaker-labelled meeting note rendering under `30 - Meetings/YYYY/MM-Month` with participant, summary, decision, action-item, and transcript sections.
- Added audio retention cleanup planning, explicit local and recorder cleanup execution, SQLite cleanup audit fields, and read-only cleanup API status.
- Added guarded vault-sync marking that proves generated notes exist in pushed vault `HEAD` before setting ledger `vault_synced_at`.
- Added an optional generated Open Log Preview note with a clear non-canonical marker and CLI rendering command.
- Added deterministic summary and action candidate extraction into human-review artifacts without modifying canonical notes.
- Added high-priority roadmap/backlog entry for a proof-carrying Memgraph memory layer over Logbook evidence.
- Added LGB-027 proof-carrying memory graph sync/query support with dry-run-first CLI, optional Memgraph execution, and bounded FastAPI `/memory/*` read endpoints.
- Added LGB-028 action candidate resolution with durable SQLite review state, dry-run-first CLI, and token-protected FastAPI resolve endpoint.
- Added LGB-029 memory graph health/drift checks through CLI and FastAPI/OpenAPI.
- Completed LGB-022 end-to-end acceptance for the first production batch, including guarded local copied-audio cleanup, guarded recorder-side cleanup, post-cleanup recorder discovery, test/lint verification, and memory graph health verification.
- Processed the second production batch of 7 Sony recorder files through discovery, local copy, live `odin` transcription, Obsidian inbox routing, canonical daily log consolidation, pushed vault sync marking, and Memgraph proof-graph sync.
- Replaced the original placeholder/fake transcript vault entries with real `odin` transcripts from quarantined local audio, moved two non-log recordings to dead letters, rebuilt affected daily logs, and refreshed the Memgraph proof graph.
- Added the production hardening backlog for launchd rollout, Prometheus metrics, `saga` backups, memory graph pruning, and `0.2.0` release readiness.
- Added an entity-linking CLI and scheduled launchd job that links canonical daily logs to existing Obsidian people, event, and object notes.
- Added a dead-letter management wrapper and CLI for listing, assigning pending dead letters to log entries, rebuilding daily logs, rerunning entity linking, and auditing discards.
- Added LGB-033 memory graph repair with dry-run-first exact ID drift planning, missing proof-graph upserts, and explicit stale Logbook namespace pruning.
- Added LGB-031 Prometheus text metrics endpoints for the Logbook API and `odin` worker, plus internal scrape-target and alert-candidate documentation.
- Completed the LGB-030 production launchd rollout on `mimir`, installing Logbook API, recorder mount-probe, retention-audit, and entity-linker LaunchAgents while preserving OpenClaw ownership under `clawdbot`.
- Added LGB-032 `saga` backup and restore-drill commands using SQLite backup semantics, explicit non-audio artifact policy, remote copy support, and first production restore evidence.
- Added tracked SOPS/age encrypted `secrets.yaml` by explicit operator request.

### Fixed

- Prevented recorder rediscovery from downgrading already consolidated jobs when the copied audio is still present and checksum-matched.
- Fixed local inbox copying from the Sony recorder by copying audio bytes without preserving recorder filesystem flags that macOS may reject.
- Fixed the Obsidian vault stage-command template so generated `10 - Logs` paths with spaces can be staged by the vault workflow.
- Expanded the Obsidian vault stage-command template to include all generated Logbook note roots, including daily logs, reviews, meetings, category notes, and dead letters.
- Recognized ASR variants `Lock record` and `Block entry` as log-entry prefixes so rescued daily-log recordings do not remain as dead letters.
- Moved the local Logbook API to `127.0.0.1:8788` on `mimir` because `127.0.0.1:8787` is already occupied by the `clawdbot` CashClaw/OpenClaw adapter.

## [0.1.0] - 2026-04-27

### Added

- Initialized Codex project context, research notes, decision log, and dependency-aware backlog.
- Added repository guardrails for local-first voice ingestion, Obsidian log generation, and OpenClaw runtime ownership.
- Added planning status tracking and an architecture plan based on the `prager.ws` home-network inventory.
- Recorded decisions for `mimir` host placement, scoped bearer-token auth, Obsidian CLI vault access, and 24-hour source-audio cleanup.
- Added a polished GitHub README and machine-readable `VERSION` file for the first minor planning release.
