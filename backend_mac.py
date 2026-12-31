"""macOS (untested): record from a loopback driver such as BlackHole.

macOS cannot record its own speaker output. A free virtual device (BlackHole) is
installed, sound is sent to it, and it is recorded like a microphone.
"""
from __future__ import annotations

import queue
from dataclasses import dataclass

import numpy as np
import sounddevice as sd

SOURCE_NOTE = "Records what you hear, through a loopback driver such as BlackHole."
DEVICE_HINT = "Send the Mac's sound output to the same device (a Multi-Output Device lets you hear it too)."
NO_DEVICE = ("No loopback device found.\n\nmacOS needs a free virtual audio driver for this. "
             "Install BlackHole (brew install blackhole-2ch), then press Refresh.")

LOOPBACK_NAMES = ("blackhole", "loopback", "soundflower")


@dataclass
class LoopbackDevice:
    index: int
    name: str
    default_sample_rate: float
    max_input_channels: int


def list_loopback_devices() -> list[LoopbackDevice]:
    return [
        LoopbackDevice(i, d["name"], float(d["default_samplerate"]), int(d["max_input_channels"]))
        for i, d in enumerate(sd.query_devices())
        if d["max_input_channels"] > 0 and any(n in d["name"].lower() for n in LOOPBACK_NAMES)
    ]


def default_loopback_device_index() -> int | None:
    devices = list_loopback_devices()
    return devices[0].index if devices else None


class Source:
    def __init__(self, device_index: int, block_duration_sec: float) -> None:
        info = sd.query_devices(device_index)
        self.sample_rate = int(info["default_samplerate"])
        self.channels = min(2, int(info["max_input_channels"]))
        self._blocks: queue.Queue = queue.Queue()
        self._stream = sd.InputStream(
            device=device_index, samplerate=self.sample_rate, channels=self.channels, dtype="float32",
            blocksize=int(self.sample_rate * block_duration_sec),
            callback=lambda data, *_: self._blocks.put(data.copy()))
        self._stream.start()

    def read(self) -> np.ndarray | None:
        return self._blocks.get()

    def interrupt(self) -> None:
        self._blocks.put(None)

    def close(self) -> None:
        self._stream.stop()
        self._stream.close()


class Output:
    def __init__(self, sample_rate: int, channels: int) -> None:
        self._stream = sd.OutputStream(samplerate=sample_rate, channels=channels, dtype="float32")
        self._stream.start()

    def write(self, frames: np.ndarray) -> None:
        self._stream.write(frames.reshape(-1, self._stream.channels))

    def close(self, abort: bool = False) -> None:
        if abort:
            self._stream.abort()
        else:
            self._stream.stop()
        self._stream.close()
