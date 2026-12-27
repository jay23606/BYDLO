"""Static regression checks for the Quick Settings tile under Always-on VPN (issue #1118).

Reads the source files only: no build, no engines, no network.
Run: python3 -I apps/bydlo-android/tests/test_tile_managed.py
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUST = (ROOT / "src" / "vpn.rs").read_text(encoding="utf-8")
NATIVE_KT = (
    ROOT / "src" / "main" / "kotlin" / "org" / "bydlo" / "preview" / "Native.kt"
).read_text(encoding="utf-8")
TILE_KT = (
    ROOT / "src" / "main" / "kotlin" / "org" / "bydlo" / "preview" / "VpnTile.kt"
).read_text(encoding="utf-8")


def native_body(name: str) -> str:
    match = re.search(
        r"fn Java_org_bydlo_preview_Native_" + name + r"<'l>\([^)]*\)\s*->\s*\w+\s*\{(.*?)\n\}",
        RUST,
        re.DOTALL,
    )
    if match is None:
        raise AssertionError(f"Native.{name} is not exported from vpn.rs")
    return match.group(1)


class TileManagedTest(unittest.TestCase):
    def test_managed_session_reports_real_state(self):
        body = native_body("tileState")
        self.assertNotIn(
            "managed()",
            body,
            "tileState must not report 4 for system-managed sessions; it must return the real state",
        )

    def test_native_declares_tile_managed(self):
        self.assertIn(
            "external fun tileManaged(): Boolean",
            NATIVE_KT,
            "Native.kt must declare tileManaged(): Boolean",
        )
        self.assertIn("managed()", native_body("tileManaged"))

    def test_tile_opens_settings_when_system_owns_connection(self):
        self.assertIn("Native.tileManaged()", TILE_KT)
        self.assertNotIn("state == 4", TILE_KT)


if __name__ == "__main__":
    unittest.main()
