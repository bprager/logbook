from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from logbook.cli import main
from logbook.api import create_app
from logbook.config import ApiConfig, AppConfig, OdinConfig, RecorderConfig
from logbook.ledger import open_ledger
from logbook.recorder import discover_recordings
from logbook.watch_web import (
    _format_duration,
    _snapshot_fallback_html,
    create_watch_web_app,
    watch_static_root,
)


class StatusApiTests(TestCase):
    def test_recovery_state_survives_api_response_model(self):
        from logbook.supervisor import RecoveryState
        from unittest.mock import Mock
        with TemporaryDirectory() as tmp:
            config = _app_config(Path(tmp))
            _seed_status_fixture(config)
            folder = config.processing_root / 'services'
            folder.mkdir(parents=True, exist_ok=True)
            state = RecoveryState(folder / 'supervisor-state.json')
            state.observe('receiver', False, 100, Mock())
            state.save(100)
            client = TestClient(create_app(config))
            result = client.get('/observer/snapshot').json()
            self.assertEqual(result['services']['services']['receiver']['attempts'], 1)
            self.assertIn('remote_ingest', result)
            metrics = client.get('/metrics').text
            self.assertIn('logbook_service_recovery_attempts{service="receiver"} 1', metrics)


    def test_openapi_and_swagger_ui_are_configured_for_logbook_api(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp))
            _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            openapi = client.get("/openapi.json")
            docs = client.get("/docs")

            self.assertEqual(openapi.status_code, 200)
            schema = openapi.json()
            self.assertEqual(schema["info"]["title"], "Logbook API")
            self.assertEqual(schema["info"]["version"], "1.2.3")
            self.assertIn("/jobs/{job_id}", schema["paths"])
            self.assertIn("/jobs/{job_id}/reprocess", schema["paths"])
            self.assertIn("/dead-letters/{job_id}/rescue", schema["paths"])
            self.assertIn("/logs/{entry_date}/rebuild", schema["paths"])
            self.assertIn("/logs/open-date", schema["paths"])
            self.assertIn("/logs/consolidated/latest", schema["paths"])
            self.assertIn("/cleanup/audio", schema["paths"])
            self.assertIn("/memory/open-loops", schema["paths"])
            self.assertIn("/memory/recent-decisions", schema["paths"])
            self.assertIn("/memory/topic-trails", schema["paths"])
            self.assertIn("/memory/graph-health", schema["paths"])
            self.assertIn("/memory/actions/{action_id}/resolve", schema["paths"])
            self.assertIn("/observer/snapshot", schema["paths"])
            self.assertIn("HTTPBearer", schema["components"]["securitySchemes"])
            self.assertEqual(docs.status_code, 200)
            self.assertIn("Swagger UI", docs.text)
            self.assertIn("/openapi.json", docs.text)

    def test_watch_web_app_serves_static_ui_and_observer_snapshot(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            app_config = _app_config(root)
            _seed_status_fixture(app_config)
            static_root = root / "static-watch"
            static_root.mkdir()
            (static_root / "index.html").write_text(
                "<!doctype html><title>Logbook Watch</title><div id=\"root\"></div>",
                encoding="utf-8",
            )
            client = TestClient(create_watch_web_app(app_config, static_root=static_root))

            index = client.get("/")
            snapshot = client.get("/observer/snapshot")
            favicon = client.get("/favicon.ico")

            self.assertEqual(index.status_code, 200)
            self.assertIn("Logbook Watch", index.text)
            self.assertIn("server-rendered", index.text)
            self.assertIn("Recent finished", index.text)
            self.assertIn("#", index.text)
            self.assertEqual(snapshot.status_code, 200)
            self.assertEqual(snapshot.json()["health"]["sqlite"], "ok")
            self.assertEqual(snapshot.json()["stats"]["jobs_seen"], 3)
            self.assertEqual(favicon.status_code, 204)

    def test_watch_web_app_reports_missing_built_assets(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            app_config = _app_config(root)
            client = TestClient(create_watch_web_app(app_config, static_root=root / "missing"))

            response = client.get("/")

            self.assertEqual(response.status_code, 503)
            self.assertIn("Logbook Watch UI is not built", response.text)

    def test_watch_web_server_fallback_handles_empty_and_hour_duration(self) -> None:
        html = _snapshot_fallback_html(
            {
                "generated_at": "2026-05-16T20:28:02+00:00",
                "health": {"api": "ok"},
                "stats": {},
                "recent_finished": [],
            }
        )

        self.assertIn("No finished jobs in the window", html)
        self.assertIn("server-rendered", html)
        self.assertEqual(_format_duration(None), "00:00")
        self.assertEqual(_format_duration(3661), "1:01:01")

    def test_watch_static_root_points_to_packaged_assets(self) -> None:
        self.assertTrue(str(watch_static_root()).endswith("logbook/static/watch"))

    def test_watch_web_command_starts_loopback_app(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            env_path = _write_watch_env(root)
            stdout = StringIO()
            with patch("uvicorn.run") as run:
                with redirect_stdout(stdout):
                    code = main(
                        [
                            "watch-web",
                            "--env",
                            str(env_path),
                            "--host",
                            "127.0.0.1",
                            "--port",
                            "8791",
                        ]
                    )

            self.assertEqual(code, 0)
            self.assertIn("http://127.0.0.1:8791", stdout.getvalue())
            self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1")
            self.assertEqual(run.call_args.kwargs["port"], 8791)

    def test_watch_web_command_reports_config_error(self) -> None:
        stderr = StringIO()
        with redirect_stderr(stderr):
            code = main(["watch-web", "--env", "/no/such/env"])

        self.assertEqual(code, 2)
        self.assertIn("config_error", stderr.getvalue())

    def test_serve_api_rejects_unprotected_startup(self) -> None:
        with TemporaryDirectory() as tmp, patch("uvicorn.run") as run:
            env = _write_watch_env(Path(tmp))
            base = env.read_text()
            for suffix in ("", "LOGBOOK_READ_TOKEN=   ", 'LOGBOOK_READ_TOKEN="  "',
                           "LOGBOOK_READ_TOKEN=same\nLOGBOOK_ACTION_TOKEN=same"):
                with self.subTest(suffix=suffix), redirect_stderr(StringIO()):
                    env.write_text(base + suffix)
                    self.assertEqual(main(["serve-api", "--env", str(env)]), 2)
            run.assert_not_called()

    def test_serve_api_anonymous_opt_in_requires_effective_loopback(self) -> None:
        with TemporaryDirectory() as tmp, patch("uvicorn.run") as run:
            env = _write_watch_env(Path(tmp))
            base = env.read_text()
            args = ["serve-api", "--env", str(env), "--allow-anonymous-local"]
            env.write_text(base + "LOGBOOK_API_BIND_HOST=0.0.0.0")
            with redirect_stderr(StringIO()):
                self.assertEqual(main(args), 2)
                self.assertEqual(main(args + ["--host", "::"]), 2)
            run.assert_not_called()
            for host in ("127.0.0.1", "::1"):
                self.assertEqual(main(args + ["--host", host]), 0)
                self.assertEqual(run.call_args.kwargs["host"], host)
            env.write_text(base + "LOGBOOK_READ_TOKEN=synthetic")
            self.assertEqual(main(args), 0)
            client = TestClient(run.call_args.args[0])
            self.assertEqual(client.get("/jobs").status_code, 401)

    def test_read_token_is_required_when_configured(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), read_token="read-secret")
            _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            unauthorized = client.get("/jobs")
            authorized = client.get(
                "/jobs",
                headers={"Authorization": "Bearer read-secret"},
            )

            self.assertEqual(unauthorized.status_code, 401)
            self.assertEqual(authorized.status_code, 200)

    def test_action_token_is_required_for_bounded_actions(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), action_token="action-secret")
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            missing = client.post(f"/jobs/{seeded['consolidated_id']}/reprocess", json={})
            authorized = client.post(
                f"/jobs/{seeded['consolidated_id']}/reprocess",
                json={"reason": "retry with real odin"},
                headers={"Authorization": "Bearer action-secret"},
            )

            self.assertEqual(missing.status_code, 401)
            self.assertEqual(authorized.status_code, 202)
            self.assertEqual(authorized.json()["action_type"], "job.reprocess")

    def test_actions_require_configured_action_token(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp))
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            response = client.post(f"/jobs/{seeded['consolidated_id']}/reprocess", json={})

            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["detail"], "action token is not configured")

    def test_bounded_actions_create_audit_records_without_mutating_jobs(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), action_token="action-secret")
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))
            headers = {"Authorization": "Bearer action-secret"}

            reprocess = client.post(
                f"/jobs/{seeded['consolidated_id']}/reprocess",
                json={
                    "reason": "retry transcript",
                    "requested_by": "openclaw.test",
                    "idempotency_key": "retry-job-once",
                },
                headers=headers,
            )
            duplicate_reprocess = client.post(
                f"/jobs/{seeded['consolidated_id']}/reprocess",
                json={
                    "reason": "retry transcript again",
                    "requested_by": "openclaw.test",
                    "idempotency_key": "retry-job-once",
                },
                headers=headers,
            )
            rescue = client.post(
                f"/dead-letters/{seeded['dead_letter_id']}/rescue",
                json={
                    "target_route_kind": "category",
                    "target_category": "task",
                    "reason": "spoken prefix was clipped",
                },
                headers=headers,
            )
            rebuild = client.post(
                "/logs/2026-04-29/rebuild",
                json={"reason": "manual consistency check"},
                headers=headers,
            )

            self.assertEqual(reprocess.status_code, 202)
            self.assertEqual(duplicate_reprocess.status_code, 202)
            self.assertEqual(
                duplicate_reprocess.json()["audit_id"],
                reprocess.json()["audit_id"],
            )
            self.assertEqual(rescue.status_code, 202)
            self.assertEqual(rebuild.status_code, 202)
            ledger = open_ledger(app_config.sqlite_path)
            try:
                rows = ledger.connection.execute(
                    """
                    SELECT action_type, target_type, target_id, idempotency_key, requested_by,
                           request_payload, status
                    FROM action_audit
                    ORDER BY id
                    """
                ).fetchall()
                consolidated = ledger.get_by_id(seeded["consolidated_id"])
                dead_letter = ledger.get_by_id(seeded["dead_letter_id"])
            finally:
                ledger.close()

            self.assertEqual([row["action_type"] for row in rows], [
                "job.reprocess",
                "dead_letter.rescue",
                "log.rebuild",
            ])
            self.assertEqual(rows[0]["requested_by"], "openclaw.test")
            self.assertEqual(rows[0]["target_type"], "recording_job")
            self.assertEqual(rows[0]["idempotency_key"], "retry-job-once")
            self.assertEqual(rows[1]["target_id"], str(seeded["dead_letter_id"]))
            self.assertEqual(rows[2]["target_type"], "log_date")
            self.assertEqual(rows[2]["target_id"], "2026-04-29")
            self.assertEqual({row["status"] for row in rows}, {"accepted"})
            self.assertIsNotNone(consolidated)
            self.assertIsNotNone(dead_letter)
            self.assertEqual(consolidated.status, "consolidated")
            self.assertEqual(dead_letter.status, "dead_letter_written")

    def test_action_validation_rejects_unbounded_or_invalid_targets(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), action_token="action-secret")
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))
            headers = {"Authorization": "Bearer action-secret"}

            missing_job = client.post("/jobs/999/reprocess", json={}, headers=headers)
            non_dead_letter = client.post(
                f"/dead-letters/{seeded['consolidated_id']}/rescue",
                json={},
                headers=headers,
            )
            missing_category = client.post(
                f"/dead-letters/{seeded['dead_letter_id']}/rescue",
                json={"target_route_kind": "category"},
                headers=headers,
            )
            bad_date = client.post("/logs/not-a-date/rebuild", json={}, headers=headers)

            self.assertEqual(missing_job.status_code, 404)
            self.assertEqual(non_dead_letter.status_code, 409)
            self.assertEqual(missing_category.status_code, 422)
            self.assertEqual(bad_date.status_code, 422)

    def test_health_and_jobs_are_read_only_and_path_safe(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp))
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            health = client.get("/health")
            jobs = client.get("/jobs")
            detail = client.get(f"/jobs/{seeded['consolidated_id']}")

            self.assertEqual(health.status_code, 200)
            self.assertEqual(health.json()["counts_by_status"]["consolidated"], 1)
            self.assertEqual(health.json()["counts_by_status"]["dead_letter_written"], 1)
            self.assertEqual(jobs.status_code, 200)
            self.assertEqual(jobs.json()["count"], 3)
            self.assertEqual(detail.status_code, 200)
            detail_payload = detail.json()
            self.assertEqual(detail_payload["status"], "consolidated")
            self.assertEqual(detail_payload["checksum_prefix"], "checksum-log")

            serialized = str(jobs.json()) + str(detail_payload)
            self.assertNotIn("source_path", serialized)
            self.assertNotIn("copied_path", serialized)
            self.assertNotIn("transcript_path", serialized)
            self.assertNotIn(str(app_config.processing_root), serialized)
            self.assertNotIn(str(app_config.recorder.mount_path), serialized)

    def test_log_status_endpoints_return_inbox_latest_and_dead_letters(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp))
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            inbox = client.get("/logs/inbox")
            open_date = client.get("/logs/open-date")
            latest = client.get("/logs/consolidated/latest")
            dead_letters = client.get("/dead-letters")

            self.assertEqual(inbox.status_code, 200)
            self.assertEqual(inbox.json()["count"], 1)
            self.assertEqual(inbox.json()["items"][0]["job_id"], seeded["inbox_id"])
            self.assertEqual(open_date.status_code, 200)
            self.assertEqual(open_date.json()["date"], "2026-04-29")
            self.assertEqual(open_date.json()["entry_count"], 1)
            self.assertEqual(open_date.json()["job_ids"], [seeded["inbox_id"]])
            self.assertEqual(latest.status_code, 200)
            self.assertEqual(
                latest.json()["daily_log_path"],
                "06 - Timestamps/2026/04-April/2026-04-29-Wednesday-Log.md",
            )
            self.assertEqual(latest.json()["entry_count"], 1)
            self.assertEqual(latest.json()["job_ids"], [seeded["consolidated_id"]])
            self.assertEqual(dead_letters.status_code, 200)
            self.assertEqual(dead_letters.json()["count"], 1)
            self.assertEqual(dead_letters.json()["items"][0]["job_id"], seeded["dead_letter_id"])
            self.assertEqual(dead_letters.json()["items"][0]["review_status"], "needs_review")
            self.assertEqual(dead_letters.json()["items"][0]["delete_after"], "2026-05-27")

    def test_cleanup_status_reports_retention_gate_without_paths(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp))
            _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            response = client.get("/cleanup/audio")

            self.assertEqual(response.status_code, 200)
            payload = response.json()
            self.assertEqual(payload["count"], 3)
            self.assertEqual(payload["eligible_count"], 0)
            self.assertEqual(payload["blocked_count"], 3)
            self.assertIn("missing_vault_sync", payload["items"][0]["blockers"])
            serialized = str(payload)
            self.assertNotIn("source_path", serialized)
            self.assertNotIn("copied_path", serialized)
            self.assertNotIn("transcript_path", serialized)
            self.assertNotIn(str(app_config.processing_root), serialized)
            self.assertNotIn(str(app_config.recorder.mount_path), serialized)

    def test_metrics_endpoint_exposes_path_safe_prometheus_metrics(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), read_token="read-secret")
            _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            response = client.get("/metrics")

            self.assertEqual(response.status_code, 200)
            self.assertIn("text/plain", response.headers["content-type"])
            body = response.text
            self.assertIn("logbook_up 1", body)
            self.assertIn("logbook_jobs_total 3", body)
            self.assertIn('logbook_jobs_by_status{status="consolidated"} 1', body)
            self.assertIn('logbook_jobs_by_status{status="dead_letter_written"} 1', body)
            self.assertIn("logbook_dead_letters 1", body)
            self.assertIn("logbook_cleanup_blocked 3", body)
            self.assertIn("logbook_cleanup_local_pending 0", body)
            self.assertIn('logbook_memory_graph_health_status{status="not_configured"} 1', body)
            self.assertNotIn("source_path", body)
            self.assertNotIn("copied_path", body)
            self.assertNotIn("transcript_path", body)
            self.assertNotIn(str(app_config.processing_root), body)
            self.assertNotIn(str(app_config.recorder.mount_path), body)

    def test_observer_snapshot_endpoint_is_read_only_and_path_safe(self) -> None:
        with TemporaryDirectory() as tmp:
            app_config = _app_config(Path(tmp), read_token="read-secret")
            seeded = _seed_status_fixture(app_config)
            client = TestClient(create_app(app_config))

            unauthorized = client.get("/observer/snapshot")
            response = client.get(
                "/observer/snapshot",
                headers={"Authorization": "Bearer read-secret"},
            )

            self.assertEqual(unauthorized.status_code, 401)
            self.assertEqual(response.status_code, 200)
            payload = response.json()
            self.assertEqual(payload["health"]["sqlite"], "ok")
            self.assertEqual(payload["current_run"], None)
            self.assertEqual(payload["active_stage"], None)
            self.assertEqual(payload["stats"]["jobs_seen"], 3)
            self.assertEqual(payload["stats"]["dead_letters"], 1)
            self.assertEqual(payload["recent_finished"][0]["job_id"], seeded["dead_letter_id"])
            serialized = str(payload)
            self.assertNotIn("source_path", serialized)
            self.assertNotIn("copied_path", serialized)
            self.assertNotIn("transcript_path", serialized)
            self.assertNotIn(str(app_config.processing_root), serialized)
            self.assertNotIn(str(app_config.recorder.mount_path), serialized)


