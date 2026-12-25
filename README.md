<div align="center">

# 🌑 Dorgate

### One Linux server. Many Psiphon exits. One simple panel.

**Run a separate Psiphon tunnel for every country — at the same time — and control them all from a single terminal menu or a tiny JSON API.**

<br>

[![Version](https://img.shields.io/badge/version-1.0.2-2ea043?style=for-the-badge)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Linux-systemd-e95420?style=for-the-badge&logo=linux&logoColor=white)](#-quick-start)
[![Python](https://img.shields.io/badge/python-3.8+-ffd343?style=for-the-badge&logo=python&logoColor=black)](#-requirements)
[![Locations](https://img.shields.io/badge/locations-AUTO_+_28_countries-8957e5?style=for-the-badge)](#-locations--ports)
[![Stars](https://img.shields.io/github/stars/doryume/dorgate?style=for-the-badge&color=f2cc60)](https://github.com/doryume/dorgate/stargazers)

**English** · [فارسی](README.fa.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

<br>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/doryume/dorgate/main/install.sh)
```

<sub>One line. Zero Python dependencies. Works on Ubuntu, Debian, Fedora, RHEL, Arch, Alpine and more.</sub>

</div>

---

## ✨ Why Dorgate?

Psiphon is a free tool that tunnels your traffic out through servers around the world. Dorgate runs **one Psiphon tunnel per country on your own server — all at once, each on its own port** — and wraps them in a panel to start, stop, watch and test them.

> You do **not** need to be an expert. If you can copy and paste one command, you can install it.

<table>
<tr>
<td width="50%" valign="top">

### 🌍 Multi-country, simultaneously
`AUTO` plus **28 country locations**, each with its own fixed SOCKS and HTTP port. Run one, a few, or all of them.

### 🎛️ Interactive panel
Type `kt` and drive everything with single keypresses — status, logs, ports, tests, updates.

### 🔌 JSON HTTP API
Everything the panel does is available over a token-protected API. Script it, dashboard it, automate it.

### 🌐 Web panel for users
`kt panel setup` and share links like `socks5://user:pass@host:port` — per-user, per-country, with quotas and a subscription URL (x-ui style).

</td>
<td width="50%" valign="top">

### 🧠 Idle watcher (memory saver)
Sleeping locations cost a few KB instead of ~40 MB. The first connection wakes the tunnel, and quiet tunnels stop again.

### 🛡️ Hardened by design
systemd sandboxing, token auth with throttling, validated runtime dirs, sanity-checked downloads.

### 🔄 Non-disruptive updates
`sudo kt update` keeps your configs, custom ports and running tunnels untouched.

</td>
</tr>
</table>

---

## 🧭 How it works

```mermaid
flowchart LR
    subgraph Clients
        A[Browser / App]
        B[Script / curl]
        C[Other devices]
    end

    subgraph Server["🖥️ Your Linux server"]
        M{{"Dorgate manager<br/><code>kt</code> · panel · API · watcher"}}
        P1["AUTO<br/>1080 / 8080"]
        P2["US<br/>1101 / 8101"]
        P3["DE<br/>1087 / 8087"]
        P4["… 25 more"]
    end

    A --> P1
    B --> P2
    C --> P3
    M -. controls .-> P1
    M -. controls .-> P2
    M -. controls .-> P3
    M -. controls .-> P4
    P1 & P2 & P3 & P4 ==> N(("🌐 Psiphon<br/>network"))
```

Each location is its own `psiphon-tunnel-core` process, listening on a **local** SOCKS port and a **local** HTTP port. Dorgate just makes starting, stopping, watching and testing them effortless.

---

## 📑 Table of Contents

<details open>
<summary><b>Start here</b></summary>

- [Requirements](#-requirements)
- [Quick start (3 steps)](#-quick-start)

</details>

<details open>
<summary><b>Everyday use</b></summary>

- [The interactive menu](#️-the-interactive-menu)
- [Command cheat-sheet](#️-command-cheat-sheet)
- [Locations & ports](#-locations--ports)
- [Change a location's port](#-change-a-locations-port)
- [Logs](#-logs)
- [Firewall & open ports](#-firewall--open-ports)
- [Ping & speed tests](#-ping--speed-tests)
- [Start on boot](#-start-on-boot-autostart)
- [Memory saver: idle watcher](#-memory-saver-idle-watcher)
- [Web panel: user configs & subscription](#-web-panel-user-configs--subscription)

</details>

<details open>
<summary><b>Integrations, maintenance & security</b></summary>

- [HTTP API](#-http-api)
- [Update](#️-update) · [Uninstall](#️-uninstall) · [Paths & env vars](#️-paths--environment-variables)
- [Troubleshooting](#-troubleshooting)
- [Security model](#-security-model) · [Reporting a vulnerability](#-reporting-a-vulnerability)
- [Features](#-feature-list) · [Credits](#-credits) · [License](#-license)

</details>

---

## 📋 Requirements

| | |
|---|---|
| **OS** | Any recent Linux with `systemd`. Ubuntu 22/24 and Debian are the most tested. The installer also detects the native package manager on Fedora, RHEL 8+, AlmaLinux, Rocky, CentOS 7, openSUSE, Arch, Manjaro and Alpine. |
| **Architecture** | **x86_64 only** — the Psiphon core binaries are built for x86_64 upstream. |
| **Python** | 3.8+. The installer checks the real version and, on distros that ship an older `python3` (RHEL/AlmaLinux 8, openSUSE Leap 15, CentOS 7), installs a newer one (`python39` / `python311`) and exposes it as `python3`. |
| **Size** | The smallest plan is enough — 1 CPU / 512 MB RAM works. |
| **Access** | `root`, or a user with `sudo`. |

<details>
<summary>🏔️ <b>Alpine Linux note</b></summary>

<br>

The installer is a bash script and Alpine ships `ash` without bash, so install bash first:

```bash
apk add --no-cache bash curl
```

After that, the standard one-liner works. (The installer also installs `procps` so the process table is complete.)

</details>

---

## 🚀 Quick start

### 🖥️ Step 1 — Get a server

Grab a small Linux VPS (almost any cheap one works) and log in:

```bash
ssh root@YOUR_SERVER_IP
```

### 📥 Step 2 — Install Dorgate

Paste this and press Enter:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/doryume/dorgate/main/install.sh)
```

The installer does everything for you:

- ✅ installs `curl`, `ca-certificates` and `python3` if missing
- ✅ downloads the Psiphon core engine
- ✅ installs the `dorgate` command **and** the short `kt` alias
- ✅ creates all location configs (`AUTO` + 28 countries)
- ✅ sets up the log, data and run folders

Verify it worked:

```bash
kt version      # → Dorgate 1.1.0
kt doctor       # → green OK lines
```

> 💡 **Want it to auto-start on every reboot?** Add `--enable-autostart` to the install command, or run `sudo kt autostart on` later.

### ▶️ Step 3 — Start a location

`AUTO` lets Psiphon pick the best server for you:

```bash
sudo kt start AUTO
kt status
```

Want a specific country? Use its two-letter code:

```bash
sudo kt start US      # United States
sudo kt start DE      # Germany
sudo kt start all     # every location at once
```

Each location listens on its **own local ports**:

```text
AUTO  →  SOCKS 127.0.0.1:1080   |  HTTP 127.0.0.1:8080
US    →  SOCKS 127.0.0.1:1101   |  HTTP 127.0.0.1:8101
```

Point any app at those addresses and you're tunneling. 🎉

---

## 🎛️ The interactive menu

Prefer a menu over typing commands? Just run:

```bash
kt
```

With a single keypress you can:

| | | |
|---|---|---|
| 📊 Full status | ▶️ Start `AUTO` / start, stop, restart a location | ⏯️ Start all / stop all |
| 📜 Tail a location's logs | 🔁 Toggle autostart | 🔌 Manage the HTTP API server |
| 🔧 Change a location's ports | 🧱 Firewall / open-port check | 📶 Ping & speed tests |
| 🩺 Doctor checks | ⬆️ Update Dorgate | 🗑️ Uninstall Dorgate |

> `dorgate` and `kt` are the same command — use whichever you like.

---

## ⌨️ Command cheat-sheet

> 🔐 Anything that starts/stops things or changes the system needs `sudo`. Read-only commands (`status`, `locations`, `logs`, `test`, `doctor`) do not.

<details open>
<summary><b>Core</b></summary>

| Command | What it does |
|---|---|
| `kt` | Open the interactive menu |
| `kt status` | Server status and every Psiphon instance |
| `kt locations` | List locations, ports and config paths |
| `sudo kt start AUTO` | Start the automatic location |
| `sudo kt start US` | Start one country |
| `sudo kt start all` | Start every location |
| `sudo kt stop US` / `sudo kt stop all` | Stop one / every location |
| `sudo kt restart US` | Restart one location |
| `kt logs US` · `kt logs US -f` | Latest log lines · follow live |
| `sudo kt port US --socks 1201 --http 8201` | Change a location's ports |
| `kt version` | Show the installed version |

</details>

<details>
<summary><b>Diagnostics</b></summary>

| Command | What it does |
|---|---|
| `kt firewall` (alias `kt ports`) | Check local ports + UFW/firewalld |
| `kt test` · `kt test AUTO` | Test all running locations · test one |
| `kt speed US` | Alias for `kt test US` |
| `kt doctor` | Check prerequisites and install health |

</details>

<details>
<summary><b>Autostart & idle watcher</b></summary>

| Command | What it does |
|---|---|
| `sudo kt autostart on` / `off` | Enable / disable start-on-boot |
| `kt autostart status` | Show autostart status |
| `sudo DORGATE_AUTO_IDLE=30 kt autostart on` | Boot into the idle watcher (memory saver) |
| `kt watcher status` | Idle-watcher state per location |
| `sudo kt watcher run --auto-idle 15` | Run the watcher in the foreground |

</details>

<details>
<summary><b>HTTP API</b></summary>

| Command | What it does |
|---|---|
| `sudo kt api start` | Install and start the API service |
| `kt api status` | Show API state, URL and a test command |
| `kt api serve` | Run the API in the foreground (no systemd) |
| `sudo kt api restart` | Restart the API service |
| `sudo kt api stop` | Stop and remove the API service |

</details>

<details>
<summary><b>Maintenance</b></summary>

| Command | What it does |
|---|---|
| `sudo kt update` | Update in place (keeps configs & running tunnels) |
| `sudo kt uninstall` | Remove Dorgate (keeps configs & binary) |
| `sudo kt uninstall --purge` | Remove **everything** |

</details>

---

## 🌍 Locations & ports

`AUTO` uses Psiphon's automatic server selection:

```text
AUTO SOCKS: 127.0.0.1:1080     AUTO HTTP: 127.0.0.1:8080
```

Every country gets its own **unique, fixed** ports, so they can all run together:

<details>
<summary><b>🗺️ Show all 28 countries</b></summary>

<br>

| | Code | Country | SOCKS | HTTP | | Code | Country | SOCKS | HTTP |
|:-:|:-:|---|:-:|:-:|:-:|:-:|---|:-:|:-:|
| 🇦🇹 | `AT` | Austria | 1081 | 8081 | 🇯🇵 | `JP` | Japan | 1095 | 8095 |
| 🇧🇪 | `BE` | Belgium | 1082 | 8082 | 🇳🇱 | `NL` | Netherlands | 1096 | 8096 |
| 🇧🇬 | `BG` | Bulgaria ¹ | 1083 | 8083 | 🇳🇴 | `NO` | Norway | 1097 | 8097 |
| 🇨🇦 | `CA` | Canada | 1084 | 8084 | 🇵🇱 | `PL` | Poland | 1098 | 8098 |
| 🇨🇭 | `CH` | Switzerland | 1085 | 8085 | 🇷🇴 | `RO` | Romania | 1099 | 8099 |
| 🇨🇿 | `CZ` | Czechia | 1086 | 8086 | 🇸🇪 | `SE` | Sweden | 1100 | 8100 |
| 🇩🇪 | `DE` | Germany | 1087 | 8087 | 🇺🇸 | `US` | United States | 1101 | 8101 |
| 🇩🇰 | `DK` | Denmark | 1088 | 8088 | 🇦🇺 | `AU` | Australia | 1102 | 8102 |
| 🇪🇪 | `EE` | Estonia ¹ | 1089 | 8089 | 🇪🇸 | `ES` | Spain | 1103 | 8103 |
| 🇫🇮 | `FI` | Finland | 1090 | 8090 | 🇮🇩 | `ID` | Indonesia | 1104 | 8104 |
| 🇫🇷 | `FR` | France | 1091 | 8091 | 🇮🇪 | `IE` | Ireland | 1105 | 8105 |
| 🇬🇧 | `GB` | United Kingdom | 1092 | 8092 | 🇱🇹 | `LT` | Lithuania | 1106 | 8106 |
| 🇮🇳 | `IN` | India | 1093 | 8093 | 🇷🇸 | `RS` | Serbia | 1107 | 8107 |
| 🇮🇹 | `IT` | Italy | 1094 | 8094 | 🇸🇬 | `SG` | Singapore | 1108 | 8108 |

</details>

The country list (**28 egress regions**) was verified against the **live Psiphon client** — the `AvailableEgressRegions` set reported by `psiphon-tunnel-core` on the same propagation channel these configs use.

> 🧩 **¹ Legacy regions:** `BG` and `EE` are kept for backward compatibility but were **not** in the current live region set. They're harmless if unused — a fixed region with no available server just won't connect. To remove them, delete `/etc/psiphon/configs/psiphon.BG.config` and `/etc/psiphon/configs/psiphon.EE.config`.

> 🔒 **Ports are stable across updates.** New locations always take the next free port instead of renumbering existing ones, so your firewall rules keep working.

---

## 🔧 Change a location's port

If a default port is already taken on your server (say something else uses `1092`), reassign it:

```bash
sudo kt port GB --socks 1201 --http 8201
sudo kt port GB --socks 1201          # change SOCKS only, keep HTTP
sudo kt restart GB                    # apply, if the location is running
```

You can also do this from the panel with `p) Change location port`. Dorgate rejects ports that clash with another location or fall out of range.

---

## 📜 Logs

Every location writes its own log file:

```text
/var/log/dorgate/psiphon.AUTO.log
/var/log/dorgate/psiphon.US.log
```

```bash
kt logs AUTO       # last lines
kt logs US -f      # follow live (Ctrl-C to stop)
```

---

## 🧱 Firewall & open ports

```bash
kt firewall
```

Reports:

- whether each SOCKS/HTTP port is free or listening
- UFW status and matching allow rules
- firewalld status and matching allowed ports

---

## 📶 Ping & speed tests

Test running locations through their SOCKS proxy:

```bash
kt test           # all running locations
kt test AUTO      # one location
kt speed US       # alias for: kt test US
```

Only **running** locations can be tested — a stopped one shows `not listening`.

<details>
<summary><b>Test options</b></summary>

```bash
kt test AUTO --no-speed
kt test US --timeout 30
kt test AUTO --url https://www.gstatic.com/generate_204
kt test AUTO --speed-url https://speed.cloudflare.com/__down?bytes=1048576
```

</details>

> ℹ️ The "ping" value is HTTPS request latency **through the proxy**, not ICMP ping.

---

## 🔁 Start on boot (autostart)

Dorgate can start every configured location automatically when the server reboots:

```bash
sudo kt autostart on       # enable
sudo kt autostart off      # disable
kt autostart status        # check
systemctl status dorgate.service
```

---

## 🧠 Memory saver: idle watcher

Every Psiphon tunnel costs roughly **35–40 MB of RAM even with zero traffic**. On a small server with several locations, that is the biggest memory cost — and tuning the Go runtime barely moves it (we measured ~1 MB).

The idle watcher flips the model, similar to systemd socket activation:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Standby: watcher starts
    Standby: 💤 Standby<br/>tiny stub listens on the ports<br/>(a few KB)
    Running: 🟢 Running<br/>real tunnel (~40 MB)
    Standby --> Running: first connection wakes the tunnel
    Running --> Running: traffic keeps it awake
    Running --> Standby: quiet for the idle timeout
```

- While a location is unused, a tiny stub inside the manager listens on its SOCKS/HTTP ports instead of a full tunnel.
- The **first connection wakes the real tunnel**, and the manager splices that client through.
- A tunnel that stays quiet for the configured time is stopped again.
- `AUTO` is always exempt — it stays up as the around-the-clock fallback, so a client that hits a still-sleeping location can be pointed at `AUTO` as a safety net.

```bash
sudo DORGATE_AUTO_IDLE=30 dorgate autostart on   # boot into the watcher
sudo dorgate watcher status                        # per-location idle state
sudo dorgate watcher run --auto-idle 15            # foreground, no systemd
```

<details>
<summary><b>Details & settings</b></summary>

- `DORGATE_AUTO_IDLE=<minutes>` stops tunnels unused this long (0 or unset = disabled, plain `start all` boot as before). With it set, `autostart on` writes a `Type=simple` unit running `watcher run`; without it, the classic `Type=oneshot` unit running `start all`.
- `DORGATE_IDLE_POLL_SECONDS=<n>` — poll interval (default 30, minimum 2).
- Traffic through a tunnel keeps it awake; quiet ones stop after the timeout.
- Locations started manually are never stopped by the watcher, and a manual start while a location is in standby asks the watcher to free its ports first (a root-only control socket under the run dir, no network exposure).
- Query state over the API with `GET /api/watcher`.

</details>

> ⚠️ **Client note (cold start):** the first connection to a sleeping location *wakes* the tunnel and is **held open**; it is spliced through as soon as the tunnel really carries traffic, so a client that simply waits needs no retry. A cold Psiphon handshake takes **about 60-90 seconds** (a warm one, a few seconds; the local ports open within a second, but the engine rejects proxied requests until its upstream tunnel is up, and the watcher waits for exactly that). Clients with a shorter timeout than that will see the first request fail, so **make them retry** (two or three attempts spaced a few seconds apart is enough). The watcher gives up on a held connection after 150 s. Keep `AUTO` running and pointed at the same egress region if your clients cannot retry.

---

## 🔌 HTTP API

Everything the panel does is also available over a small JSON HTTP API — drive Dorgate from a script, a dashboard or another app. It uses only the Python standard library: **no extra dependencies**.

### Start it

```bash
sudo kt api start          # install + start as a systemd service (recommended)
kt api status              # show state, URL, and the test command
sudo kt api restart        # restart the service
sudo kt api stop           # stop and remove the service
kt api serve               # run in the foreground (Ctrl-C to stop, no systemd)
```

By default the API listens on **`127.0.0.1:8900`** — loopback only, so it is not reachable from the internet. Change that with `--host` / `--port`:

```bash
sudo kt api start --host 127.0.0.1 --port 9000
```

> ⚠️ Binding to a public address (`--host 0.0.0.0`) exposes the API to the network. Only do this together with a firewall rule limited to trusted IPs, and treat the token as a password.

### Authentication

Every request needs the token. It's generated on first use and stored in `/etc/psiphon/api-token` with `0600` permissions. Send it as a header — there is deliberately **no query-parameter form**, because a token in the URL is world-readable in `/proc/<pid>/cmdline` and persists in shell history:

```bash
TOKEN=$(sudo cat /etc/psiphon/api-token)

curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8900/api/status
curl -s -H "X-Api-Token: $TOKEN"          http://127.0.0.1:8900/api/status
```

Requests without a valid token get `401`, and repeated failures from the same address are throttled with `429`. Set `DORGATE_API_TOKEN` in the environment to override the token file (handy for rotation without touching disk) — the environment value always wins.

### Endpoints

| Method | Endpoint | What it does |
|:-:|---|---|
| `GET` | `/` | List every endpoint |
| `GET` | `/api/version` | Version and update source |
| `GET` | `/api/status` | Full server + per-location status |
| `GET` | `/api/locations` | Configured locations, ports, config paths |
| `GET` | `/api/logs/{LOC}?lines=100` | Tail one location's log (`lines` max 2000) |
| `GET` | `/api/autostart` | Autostart state |
| `GET` | `/api/watcher` | Idle-watcher state |
| `GET` | `/api/doctor` | Run the doctor checks |
| `POST` | `/api/start/{LOC\|all}` | Start locations |
| `POST` | `/api/stop/{LOC\|all}` | Stop locations |
| `POST` | `/api/restart/{LOC\|all}` | Restart locations |
| `POST` | `/api/test/{LOC\|all}?timeout=20&no_speed=1` | Latency / speed test through SOCKS |
| `POST` | `/api/autostart/{on\|off\|toggle}` | Change autostart |
| `POST` | `/api/port/{LOC}` | Change ports: `{"socks": 1201, "http": 8201}` |

`{LOC}` is a location code (`AUTO`, `US`, `DE`, …). Endpoints that change the system (`start`, `stop`, `restart`, `autostart`, `port`) need the service to run as root and return `403` otherwise — installing with `sudo kt api start` already covers this.

### Example

```bash
TOKEN=$(sudo cat /etc/psiphon/api-token)
BASE=http://127.0.0.1:8900

# what is running right now?
curl -s -H "Authorization: Bearer $TOKEN" "$BASE/api/status" | python3 -m json.tool

# start every location
curl -s -X POST -H "Authorization: Bearer $TOKEN" "$BASE/api/start/all"

# move US to new ports
curl -s -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"socks":1201,"http":8201}' \
  "$BASE/api/port/US"

# last 50 log lines for AUTO
curl -s -H "Authorization: Bearer $TOKEN" "$BASE/api/logs/AUTO?lines=50"
```

<details>
<summary><b>API environment overrides</b></summary>

```bash
DORGATE_API_HOST=127.0.0.1        # bind address
DORGATE_API_PORT=8900             # port
DORGATE_API_TOKEN_FILE=/etc/psiphon/api-token
DORGATE_API_TOKEN=...             # token override (wins over the file)
```

</details>

---

## ⬆️ Update

```bash
sudo kt update
```

**Updates are non-disruptive by design** — a running server keeps working:

- ✅ existing configs are kept, **including custom ports**
- ✅ the Psiphon core binary is kept as-is (not re-downloaded)
- ✅ running tunnels are **not** stopped; autostart is **not** changed
- ✅ only **new** location configs are added

New locations are added but not started automatically. Start them when ready:

```bash
sudo kt start all
```

<details>
<summary><b>Optional, opt-in refreshes (can be disruptive)</b></summary>

```bash
sudo kt update --force-psiphon    # also re-download the core binary
sudo kt update --force-configs    # overwrite configs (RESETS custom ports)
```

</details>

You can also update from the panel (`u) Update Dorgate`) or by re-running the one-line installer — it behaves the same safe way.

> 📝 `kt update` pulls from GitHub `main`. See the [CHANGELOG](CHANGELOG.md) for what changed between versions.

---

## 🌐 Web panel: user configs & subscription

Dorgate ships a small **web panel** (like x-ui) for handing out proxy configs: you create users in the browser, and each user gets their own username/password and **one SOCKS5 + one HTTP link per country** — the country is baked into the port, so a link always exits in the country its name says.

```
socks5://ali:sHh7K2m9Qx4wNp1z@example.com:10123#Dorgate%20US%20SOCKS5
```

**How it works:** the panel puts a `3proxy` gateway in front of your running tunnels. Each (user, country) pair listens on its own port with username/password auth and chains into that country's Psiphon tunnel. Psiphon itself has no auth, so this is what turns "one shared tunnel" into "many users, each with a private config" — with per-user traffic counters and optional quota/expiry.

### 📥 Set it up (one command)

```bash
sudo kt panel setup --domain panel.example.com        # or --server-ip 1.2.3.4
```

That installs `3proxy` (apt, or the official 1.0.6 .deb as fallback), writes the systemd service, and starts the panel on port `2098`. Then open `http://<server>:2098/`, set the admin password on first visit, add your first user, and hand them their links.

<details>
<summary><b>More ways to run it</b></summary>

```bash
sudo kt panel status        # users, gateway PID, service state
sudo kt panel stop          # stop the panel service and the gateway
sudo dorgate panel serve --host 127.0.0.1 --port 2098   # foreground, no systemd
```

Run it behind nginx + TLS if the panel faces the internet directly; the panel itself speaks plain HTTP with an HMAC-signed session cookie (12 h) and a PBKDF2-hashed admin password.

</details>

<details>
<summary><b>What the panel gives each user</b></summary>

- **One SOCKS5 + one HTTP link per country** — copy-paste into any client, or scan/use as subscription
- **Subscription URL** per user (base64, client-app friendly): the user adds one URL, gets every link, and updates on refresh
- **Per-user traffic counter** parsed from the gateway log, shown in MB/GB
- **Optional quota (GB) and expiry (days)** — the user's links stop working when either is hit
- **Enable/disable with one click**, password reset, usage reset — all without touching the tunnels
- Users you disable or delete lose access within seconds; tunnels and other users are untouched

</details>

<details>
<summary><b>Ports, files & environment</b></summary>

```text
Panel:          http://0.0.0.0:2098 (change with --port / DORGATE_PANEL_PORT)
User links:     SOCKS ports 10000-14999, HTTP ports 15000-19999
Gateway config: /var/lib/dorgate-panel/3proxy.cfg (generated, 0600)
Gateway log:    /var/lib/dorgate-panel/logs/ (30-day rotation, per-user bytes)
```

```bash
DORGATE_PANEL_DIR=/var/lib/dorgate-panel   # panel state + gateway files
DORGATE_PANEL_HOST=0.0.0.0                 # panel bind address
DORGATE_PANEL_PORT=2098                    # panel port
DORGATE_PUBLIC_HOST=panel.example.com      # host in user links (or --domain)
DORGATE_SERVER_IP=1.2.3.4                  # fallback for links (or --server-ip)
DORGATE_3PROXY_BIN=/usr/bin/3proxy         # gateway binary path
```

Changing the user list, quotas or passwords regenerates the gateway config and restarts `3proxy` (its SIGHUP can't open/close listeners, so a restart is the only honest way). Existing client connections drop and reconnect within seconds.

</details>

---

## 🗑️ Uninstall

```bash
sudo kt uninstall
```

This stops all locations, disables and removes `dorgate.service`, removes the `dorgate` and `kt` commands, and removes the runtime directories (`/run/dorgate`, `/var/log/dorgate`, `/tmp/psiphon`). Your configs and the Psiphon binary in `/etc/psiphon` are **kept** by default.

```bash
sudo kt uninstall --purge            # remove EVERYTHING, incl. configs and binary
sudo kt uninstall --yes              # skip the confirmation prompt (scripts)
sudo kt uninstall --purge --yes
```

You can also uninstall from the panel (`x) Uninstall Dorgate`).

<details>
<summary><b>Manual cleanup (if the <code>kt</code> command is already gone)</b></summary>

```bash
sudo systemctl disable --now dorgate.service 2>/dev/null || true
sudo rm -f /etc/systemd/system/dorgate.service
sudo systemctl daemon-reload 2>/dev/null || true
sudo rm -f /usr/local/bin/dorgate /usr/local/bin/kt
sudo rm -rf /run/dorgate /var/log/dorgate /tmp/psiphon
sudo rm -rf /etc/psiphon   # only if you also want to delete configs and the binary
```

</details>

---

## 🗂️ Paths & environment variables

```text
Psiphon binary: /etc/psiphon/psiphon-tunnel-core-x86_64
Configs:        /etc/psiphon/configs
Data roots:     /tmp/psiphon
Logs:           /var/log/dorgate
PID files:      /run/dorgate
Systemd unit:   /etc/systemd/system/dorgate.service
API unit:       /etc/systemd/system/dorgate-api.service
API token:      /etc/psiphon/api-token
```

<details>
<summary><b>Runtime overrides</b></summary>

```bash
DORGATE_BIN=/path/to/psiphon-tunnel-core-x86_64
DORGATE_CONF_DIR=/path/to/configs
DORGATE_DATA_DIR=/path/to/data
DORGATE_LOG_DIR=/path/to/logs
DORGATE_RUN_DIR=/path/to/run
DORGATE_SERVICE_PATH=/etc/systemd/system/dorgate.service
DORGATE_API_SERVICE_PATH=/etc/systemd/system/dorgate-api.service
DORGATE_API_TOKEN_FILE=/etc/psiphon/api-token
DORGATE_PANEL_DIR=/var/lib/dorgate-panel
DORGATE_PANEL_HOST=0.0.0.0
DORGATE_PANEL_PORT=2098
DORGATE_PUBLIC_HOST=panel.example.com
DORGATE_SERVER_IP=1.2.3.4
DORGATE_3PROXY_BIN=/usr/bin/3proxy
```

</details>

<details>
<summary><b>Go runtime tuning (off by default)</b></summary>

```bash
DORGATE_GOGC=50                 # GC target percentage (default: Go's own value)
DORGATE_GOMEMLIMIT=45MiB        # soft memory limit per tunnel process
```

These are opt-in on purpose. The Go runtime defaults are a safe baseline; lowering `GOGC` or setting a tight `GOMEMLIMIT` trades **more CPU** for a smaller resident set, which can hurt a small or single-core server. Set `DORGATE_*` in the environment before starting, or add them to the systemd unit, then `sudo kt restart all`. If set, they are also written into the autostart unit so reboots behave the same as manual starts. An explicit `DORGATE_*` value always wins over an inherited `GOGC`/`GOMEMLIMIT`.

</details>

<details>
<summary><b>Idle watcher & installer overrides</b></summary>

```bash
# Idle watcher
DORGATE_AUTO_IDLE=30             # stop tunnels unused this many minutes (0 = off)
DORGATE_IDLE_POLL_SECONDS=30     # watcher poll interval (minimum 2)

# Installer
DORGATE_INSTALL_PATH=/usr/local/bin/dorgate
DORGATE_SHORT_PATH=/usr/local/bin/kt
DORGATE_GITHUB_REPO=doryume/dorgate
DORGATE_GITHUB_REF=main
```

</details>

---

## 🩹 Troubleshooting

<details>
<summary><b><code>Psiphon binary not found</code></b></summary>

<br>

Run the bootstrap installer again:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/doryume/dorgate/main/install.sh)
```

</details>

<details>
<summary><b><code>not listening</code> in a speed test</b></summary>

<br>

Start the location first, then test it:

```bash
sudo kt start AUTO
kt test AUTO
```

</details>

<details>
<summary><b>Permission errors</b></summary>

<br>

Starting, stopping, restarting and autostart need root:

```bash
sudo kt start AUTO
sudo kt stop all
```

</details>

<details>
<summary><b>Check overall health</b></summary>

<br>

```bash
kt doctor
kt status
kt locations
```

</details>

<details>
<summary><b>API returns <code>401</code> or <code>403</code></b></summary>

<br>

`401` means the token is missing or wrong — send it as shown in [HTTP API](#-http-api). `403` means the endpoint needs root: install the API as a service with `sudo kt api start`, or run `sudo kt api serve`.

To check it's up, and to read the token:

```bash
kt api status
sudo cat /etc/psiphon/api-token
```

</details>

---

## 🔐 Security model

Dorgate runs **as root** (starting and stopping tunnels requires it), so the design is built around protecting that surface. Short version — full details in [SECURITY.md](SECURITY.md):

| 🛡️ Layer | How it's protected |
|---|---|
| **Network surface** | The HTTP API is the only network-facing piece and listens on `127.0.0.1` by default. Every request needs the token (headers only — the URL query form was removed on purpose); repeated failures from one address are throttled with `429`. |
| **API token** | A root-equivalent secret: 192 bits of entropy, stored `0600`, compared in constant time. Treat it like a password; rotate by deleting the token file or setting `DORGATE_API_TOKEN`. |
| **systemd sandboxing** | Both units use `ProtectSystem=strict`, `NoNewPrivileges`, `MemoryDenyWriteExecute` and bounded `ReadWritePaths`, so a bug in the manager or tunnel doesn't automatically mean a writable filesystem. Tunnels still connect normally under the sandbox. |
| **Runtime directories** | Validated — the manager refuses to use a data directory that someone else pre-created in `/tmp` (a known local-attack pattern against root services). |
| **Downloads** | Sanity-checked before being executed as root (size + ELF/x86-64 header). The bootstrap still fetches code over TLS from GitHub; pin `DORGATE_GITHUB_REF` to a tag for a frozen supply chain. |

### 🚨 Reporting a vulnerability

Please report security issues **privately** via GitHub's [private vulnerability reporting](https://github.com/doryume/dorgate/security/advisories/new).

Include: the affected version (`kt version`), the distribution, what you did, what you expected and — if possible — a minimal reproduction. You'll get an acknowledgement within a few days, and credit in the changelog unless you prefer to stay anonymous.

Please **do not** open a public issue for anything you believe is exploitable, and do not test against servers you don't own.

---

## 📦 Feature list

- One-line install on a fresh Ubuntu server
- Multi-distribution installer (apt, dnf, yum, zypper, pacman, apk)
- Interactive terminal panel + short alias `kt`
- `AUTO` location on SOCKS `1080` / HTTP `8080`
- **28** country locations on unique ports (verified against the live client)
- Customizable per-location SOCKS/HTTP ports (CLI or panel)
- Start / stop / restart one location or all
- Full status view with server usage and per-process Psiphon CPU/RAM
- Separate log file per location
- Firewall / open-port checker for UFW and firewalld
- Per-location ping and download speed tests through SOCKS
- Idle watcher that cuts RAM for unused locations
- Safe, non-disruptive in-place updates
- Clean uninstall (with optional purge)
- Optional `systemd` autostart
- **JSON HTTP API** with token auth for programmatic control
- **Web panel** (`kt panel`) — per-user proxy links, subscription URLs, quotas and traffic stats (x-ui style)
- **No Python package dependencies**

---

## 🙌 Credits

- Dorgate is a fork of **xPsiphon** by [IzumiRain](https://github.com/IzumiRain) (MIT) — thanks for the excellent base
- Psiphon tunnel core binary — [Psiphon-Labs](https://github.com/Psiphon-Labs)
- Psiphon Linux reference project — [SpherionOS/PsiphonLinux](https://github.com/SpherionOS/PsiphonLinux)

## 💖 Donate

If Dorgate saves you time, consider supporting the project — see the [Donate](#-donate) details in the repository.

## 📄 License

[MIT](LICENSE) © Dorgate contributors · بازنویسی از xPsiphon © IzumiRain

Fork of [xPsiphon](https://github.com/IzumiRain/xPsiphon) by [IzumiRain](https://github.com/IzumiRain)

<div align="center">

<br>

**[⬆ Back to top](#-dorgate)** · [فارسی](README.fa.md) · [Changelog](CHANGELOG.md)

<sub>Made with 🌑 for people who just want it to work.</sub>

</div>
