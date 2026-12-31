#!/usr/bin/env python3
"""Run Ookla speed tests and pings on a schedule and write the results to InfluxDB.

A small standard-library replacement for breadlysm/speedtest-to-influxdb (MIT).
Settings, measurement names, fields and tags match the original.
"""
import base64
import datetime
import hashlib
import io
import json
import os
import re
import signal
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

BYTES_PER_MBIT = 125000


def env(name, default=""):
    return os.environ.get(name) or default


ADDRESS = env("INFLUX_DB_ADDRESS", "influxdb")
PORT = int(env("INFLUX_DB_PORT", "8086"))
USER = env("INFLUX_DB_USER")
PASSWORD = env("INFLUX_DB_PASSWORD")
DATABASE = env("INFLUX_DB_DATABASE", "speedtests")
TAGS = env("INFLUX_DB_TAGS")
SPEEDTEST_INTERVAL = int(env("SPEEDTEST_INTERVAL", "180"))  # minutes
SERVER_ID = env("SPEEDTEST_SERVER_ID")
PING_INTERVAL = int(env("PING_INTERVAL", "120"))  # seconds, 0 disables
PING_TARGETS = [t.strip() for t in env("PING_TARGETS", "1.1.1.1,8.8.8.8").split(",") if t.strip()]
DEBUG = env("LOG_TYPE", "info").lower() == "debug"
DRY_RUN = env("DRY_RUN") == "1"  # print what would be written instead of writing it


def log(message, level="INFO"):
    if level != "DEBUG" or DEBUG:
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"{stamp} [{level}] {message}", flush=True)


# ---- InfluxDB line protocol ----

def escape(text):
    return re.sub(r"([,= ])", r"\\\1", str(text).replace("\n", " "))


def field(value):
    # int stays an integer field, float stays a float field: InfluxDB rejects a change of type.
    return f"{value}i" if isinstance(value, int) else repr(float(value))


def line(measurement, tags, fields, when_ns):
    tag_text = "".join(f",{escape(k)}={escape(v)}" for k, v in sorted(tags.items()) if v not in (None, ""))
    field_text = ",".join(f"{escape(k)}={field(v)}" for k, v in fields.items())
    return f"{escape(measurement)}{tag_text} {field_text} {when_ns}"


def write(lines, what):
    if DRY_RUN:
        print("\n".join(lines), flush=True)
        return
    url = f"http://{ADDRESS}:{PORT}/write?" + urllib.parse.urlencode({"db": DATABASE, "precision": "ns"})
    request = urllib.request.Request(url, data="\n".join(lines).encode(), method="POST")
    token = base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
    request.add_header("Authorization", "Basic " + token)
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(request, timeout=15):
                log(f"{what} data written successfully")
                return
        except urllib.error.HTTPError as err:
            log(f"{what} write rejected: HTTP {err.code} {err.read(300).decode(errors='replace')}", "ERROR")
            if err.code < 500:
                return  # retrying the same request cannot succeed
        except OSError as err:
            log(f"{what} write failed (attempt {attempt}): {err}", "ERROR")
        time.sleep(5 * attempt)


# ---- Ping ----

def ping_once(target):
    """Return the round trip in ms, or None. One 128-byte echo with a 1 s timeout."""
    try:
        result = subprocess.run(["ping", "-n", "-c", "1", "-W", "1", "-s", "128", target],
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired) as err:
        log(f"ping {target}: {err}", "ERROR")
        return None
    match = re.search(r"time=([\d.]+) ?ms", result.stdout)
    if result.returncode == 0 and match:
        return float(match.group(1))
    log(f"ping {target} failed: {result.stderr.strip()}", "DEBUG")
    return None


def ping_round():
    now = time.time_ns()
    lines = []
    for target in PING_TARGETS:
        rtt = ping_once(target)
        lines.append(line("pings", {"target": target},
                          {"success": int(rtt is not None), "rtt": float(rtt or 0)}, now))
    write(lines, "Ping")


# ---- Ookla CLI ----
# Its licence does not allow redistribution, so the image ships without it and
# each container downloads it from Ookla, checked against a fixed checksum.

OOKLA_URL = "https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-linux-x86_64.tgz"
OOKLA_SHA256 = "5690596c54ff9bed63fa3732f818a05dbc2db19ad36ed68f21ca5f64d5cfeeb7"
OOKLA_PATH = os.path.join(os.path.expanduser("~"), "speedtest")


