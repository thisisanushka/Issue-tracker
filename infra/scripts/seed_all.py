"""
Run user_db then project_db seeders in separate processes.

Each subprocess needs its own ``app`` package on PYTHONPATH.

``PYTHONPATH`` is set so ``import app`` resolves when only this folder is
on the default path.

From infra/scripts after ``uv sync``: ``uv run python seed_all.py``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
_USER_SVC = (_SCRIPTS / ".." / ".." / "backend" / "services" / "user").resolve()
_PROJECT_SVC = (_SCRIPTS / ".." / ".." / "backend" / "services" / "project").resolve()


def main() -> int:
    py = sys.executable
    steps: tuple[tuple[Path, Path], ...] = (
        (_SCRIPTS / "seed_users.py", _USER_SVC),
        (_SCRIPTS / "seed_projects.py", _PROJECT_SVC),
        (_SCRIPTS / "seed_search.py", _PROJECT_SVC),
    )
    for script, svc_root in steps:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(svc_root)
        r = subprocess.run(
            [py, str(script)],
            cwd=str(_SCRIPTS),
            env=env,
            check=False,
        )
        if r.returncode != 0:
            print(
                f"Seeder failed: {script.name} (exit {r.returncode})", file=sys.stderr
            )
            return r.returncode
    print("All seeders finished OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
