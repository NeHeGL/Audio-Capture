"""Record what the computer is playing. The part that differs per system is in backend_*.py."""
from __future__ import annotations

import queue
import sys
import threading
from typing import Callable

import numpy as np

from audio_util import downmix_stereo

if sys.platform == "win32":
    import backend_windows as backend
elif sys.platform == "darwin":
    import backend_mac as backend
else:
    import backend_linux as backend

LoopbackDevice = backend.LoopbackDevice
list_loopback_devices = backend.list_loopback_devices
default_loopback_device_index = backend.default_loopback_device_index


class LoopbackRecorder:
    def __init__(
        self,
        device_index: int,
        on_level: Callable[[float], None] | None = None,
        block_duration_sec: float = 0.05,
    ) -> None:
        self._device_index = device_index
        self._on_level = on_level
        self._block_duration_sec = block_duration_sec
        self._source = None
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._chunks: queue.Queue[np.ndarray] = queue.Queue()
        self._frames_captured = 0
        self._sample_rate = 48000
        self._channels = 2
        self.error = ""

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    @property
    def channels(self) -> int:
        return self._channels

    @property
    def frames_captured(self) -> int:
        return self._frames_captured

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._frames_captured = 0
        while not self._chunks.empty():
            try:
                self._chunks.get_nowait()
            except queue.Empty:
                break
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop_and_join(self) -> np.ndarray:
        self._stop.set()
        source = self._source
        if source:
            source.interrupt()
        if self._thread:
            self._thread.join(timeout=5.0)
        parts: list[np.ndarray] = []
        while not self._chunks.empty():
            try:
                parts.append(self._chunks.get_nowait())
            except queue.Empty:
                break
        if not parts:
            return np.zeros((0, 2), dtype=np.float32)
        return np.concatenate(parts, axis=0)

    def _run(self) -> None:
        source = None
        try:
            source = backend.Source(self._device_index, self._block_duration_sec)
            self._source = source
            self._sample_rate = source.sample_rate
            self._channels = source.channels
            while not self._stop.is_set():
                arr = source.read()
                if arr is None:
                    break
                arr = downmix_stereo(arr)
                self._frames_captured += arr.shape[0]
                self._chunks.put(arr)
                if self._on_level:
                    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
                    self._on_level(peak)
        except Exception as e:  # shown by the window when recording stops
            self.error = str(e)
        finally:
            self._source = None
            if source:
                source.close()
