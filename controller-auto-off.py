#!/usr/bin/env python3
# Controller Auto Power Off v2.1 | Developer: Heloisa Lima https://github.com/heloisatech

import argparse
import fcntl
import os
import re
import signal
import struct
import subprocess
import time
from pathlib import Path

IDLE_TIMEOUT = 180
DEADZONE = 4500
EVENT = struct.Struct("=IhBB")
BASE = Path(__file__).resolve().parent
MAC = re.compile(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}")


def log(message):
    print(time.strftime("%H:%M:%S"), message, flush=True)


class Controller:
    def __init__(self, path, mac):
        self.path, self.mac = path, mac
        self.fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        self.inode = os.fstat(self.fd).st_ino
        self.buttons, self.axes, self.neutral = {}, {}, {}
        self.last = self.report = time.monotonic()
        self.disconnected = False
        self.mapping = bytearray([255] * 64)
        try:
            fcntl.ioctl(self.fd, 0x80406A32, self.mapping, True)
        except OSError:
            pass

    def read(self):
        if self.path.stat().st_ino != self.inode:
            raise OSError("Joystick replaced")

        for _ in range(32):
            try:
                data = os.read(self.fd, EVENT.size * 64)
            except BlockingIOError:
                return
            if not data or len(data) % EVENT.size:
                raise OSError("Joystick removed")

            for _, value, kind, number in EVENT.iter_unpack(data):
                initial = kind & 0x80
                kind &= 0x7F
                if kind == 1:
                    self.buttons[number] = bool(value)
                    if not initial:
                        self.last = time.monotonic()
                elif kind == 2:
                    # Triggers may rest at the negative endpoint.
                    code = self.mapping[number] if number < 64 else 255
                    rest = value if initial and value < -28000 and code in (2, 5, 9, 10, 255) else 0
                    neutral = self.neutral.setdefault(number, rest)
                    previous = self.axes.get(number, neutral)
                    self.axes[number] = value
                    if not initial and abs(value - previous) >= DEADZONE:
                        self.last = time.monotonic()

    def active(self):
        return any(self.buttons.values()) or any(
            abs(value - self.neutral[index]) >= DEADZONE
            for index, value in self.axes.items()
        )


def disconnect(mac):
    log("[INFO] Disconnecting " + mac)
    try:
        result = subprocess.run(
            ["bluetoothctl", "disconnect", mac], stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, timeout=15
        )
        output = result.stdout.strip()
        success = result.returncode == 0 and "successful" in output.lower()
        log(("[OK] " if success else "[WARN] ") + (output or "No Bluetooth response"))
        return success
    except (OSError, subprocess.TimeoutExpired) as error:
        log("[WARN] " + str(error))
        return False


def monitor(timeout):
    pads, warned = {}, set()
    log("[INFO] Controller Auto Power Off v2.1 | Developer: Heloisa Lima https://github.com/heloisatech")
    log("[INFO] Idle timeout: %d seconds | Waiting for Bluetooth joysticks" % timeout)
    while True:
        for path, pad in list(pads.items()):
            try:
                pad.read()
            except OSError:
                os.close(pad.fd)
                del pads[path]
                log("[INFO] Removed: " + str(path))

        paths = set(Path("/dev/input").glob("js[0-9]*"))
        warned.intersection_update(paths)
        for path in paths - pads.keys():
            device = Path("/sys/class/input") / path.name / "device"
            try:
                if (device / "id/bustype").read_text().strip() != "0005":
                    continue
                mac = (device / "uniq").read_text().strip().upper()
                if not MAC.fullmatch(mac):
                    raise ValueError("Invalid Bluetooth MAC")
                name = (device / "name").read_text().strip()
                pads[path] = Controller(path, mac)
                log("[INFO] Detected: %s | %s | %s" % (name, mac, path))
            except (OSError, ValueError) as error:
                if path not in warned:
                    log("[WARN] %s: %s" % (path, error))
                    warned.add(path)

        now = time.monotonic()
        for mac in {pad.mac for pad in pads.values()}:
            group = [pad for pad in pads.values() if pad.mac == mac]
            if all(pad.disconnected for pad in group):
                continue
            active = any(pad.active() for pad in group)
            if active:
                for pad in group:
                    pad.last = now
            idle = int(now - max(pad.last for pad in group))
            if now - group[0].report >= min(30, max(5, timeout // 3)):
                log("[INFO] %s | Idle: %d/%d s%s" % (mac, idle, timeout, " | Input held" if active else ""))
                for pad in group:
                    pad.report = now
            if idle >= timeout:
                success = disconnect(mac)
                for pad in group:
                    pad.last = time.monotonic()
                    pad.disconnected = success
        time.sleep(1)


def stop(_signum, _frame):
    raise SystemExit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=int, default=IDLE_TIMEOUT)
    args = parser.parse_args()
    if args.timeout < 5:
        parser.error("Minimum timeout: 5 seconds")

    # One instance only; release the lock automatically on exit.
    with (BASE / "monitor.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log("[INFO] Monitor already running")
            return
        lock.seek(0)
        lock.truncate()
        lock.write(str(os.getpid()) + "\n")
        lock.flush()
        signal.signal(signal.SIGTERM, stop)
        try:
            monitor(args.timeout)
        except (KeyboardInterrupt, SystemExit):
            log("[INFO] Monitor stopped")


if __name__ == "__main__":
    main()