def _seed_status_fixture(config: AppConfig) -> dict[str, int]:
    recordings_dir = config.recorder.recordings_dir
    _write_recording(recordings_dir / "260429_0821.mp3", 8, 21)
    _write_recording(recordings_dir / "260429_0900.mp3", 9, 0)
    _write_recording(recordings_dir / "260429_1000.mp3", 10, 0)
    candidates = {
        candidate.filename: candidate
        for candidate in discover_recordings(recordings_dir)
    }
    transcript_dir = config.processing_root / "transcripts"
    transcript_dir.mkdir(parents=True)

    ledger = open_ledger(config.sqlite_path, initialize=True)
    try:
        log_job = ledger.record_discovery(
            candidates["260429_0821.mp3"],
            "checksum-log",
            "IC RECORDER",
        )
        ledger.mark_copied(
            log_job.checksum_sha256,
            config.processing_root / "inbox" / log_job.source_filename,
        )
        ledger.mark_transcribed(
            log_job.checksum_sha256,
            "odin-log",
            transcript_dir / "job-1.json",
            "fake-large-v3",
        )
        ledger.mark_routed(
            log_job.checksum_sha256,
            "log",
            Path("10 - Logs/00 - Inbox/2026/04-April/2026-04-29/log.md"),
            "inbox_written",
        )
        consolidated = ledger.mark_consolidated(
            log_job.checksum_sha256,
            Path("06 - Timestamps/2026/04-April/2026-04-29-Wednesday-Log.md"),
        )

        inbox_job = ledger.record_discovery(
            candidates["260429_0900.mp3"],
            "checksum-inbox",
            "IC RECORDER",
        )
        ledger.mark_copied(
            inbox_job.checksum_sha256,
            config.processing_root / "inbox" / inbox_job.source_filename,
        )
        ledger.mark_transcribed(
            inbox_job.checksum_sha256,
            "odin-inbox",
            transcript_dir / "job-2.json",
            "fake-large-v3",
        )
        inbox = ledger.mark_routed(
            inbox_job.checksum_sha256,
            "log",
            Path("10 - Logs/00 - Inbox/2026/04-April/2026-04-29/inbox.md"),
            "inbox_written",
        )

        dead_job = ledger.record_discovery(
            candidates["260429_1000.mp3"],
            "checksum-dead",
            "IC RECORDER",
        )
        ledger.mark_copied(
            dead_job.checksum_sha256,
            config.processing_root / "inbox" / dead_job.source_filename,
        )
        ledger.mark_transcribed(
            dead_job.checksum_sha256,
            "odin-dead",
            transcript_dir / "job-3.json",
            "fake-large-v3",
        )
        dead_letter = ledger.mark_routed(
            dead_job.checksum_sha256,
            "dead_letter",
            Path("99 - Dead Letters/2026-04-29T10-00-00-job-000003.md"),
            "dead_letter_written",
        )
    finally:
        ledger.close()

    return {
        "consolidated_id": consolidated.id,
        "inbox_id": inbox.id,
        "dead_letter_id": dead_letter.id,
    }


