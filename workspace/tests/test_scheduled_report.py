from datetime import datetime, timezone
import unittest

from scripts.scheduled_report import ACTION, ATTENTION, RECOVERED, scheduled_report


class ReportTests(unittest.TestCase):
    def test_timestamp_uses_the_host_timezone(self):
        at = datetime(2026, 7, 4, 23, 20, tzinfo=timezone.utc)
        local = at.astimezone().strftime('%a %-d %b · Status at %H:%M')
        self.assertEqual(
            scheduled_report("Storage", "Cleared old builds.", fields=(("Workspace", "2.1 TB free"),),
                             at=at),
            f"**Storage** · OK · {local}\nCleared old builds.\n- Workspace: 2.1 TB free",
        )

    def test_only_manual_work_has_next(self):
        for status in (ATTENTION, RECOVERED, "OK"):
            with self.assertRaises(ValueError):
                scheduled_report("Gateway", "It recovered.", status=status, next_step="Retry.")
        with self.assertRaises(ValueError):
            scheduled_report("Storage", "Drive missing.", status=ACTION)
        result = scheduled_report("Storage", "Drive missing.", status=ACTION, next_step="Reconnect Workspace.")
        self.assertTrue(result.endswith("\n**Next:** Reconnect Workspace."))