def find_cli():
    """Return the speedtest program, downloading it first if needed, or None."""
    found = shutil.which("speedtest")
    if found:
        return found
    if os.path.exists(OOKLA_PATH):
        return OOKLA_PATH
    log("Downloading the Ookla speedtest CLI")
    try:
        with urllib.request.urlopen(OOKLA_URL, timeout=60) as response:
            archive = response.read()
        if hashlib.sha256(archive).hexdigest() != OOKLA_SHA256:
            log("Speedtest CLI download does not match its checksum; not using it", "ERROR")
            return None
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            program = tar.extractfile("speedtest").read()
        with open(OOKLA_PATH + ".part", "wb") as handle:
            handle.write(program)
        os.chmod(OOKLA_PATH + ".part", 0o755)
        os.replace(OOKLA_PATH + ".part", OOKLA_PATH)
    except (OSError, KeyError, tarfile.TarError) as err:
        log(f"Could not download the speedtest CLI (will retry next run): {err}", "ERROR")
        return None
    return OOKLA_PATH


# ---- Speed test ----

def select_tags(data):
    server, interface, result = data["server"], data["interface"], data["result"]
    available = {
        "isp": data["isp"],
        "interface": interface["name"],
        "internal_ip": interface["internalIp"],
        "interface_mac": interface["macAddr"],
        "vpn_enabled": bool(interface["isVpn"]),
        "external_ip": interface["externalIp"],
        "server_id": server["id"],
        "server_name": server["name"],
        "server_location": server["location"],
        "server_country": server["country"],
        "server_host": server["host"],
        "server_port": server["port"],
        "server_ip": server["ip"],
        "speedtest_id": result["id"],
        "speedtest_url": result["url"],
    }
    if "*" in TAGS:
        return available
    wanted = [t.strip() for t in TAGS.split(",") if t.strip()]
    return {name: available[name] for name in wanted if name in available}


def speed_lines(data):
    when = datetime.datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
    when_ns = int(when.timestamp()) * 1_000_000_000
    tags = select_tags(data)
    jitter = float(data["ping"].get("jitter", 0))
    latency = float(data["ping"].get("latency", 0))
    loss = int(data.get("packetLoss", 0))
    speed = {
        name: {
            "bandwidth": float(data[name].get("bandwidth", 0) / BYTES_PER_MBIT),
            "bytes": int(data[name].get("bytes", 0)),
            "elapsed": int(data[name].get("elapsed", 0)),
        }
        for name in ("download", "upload")
    }
    down, up = speed["download"], speed["upload"]
    measurements = {
        "ping": {"jitter": jitter, "latency": latency},
        "download": down,
        "upload": up,
        "packetLoss": {"packetLoss": loss},
        "speeds": {
            "jitter": jitter, "latency": latency, "packetLoss": loss,
            "bandwidth_down": down["bandwidth"], "bytes_down": down["bytes"], "elapsed_down": down["elapsed"],
            "bandwidth_up": up["bandwidth"], "bytes_up": up["bytes"], "elapsed_up": up["elapsed"],
        },
    }
    return [line(name, tags, fields, when_ns) for name, fields in measurements.items()]


def speed_test():
    cli = find_cli()
    if not cli:
        return
    command = [cli, "--accept-license", "--accept-gdpr", "-f", "json"]
    if SERVER_ID:
        command.append(f"--server-id={SERVER_ID}")
    log(f"Running speed test ({'server ' + SERVER_ID if SERVER_ID else 'automatic server choice'})")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as err:
        log(f"Speed test failed: {err}", "ERROR")
        return
    if result.returncode != 0:
        log(f"Speed test failed: {(result.stderr or result.stdout).strip()[-500:]}", "ERROR")
        return
    try:
        data = json.loads(result.stdout)
        lines = speed_lines(data)
    except (ValueError, KeyError, TypeError) as err:
        log(f"Could not read the speed test result: {err!r}", "ERROR")
        return
    log(f"Speed test: down {data['download']['bandwidth'] / BYTES_PER_MBIT:.1f} Mbit/s, "
        f"up {data['upload']['bandwidth'] / BYTES_PER_MBIT:.1f} Mbit/s, "
        f"ping {data['ping']['latency']} ms, server {data['server']['name']}")
    write(lines, "Speedtest")


# ---- Schedule ----

def every(seconds, job):
    while True:
        started = time.monotonic()
        try:
            job()
        except Exception as err:  # keep the schedule alive whatever one run does
            log(f"{job.__name__} crashed: {err!r}", "ERROR")
        time.sleep(max(1.0, seconds - (time.monotonic() - started)))


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    log("SpeedFlux started")
    if PING_INTERVAL:
        threading.Thread(target=every, args=(PING_INTERVAL, ping_round), daemon=True).start()
    every(SPEEDTEST_INTERVAL * 60, speed_test)


if __name__ == "__main__":
    main()
