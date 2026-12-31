"""pytest setup for the whole repository.

- `real_gate` marks the tests that exercise the org gate itself; the others in
  tests/test_collect.py stand it in, to test collection alone.
- On Windows, pytest's default temporary folder keeps a `pytest-current` link that
  Windows may refuse to delete, which crashes the run after every test passed. A fixed
  base folder outside the repository avoids that link; pytest empties it on each run.
"""

import tempfile
from pathlib import Path


def pytest_configure(config):
    config.addinivalue_line("markers", "real_gate: uses the real org gate (collect/gate.py)")
    if not config.option.basetemp:
        config.option.basetemp = str(Path(tempfile.gettempdir()) / "org-assessment-pytest")
