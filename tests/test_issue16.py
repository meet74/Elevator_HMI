"""Issue 16: no hardcoded credentials in source.

The old sitaram/12345 literals must be gone from ui/settings.py, the
NullDatabase dev password comes only from ELEVATOR_DEV_ADMIN_PASSWORD,
and a password set via set_setting('admin_password', sha256) wins.
(The login/change-password dialogs are Qt-side; verified by inspection.)
"""
import hashlib
import os
from pathlib import Path

import harness  # noqa: F401  (puts the repo root on sys.path)
from db.null_database import NullDatabase

REPO = Path(__file__).resolve().parent.parent


def test_no_hardcoded_literals_in_source():
    for rel in ('ui/settings.py', 'db/null_database.py'):
        src = (REPO / rel).read_text()
        assert 'sitaram' not in src, f"hardcoded username still in {rel}"
        assert '12345' not in src, f"hardcoded password still in {rel}"
        assert 'admin123' not in src, f"hardcoded password still in {rel}"


def test_null_db_uses_env_password():
    os.environ.pop('ELEVATOR_DEV_ADMIN_PASSWORD', None)
    db = NullDatabase()
    assert db.verify_password('admin123') is False, \
        "old default password must not work"
    assert db.verify_password('') is False

    os.environ['ELEVATOR_DEV_ADMIN_PASSWORD'] = 's3cret-dev'
    try:
        assert db.verify_password('s3cret-dev') is True
        assert db.verify_password('wrong') is False
    finally:
        del os.environ['ELEVATOR_DEV_ADMIN_PASSWORD']


def test_set_password_overrides_env():
    db = NullDatabase()
    db.set_setting('admin_password',
                   hashlib.sha256('new-pw'.encode()).hexdigest())
    assert db.verify_password('new-pw') is True
    assert db.verify_password('other') is False


def main():
    test_no_hardcoded_literals_in_source()
    test_null_db_uses_env_password()
    test_set_password_overrides_env()
    print("test_issue16: ALL PASS")


if __name__ == '__main__':
    main()
