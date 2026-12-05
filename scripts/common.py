"""Paths and helpers shared by the part runners (partX_*/run.py).

Tool locations default to <repo>/tools (env/build_tools.sh) or /opt/tools (container); override with
TOOLS=<dir> or the per-tool variables NGSPICE, CACTI_DIR, NVSIM, RAMULATOR_PY, GEM5_DIR.
Results go to <repo>/results/<part>/ (override with RESULTS=<dir>).
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("TOOLS", REPO / "tools"))
RESULTS = Path(os.environ.get("RESULTS", REPO / "results"))


def tool_path(env: str, default: Path, fallback: str = "") -> Path:
    """Tool location from $env, else the default under TOOLS, else `fallback` on PATH."""
    if os.environ.get(env):
        return Path(os.environ[env])
    if default.exists() or not fallback:
        return default
    found = shutil.which(fallback)
    return Path(found) if found else default


NGSPICE = tool_path("NGSPICE", TOOLS / "ngspice/bin/ngspice", "ngspice")
CACTI_DIR = tool_path("CACTI_DIR", TOOLS / "cacti")
NVSIM = tool_path("NVSIM", TOOLS / "NVSim/nvsim", "nvsim")
RAMULATOR_PY = tool_path("RAMULATOR_PY", TOOLS / "ramulator2/python")
GEM5_DIR = tool_path("GEM5_DIR", TOOLS / "gem5")


def out_dir(part: str) -> Path:
    d = RESULTS / part
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(cmd, cwd: Path, log: Path = None, env=None) -> str:
    """Run a command, fail loudly, return stdout (also written to `log`)."""
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=env)
    if log:
        log.write_text(p.stdout + ("\n--- stderr ---\n" + p.stderr if p.stderr.strip() else ""))
    if p.returncode != 0:
        raise SystemExit(f"command failed ({p.returncode}): {' '.join(map(str, cmd))}\n{p.stderr[-2000:]}")
    return p.stdout


def save_summary(part: str, data: dict) -> Path:
    path = out_dir(part) / "summary.json"
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"wrote {path.relative_to(REPO) if path.is_relative_to(REPO) else path}")
    return path


def plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as pyplot
    return pyplot
