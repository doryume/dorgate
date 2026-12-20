#!/usr/bin/env python3
"""Integration test for the Dorgate idle watcher, fully local and fake.

Fake "tunnel" binaries stand in for psiphon-tunnel-core; the real manager code
(imported from the patched single-file app) drives everything else.
"""
import importlib.util
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

ROOT = Path("/tmp/dg-test")
APP = Path(__file__).resolve().parent.parent / "dorgate"

# ---- fresh test environment ----
import shutil

shutil.rmtree(ROOT, ignore_errors=True)
(ROOT / "configs").mkdir(parents=True)
for name in ("configs", "data", "logs", "run"):
    (ROOT / name).mkdir(exist_ok=True)
(ROOT / "data").chmod(0o700)

os.environ.update(
    DORGATE_BIN=str(ROOT / "fake-tunnel"),
    DORGATE_CONF_DIR=str(ROOT / "configs"),
    DORGATE_DATA_DIR=str(ROOT / "data"),
    DORGATE_LOG_DIR=str(ROOT / "logs"),
    DORGATE_RUN_DIR=str(ROOT / "run"),
    DORGATE_COMMAND=str(ROOT / "dorgate-cmd"),
)
os.environ.pop("DORGATE_AUTO_IDLE", None)

# ---- fake tunnel binary: binds config ports after a startup delay, echoes ----
FAKE = ROOT / "fake-tunnel"
FAKE.write_text(
    """#!/usr/bin/env python3
import json, signal, socket, sys, time

args = sys.argv[1:]
config = json.load(open(args[args.index("-config") + 1]))
time.sleep(1.0)  # simulate tunnel startup
sockets = []
for key in ("LocalSocksProxyPort", "LocalHttpProxyPort"):
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", int(config[key])))
    s.listen(8)
    sockets.append(s)

import threading  # noqa: E402

def handle(c):
    try:
        while True:
            d = c.recv(4096)
            if not d:
                break
            c.sendall(d)  # echo
    except OSError:
        pass
    finally:
        c.close()

stop = False
def bye(*a):
    global stop
    stop = True
signal.signal(signal.SIGTERM, bye)
while not stop:
    for s in sockets:
        s.settimeout(0.2)
        try:
            c, _ = s.accept()
            threading.Thread(target=handle, args=(c,), daemon=True).start()
        except socket.timeout:
            pass
        except OSError:
            pass
""",
    encoding="utf-8",
)
FAKE.chmod(0o755)

import subprocess  # noqa: E402  (after env setup)

# ---- import the patched app as a module ----
spec = importlib.util.spec_from_loader(
    "dorgate_app", importlib.machinery.SourceFileLoader("dorgate_app", str(APP))
)
app = importlib.util.module_from_spec(spec)
sys.modules["dorgate_app"] = app
spec.loader.exec_module(app)

assert app.VERSION == "1.0.0", app.VERSION
paths = app.build_paths()

# three locations
CFG = {
    "AUTO": (11080, 11081),
    "NL": (11090, 11091),
    "GB": (11092, 11093),
}
for code, (socks, http) in CFG.items():
    (paths.conf_dir / f"psiphon.{code}.config").write_text(
        json.dumps(
            {
                "LocalSocksProxyPort": socks,
                "LocalHttpProxyPort": http,
                "PropagationChannelId": "FFFFFFFFFFFFFFFF",
            }
        )
        + "\n",
        encoding="utf-8",
    )

locations = {loc.code: loc for loc in app.discover_locations(paths)}
assert set(locations) == {"AUTO", "NL", "GB"}, locations

PASS = []


def check(name, ok, detail=""):
    PASS.append(ok)
    print(("PASS" if ok else "FAIL") + f"  {name}" + (f"  [{detail}]" if detail and not ok else ""))


def port_taken(port):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        return False
    except OSError:
        return True
    finally:
        s.close()


# ---- 1. watcher brings AUTO up and binds stubs for stopped locations ----
w = app.IdleWatcher(paths, minutes=0.08, poll=0.5)  # 0.08 min ~= 5s idle timeout
w.open_control()  # run() opens it in production; tests drive the loop directly
w.cycle()
check("AUTO auto-started by watcher", bool(app.running_pids(paths, locations["AUTO"])))
time.sleep(0.3)
check("stub bound on NL socks port", port_taken(11090))
check("stub bound on NL http port", port_taken(11091))
check("stub bound on GB socks port", port_taken(11092))
check("no stub for AUTO (always exempt)", "AUTO" not in w._stub_sockets)
state = app.idle_state_load(paths)
check("state records standby", state.get("NL", {}).get("standby") is True, str(state))

