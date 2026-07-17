"""Run every acceptance test in its own interpreter (several tests set
env vars that Config reads at import time, so they must not share one).

Usage:  python3 tests/run_all.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

TESTS = sorted(p for p in HERE.glob('test_*.py'))


def main():
    failed = []
    for test in TESTS:
        result = subprocess.run([sys.executable, str(test)],
                                capture_output=True, text=True)
        status = 'PASS' if result.returncode == 0 else 'FAIL'
        print(f"{status}  {test.name}")
        if result.returncode != 0:
            failed.append(test.name)
            print(result.stdout[-2000:])
            print(result.stderr[-2000:])
    if failed:
        print(f"\n{len(failed)} FAILED: {', '.join(failed)}")
        sys.exit(1)
    print(f"\nall {len(TESTS)} test files passed")


if __name__ == '__main__':
    main()
