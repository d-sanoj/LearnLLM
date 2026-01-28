import re
from pathlib import Path

import yaml

from quality_gate import STEPS, Step, run_gate

ROOT = Path(__file__).resolve().parents[3]


def test_all_steps_pass_in_order():
    seen = []
    ok, report = run_gate(STEPS, lambda cmd: seen.append(cmd[2] if len(cmd) > 2 else cmd[-1]) or 0)
    assert ok and len(report) == len(STEPS)
    assert report[0].startswith("PASS lint")
