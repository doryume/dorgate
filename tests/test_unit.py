#!/usr/bin/env python3
"""Unit tests for process_alive zombie handling and idle state locking.

Offline, no root, no network: exercises the same patched app module as
test_idle_watcher.py through a real child process.
"""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path("/tmp/dg-unit")
APP = Path(__file__).resolve().parent.parent / "dorgate"

shutil.rmtree(ROOT, ignore_errors=True)
for name in ("configs", "data", "logs", "run"):
    (ROOT / name).mkdir(parents=True)
(ROOT / "data").chmod(0o700)
os.environ.update(
    DORGATE_BIN=str(ROOT / "unused-bin"),
    DORGATE_CONF_DIR=str(ROOT / "configs"),
    DORGATE_DATA_DIR=str(ROOT / "data"),
    DORGATE_LOG_DIR=str(ROOT / "logs"),
    DORGATE_RUN_DIR=str(ROOT / "run"),
    DORGATE_COMMAND=str(ROOT / "dorgate-cmd"),
)
os.environ.pop("DORGATE_AUTO_IDLE", None)

spec = importlib.util.spec_from_loader("dorgate_app", importlib.machinery.SourceFileLoader("dorgate_app", str(APP)))
app = importlib.util.module_from_spec(spec)
sys.modules["dorgate_app"] = app
spec.loader.exec_module(app)

PASS = []


def check(name, ok, detail=""):
    PASS.append(ok)
    print(("PASS" if ok else "FAIL") + f"  {name}" + (f"  [{detail}]" if detail and not ok else ""))


# ---- 1. zombie child reads as dead ----
child = subprocess.Popen([sys.executable, "-c", "pass"])
child.wait()  # become a zombie until we reap
check("zombie is dead for process_alive", app.process_alive(child.pid) is False)
child.poll()  # reap
check("reaped pid is dead", app.process_alive(child.pid) is False)
check("bogus pid is dead", app.process_alive(999999) is False)
check("own pid is alive", app.process_alive(os.getpid()) is True)

# ---- 2. idle state updates keep every writer's fields under concurrency ----
paths = app.build_paths()
threads = []


def writer(code, key):
    for _ in range(25):
        app.idle_state_update(paths, code, **{key: time.time()})


for index in range(4):
    th = threading.Thread(target=writer, args=(f"L{index % 2}", f"key{index}"))
    threads.append(th)
    th.start()
for th in threads:
    th.join()
state = app.idle_state_load(paths)
check("both locations present after concurrent writes", set(state) == {"L0", "L1"}, str(set(state)))
check(
    "all writer keys survived (no lost updates)",
    len(state.get("L0", {})) == 2 and len(state.get("L1", {})) == 2,
    json.dumps(state),
)
check("no leftover tmp file", not (ROOT / "run" / "idle-standby" / "state.json.tmp").exists())

# ---- 3. release request without a watcher fails cleanly ----
check("release request without watcher returns False", app.idle_release_request(paths, "NL") is False)

print()
print(f"{sum(PASS)}/{len(PASS)} checks passed")
sys.exit(0 if all(PASS) else 1)
