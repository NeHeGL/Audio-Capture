"""Linux: the "monitor" of a playback device, through PulseAudio or PipeWire.

Uses the pactl, parec and pacat tools (package pulseaudio-utils), which work with both.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass

import numpy as np

SOURCE_NOTE = "Records what you hear (the output monitor — not the microphone)."
DEVICE_HINT = "Use the device that matches your active playback output."
NO_DEVICE = ("No playback device to record from.\n\nThe sound tools are needed: "
             "sudo apt install pulseaudio-utils   (Fedora: sudo dnf install pulseaudio-utils)")

RATE, CHANNELS = 48000, 2


@dataclass
class LoopbackDevice:
    index: int
    name: str
    source: str  # the name PulseAudio knows it by


def _environment() -> dict[str, str]:
    """The system's own libraries, not the ones packed into the built program."""
    env = dict(os.environ, LC_ALL="C.UTF-8")
    original = env.pop("LD_LIBRARY_PATH_ORIG", None)
    env.pop("LD_LIBRARY_PATH", None)
    if original:
        env["LD_LIBRARY_PATH"] = original
    return env


def _pactl(*args: str) -> str:
    if not shutil.which("pactl"):
        return ""
    try:
        done = subprocess.run(["pactl", *args], capture_output=True, text=True, timeout=10, env=_environment())
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout if done.returncode == 0 else ""


def list_loopback_devices() -> list[LoopbackDevice]:
    devices: list[LoopbackDevice] = []
    source = ""
    for line in _pactl("list", "sources").splitlines():
        key, _, value = line.strip().partition(": ")
        if key == "Name":
            source = value
        elif key == "Description" and source.endswith(".monitor"):
            devices.append(LoopbackDevice(len(devices), value, source))
    return devices


def default_loopback_device_index() -> int | None:
    devices = list_loopback_devices()
    sink = _pactl("get-default-sink").strip()
    for device in devices:
        if device.source == sink + ".monitor":
            return device.index
    return devices[0].index if devices else None


def _tool(command: list[str], **pipes) -> subprocess.Popen:
    if not shutil.which(command[0]):
        raise RuntimeError(NO_DEVICE)
    return subprocess.Popen(command, env=_environment(), **pipes)


def _format(rate: int, channels: int) -> list[str]:
    return ["--raw", "--format=float32le", f"--rate={rate}", f"--channels={channels}", "--latency-msec=100"]


class Source:
    def __init__(self, device_index: int, block_duration_sec: float) -> None:
        self.sample_rate, self.channels = RATE, CHANNELS
        source = list_loopback_devices()[device_index].source
        self._block = int(RATE * block_duration_sec) * CHANNELS * 4
        self._process = _tool(["parec", f"--device={source}", *_format(RATE, CHANNELS)],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def read(self) -> np.ndarray | None:
        data = self._process.stdout.read(self._block)
        frame = CHANNELS * 4
        data = data[: len(data) // frame * frame]
        if not data:
            return None
        return np.frombuffer(data, dtype=np.float32).reshape(-1, CHANNELS)

    def interrupt(self) -> None:
        self._process.terminate()  # ends a read that is waiting for sound

    def close(self) -> None:
        self._process.terminate()
        try:
            self._process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self._process.kill()


class Output:
    def __init__(self, sample_rate: int, channels: int) -> None:
        self._process = _tool(["pacat", "--playback", *_format(sample_rate, channels)],
                              stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def write(self, frames: np.ndarray) -> None:
        self._process.stdin.write(frames.tobytes())

    def close(self, abort: bool = False) -> None:
        if abort:
            self._process.kill()
        try:
            self._process.stdin.close()
            self._process.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            self._process.kill()
