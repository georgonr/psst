"""Unit tests of the admin page logic that needs no server (D113, D114).

    python3 -m venv /tmp/v && /tmp/v/bin/pip install -r requirements.txt && /tmp/v/bin/python test_app.py
"""
import builtins
import datetime as dt
import io
import os
import sys
import unittest
import uuid

os.environ.update(APP_DOMAIN="app.psst.pro", SERVER_NAME="psst.pro", MAS_PUBLIC_BASE="https://chat.psst.pro/auth",
                  ADMIN_CLIENT_ID="01KPSSTADM1N0000000000000A", ADMIN_DATA="/tmp")
_open = builtins.open
builtins.open = lambda f, *a, **k: io.StringIO("test") if str(f).startswith("/secrets/") else _open(f, *a, **k)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app  # noqa: E402
builtins.open = _open

T0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)


def user(name, display=None, status="aktivny", admin=False, created=0, login=None):
    return {"id": name.upper(), "name": name, "display": display, "status": status, "admin": admin,
            "deactivated": status == "deaktivovany", "created": T0 + dt.timedelta(days=created),
            "login": None if login is None else T0 + dt.timedelta(days=login), "last": None,
            "search": app.fold(name) + "\n" + app.fold(display)}


ROWS = [user("jana", "Jána Čierna", created=1, login=5), user("peter", "Peťo", status="zablokovany", created=2),
        user("old", status="deaktivovany", created=0, login=1), user("gg", "GG", admin=True, created=3, login=9)]


def names(html):
    import re
    return re.findall(r'<td data-l="Meno"><b>([^<]+)</b>', html)


class Admin(unittest.TestCase):
    def test_fold(self):
        self.assertEqual(app.fold("Jána ČIERNA"), "jana cierna")
        self.assertEqual(app.fold(None), "")

    def test_ulid_matches_mas(self):
        # MAS: Ulid <-> Uuid are the same 128 bits; 01KPSSTADM1N0000000000000A is the admin client id (D56)
        u = uuid.UUID(int=int.from_bytes(bytes(16), "big") | 10)
        self.assertEqual(app.ulid(u), "0000000000000000000000000A")
        self.assertEqual(len(app.ulid(uuid.uuid4())), 26)

    def test_search_without_diacritics_and_case(self):
        p = app.filter_params({"q": "CIERNA"})
        self.assertEqual(names(app.members_section(ROWS, p, "x")), ["jana"])
        p = app.filter_params({"q": "@peto:psst.pro"})          # zobrazované meno „Peťo“ aj @meno:server
        self.assertEqual(names(app.members_section(ROWS, p, "x")), ["peter"])
        p = app.filter_params({"q": "pet"})
        self.assertEqual(names(app.members_section(ROWS, p, "x")), ["peter"])

    def test_status_filters(self):
        f = lambda st: names(app.members_section(ROWS, app.filter_params({"stav": st}), "x"))
        self.assertEqual(f(""), ["gg", "peter", "jana"])           # predvolene bez deaktivovaných, najnovšie prvé
        self.assertEqual(f("aktivny"), ["gg", "jana"])
        self.assertEqual(f("zablokovany"), ["peter"])
        self.assertEqual(f("deaktivovany"), ["old"])
        self.assertEqual(f("spravca"), ["gg"])
        self.assertEqual(sorted(f("vsetky")), ["gg", "jana", "old", "peter"])
        self.assertEqual(f("nezmysel"), ["gg", "peter", "jana"])

    def test_sorting(self):
        f = lambda z: names(app.members_section(ROWS, app.filter_params({"zoradit": z, "stav": "vsetky"}), "x"))
        self.assertEqual(f("registracia-najstarsie"), ["old", "jana", "peter", "gg"])
        self.assertEqual(f("prihlasenie"), ["gg", "jana", "old", "peter"])          # bez prihlásenia na konci
        self.assertEqual(f("prihlasenie-najstarsie"), ["old", "jana", "gg", "peter"])

    def test_pagination_thousands(self):
        rows = [user(f"u{i:05d}", created=i) for i in range(5000)]
        html = app.members_section(rows, app.filter_params({"strana": "3"}), "x")
        self.assertEqual(len(names(html)), app.PAGE_SIZE)
        self.assertEqual(names(html)[0], "u04899")
        self.assertIn("Zobrazené 101–150 z 5000", html)
        self.assertIn("strana 3 z 100", html)
        html = app.members_section(rows, app.filter_params({"strana": "999"}), "x")   # za koncom → posledná
        self.assertIn("strana 100 z 100", html)

    def test_lock_keeps_filter(self):
        html = app.members_section(ROWS, app.filter_params({"q": "jana", "stav": "aktivny"}), "tok")
        self.assertIn('action="/admin/users/JANA/lock"', html)
        self.assertIn('name="back" value="q=jana&amp;stav=aktivny"', html)
        self.assertEqual(app.back_url({"back": "q=jana&stav=aktivny"}), "/admin?q=jana&stav=aktivny")
        self.assertEqual(app.back_url({"back": "next=https://evil&stav=x"}), "/admin")
        # chránené účty a správcovia bez tlačidiel (bez zmeny)
        self.assertNotIn("/admin/users/GG/", app.members_section(ROWS, app.filter_params({"stav": "spravca"}), "x"))

    def test_escaping(self):
        html = app.members_section([user("x", '<script>alert(1)</script>')], app.filter_params({"q": '"><b>'}), "x")
        self.assertNotIn("<script>alert", html)
        self.assertNotIn('"><b>', html)


if __name__ == "__main__":
    unittest.main(verbosity=1)