def _app_config(
    root: Path,
    read_token: str | None = None,
    action_token: str | None = None,
) -> AppConfig:
    mount = root / "IC RECORDER"
    recordings_dir = mount / "REC_FILE" / "FOLDER01"
    recordings_dir.mkdir(parents=True)
    return AppConfig(
        processing_root=root / "VoiceIngest",
        sqlite_path=root / "VoiceIngest" / "voice_ingest.sqlite",
        recorder=RecorderConfig(
            volume_name="IC RECORDER",
            mount_path=mount,
            recordings_path="/REC_FILE/FOLDER01",
        ),
        odin=OdinConfig(
            api_base_url="http://odin.test",
            api_token=None,
            asr_model="large-v3",
            asr_device="cuda",
            asr_compute_type="float16",
            asr_vad_filter=True,
            diarization_model="pyannote/speaker-diarization-3.1",
        ),
        api=ApiConfig(
            bind_host="127.0.0.1",
            port=8787,
            read_token=read_token,
            action_token=action_token,
        ),
    )


def _write_watch_env(root: Path) -> Path:
    env_path = root / ".env"
    env_path.write_text(
        "\n".join(
            [
                f"LOGBOOK_PROCESSING_ROOT={root / 'VoiceIngest'}",
                "SONY_RECORDER_VOLUME_NAME=IC RECORDER",
                f"SONY_RECORDER_MOUNT_PATH={root / 'IC RECORDER'}",
                "SONY_RECORDER_RECORDINGS_PATH=/REC_FILE/FOLDER01",
                "ODIN_API_BASE_URL=http://odin.test",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (root / "IC RECORDER" / "REC_FILE" / "FOLDER01").mkdir(parents=True)
    return env_path


def _write_recording(path: Path, hour: int, minute: int) -> None:
    path.write_bytes(f"fake mp3 bytes {path.name}".encode("utf-8"))
    timestamp = datetime(2026, 4, 29, hour, minute, 54).timestamp()
    os.utime(path, (timestamp, timestamp))