# ---- 2. connect to stub -> tunnel starts -> splice echoes through ----
cli = socket.create_connection(("127.0.0.1", 11090), timeout=5)
cli.settimeout(15)
deadline = time.time() + 30
while time.time() < deadline and not app.running_pids(paths, locations["NL"]):
    time.sleep(0.2)
check("tunnel started on first connect", bool(app.running_pids(paths, locations["NL"])))

# client may need a retry if the RST window hit; try handshake after start
payload = b"hello-through-splice"
try:
    cli.sendall(payload)
    echo = b""
    while len(echo) < len(payload):
        chunk = cli.recv(4096)
        if not chunk:
            break
        echo += chunk
    ok_splice = echo == payload
except OSError:
    ok_splice = False
cli.close()
check("splice echoed the payload both ways", ok_splice, repr(echo[:40]) if not ok_splice else "")

state = app.idle_state_load(paths)
check("handoff counted in state", state.get("NL", {}).get("handoffs") == 1, str(state))
check("standby flag cleared after wake", state.get("NL", {}).get("standby") is False)

# ---- 3. quiet tunnel stops after the idle timeout, stub rebinds ----
time.sleep(6.5)  # > idle timeout (4.8s)
w.cycle()
check("idle tunnel stopped", not app.running_pids(paths, locations["NL"]))
time.sleep(0.4)
check("stub rebound after idle-out", port_taken(11090))
state = app.idle_state_load(paths)
check("idled_out_at recorded", isinstance(state.get("NL", {}).get("idled_out_at"), (int, float)))

# ---- 4. manually started tunnel is never stopped by the watcher ----
app.start_location(paths, locations["GB"])
time.sleep(6.0)
w.cycle()
check("externally started GB left running", bool(app.running_pids(paths, locations["GB"])))

# ---- 5. AUTO keeps running the whole time ----
check("AUTO never idled", bool(app.running_pids(paths, locations["AUTO"])))

# ---- 6. env parsing ----
os.environ["DORGATE_AUTO_IDLE"] = "abc"
check("invalid DORGATE_AUTO_IDLE -> disabled", app.idle_minutes_from_env() == 0)
os.environ["DORGATE_AUTO_IDLE"] = "45"
check("valid DORGATE_AUTO_IDLE parsed", app.idle_minutes_from_env() == 45)
os.environ["DORGATE_AUTO_IDLE"] = "0"
check("DORGATE_AUTO_IDLE=0 disables", app.idle_minutes_from_env() == 0)
os.environ.pop("DORGATE_AUTO_IDLE")

# ---- 7. service unit switches boot mode ----
unit_oneshot = app.service_unit(paths)
check("default unit is oneshot start-all", "Type=oneshot" in unit_oneshot and "start all" in unit_oneshot)
os.environ["DORGATE_AUTO_IDLE"] = "30"
unit_watcher = app.service_unit(paths)
check(
    "watcher unit is simple with watcher run",
    "Type=simple" in unit_watcher and f"{os.environ['DORGATE_COMMAND']} watcher run" in unit_watcher,
    unit_watcher,
)
check("watcher unit forwards DORGATE_AUTO_IDLE", 'Environment="DORGATE_AUTO_IDLE=30"' in unit_watcher)
os.environ.pop("DORGATE_AUTO_IDLE")

# ---- 8. status helpers do not crash ----
os.environ["DORGATE_AUTO_IDLE"] = "30"
check("watcher_print_status returns 0", app.watcher_print_status(paths) == 0)
status = app.watcher_api_status(paths)
check("watcher_api_status shape", status["ok"] and status["enabled"] and len(status["locations"]) == 3)
os.environ.pop("DORGATE_AUTO_IDLE")

# ---- cleanup ----
w.stop_event.set()
w.close_listeners()
for loc in locations.values():
    try:
        app.stop_location(paths, loc)
    except SystemExit:
        pass
for pid in threading.enumerate():
    pass  # daemon threads die with the process

print()
print(f"{sum(PASS)}/{len(PASS)} checks passed")
sys.exit(0 if all(PASS) else 1)
