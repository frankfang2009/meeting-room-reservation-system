from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import timedelta
from unittest.mock import patch

from tests.test_backend import BackendTestCase
from v2app.api.core import serialize_rooms_with_metrics
from v2app.db import transaction


SYNC = "/api/v1/sync"
BACKGROUND_READS = (
    SYNC,
    "/api/v1/bootstrap",
    "/api/v1/reservations?date=2026-08-10",
    "/api/v1/reservations/upcoming",
    "/api/v1/reservations/history?month=2026-08",
    "/api/v1/handover-requests",
    "/api/v1/reminders/due",
)


class BookingSyncTests(BackendTestCase):
    def setUp(self):
        super().setUp()
        self.setup_system()
        self.clock = 1_000.0
        self.app.config["SESSION_TIME_PROVIDER"] = lambda: self.clock
        self.admin_id = self.login()["currentUser"]["id"]

    def test_revision_is_private_read_only_and_follows_committed_remote_writes(self):
        self.assertEqual(self.app.test_client().get(SYNC).status_code, 401)
        employee = self.add_employee()
        other = self.app.test_client()
        self.login("employee", "employee-pass-123", other)
        bootstrap = self.bootstrap(other)
        before = bootstrap["syncRevision"]
        self.assertRegex(before, r"^[a-f0-9]{64}$")
        self.assertNotEqual(self.bootstrap()["syncRevision"], before)
        self.now += timedelta(minutes=2, seconds=30)
        response = other.get(SYNC)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(response.get_json(), {
            "userId": employee["id"],
            "revision": before,
            "serverDate": "2026-08-09",
            "serverTime": "08:02:30",
        })
        payload = self.booking_payload(bootstrap["rooms"][0]["id"])
        created = self.write("POST", "/api/v1/reservations", payload)
        self.assertEqual(created.status_code, 201)
        after = other.get(SYNC).get_json()["revision"]
        self.assertNotEqual(before, after)
        # The same slot conflicts. Neither rollback nor polling can advance the marker.
        self.assertEqual(self.write("POST", "/api/v1/reservations", payload).status_code, 409)
        self.assertEqual(other.get(SYNC).get_json()["revision"], after)
        self.assertEqual(self.bootstrap(other)["syncRevision"], after)

    def test_bootstrap_marker_does_not_hide_a_concurrent_change(self):
        before = self.client.get(SYNC).get_json()["revision"]

        def rename_after_room_read(db, rooms):
            with closing(sqlite3.connect(self.database)) as writer, transaction(writer):
                writer.execute("UPDATE rooms SET name = '新名称' WHERE id = ?", (rooms[0]["id"],))
            return serialize_rooms_with_metrics(db, rooms)

        with patch("v2app.api.core.serialize_rooms_with_metrics", rename_after_room_read):
            first = self.bootstrap()
        self.assertNotEqual(first["rooms"][0]["name"], "新名称")
        self.assertEqual(first["syncRevision"], before)
        after = self.client.get(SYNC).get_json()["revision"]
        self.assertNotEqual(after, before)
        refreshed = self.client.get(
            "/api/v1/bootstrap", headers={"X-Background-User": self.admin_id}
        ).get_json()
        self.assertEqual(refreshed["rooms"][0]["name"], "新名称")
        self.assertEqual(refreshed["syncRevision"], after)

    def test_missing_marker_never_falls_back_to_a_successful_stale_response(self):
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("DELETE FROM app_meta WHERE key = 'data_sequence'")
        for path in (SYNC, "/api/v1/bootstrap"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.get_json()["error"]["code"], "DATABASE_UNAVAILABLE")

    def test_remote_handover_changes_revision_and_invalidates_both_boards(self):
        receiver = self.add_employee()
        other = self.app.test_client()
        self.login("employee", "employee-pass-123", other)
        room = self.bootstrap()["rooms"][0]["id"]
        created = self.write("POST", "/api/v1/reservations", self.booking_payload(room))
        booking_id = created.get_json()["id"]
        before = other.get(SYNC).get_json()["revision"]
        request = self.write(
            "POST",
            f"/api/v1/reservations/{booking_id}/handover",
            {"toUserId": receiver["id"]},
        ).get_json()["request"]
        pending = self.client.get(SYNC).get_json()["revision"]
        self.assertNotEqual(other.get(SYNC).get_json()["revision"], before)
        accepted = self.write(
            "POST", f"/api/v1/handover-requests/{request['id']}/accept", {}, client=other,
        )
        self.assertEqual(accepted.status_code, 200)
        self.assertNotEqual(self.client.get(SYNC).get_json()["revision"], pending)
        for client, user_id in ((self.client, self.admin_id), (other, receiver["id"])):
            board = client.get("/api/v1/handover-requests", headers={"X-Background-User": user_id})
            self.assertEqual(board.get_json(), {"incoming": [], "outgoing": []})

    def test_background_reads_never_renew_idle_and_still_expire(self):
        self.clock += 1_790
        for path in BACKGROUND_READS:
            with self.subTest(path=path):
                response = self.client.get(path, headers={"X-Background-User": self.admin_id})
                self.assertEqual(response.status_code, 200, response.get_json())
                self.assertNotIn("Set-Cookie", response.headers)
        self.assertNotIn("Set-Cookie", self.client.get(SYNC).headers)
        self.clock += 11
        expired = self.client.get(SYNC)
        self.assertEqual(expired.status_code, 401)
        self.assertEqual(expired.get_json()["error"]["code"], "SESSION_EXPIRED")

    def test_old_tab_cannot_read_or_change_new_session(self):
        employee = self.add_employee()
        self.login("employee", "employee-pass-123")
        self.clock += 60
        for path in BACKGROUND_READS:
            with self.subTest(path=path):
                response = self.client.get(path, headers={"X-Background-User": self.admin_id})
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.get_json()["error"]["code"], "SESSION_REQUIRED")
                self.assertNotIn("Set-Cookie", response.headers)
        self.assertEqual(self.client.get(SYNC).get_json()["userId"], employee["id"])
        denied = self.client.get(
            f"/api/v1/reservations/history?ownerId={self.admin_id}",
            headers={"X-Background-User": employee["id"]},
        )
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(denied.get_json()["error"]["code"], "FORBIDDEN")
