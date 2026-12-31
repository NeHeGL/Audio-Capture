"""Play recorded audio through the default output device."""
from __future__ import annotations

import threading
from typing import Callable

import numpy as np
from capture import backend


class AudioPlayer:
    def __init__(self) -> None:
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._playing = False

    @property
    def is_playing(self) -> bool:
        return self._playing

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3.0)
            self._thread = None
        self._playing = False

    def play(
        self,
        samples: np.ndarray,
        sample_rate: int,
        start_sec: float,
        end_sec: float,
        on_progress: Callable[[float], None] | None = None,
        on_finished: Callable[[], None] | None = None,
    ) -> None:
        self.stop()
        if samples.size == 0 or end_sec <= start_sec:
            return
        start_i = max(0, int(start_sec * sample_rate))
        end_i = min(samples.shape[0], int(end_sec * sample_rate))
        if end_i <= start_i:
            return
        clip = np.ascontiguousarray(samples[start_i:end_i], dtype=np.float32)
        if clip.ndim == 1:
            clip = clip.reshape(-1, 1)
        channels = clip.shape[1]

        self._stop.clear()
        self._playing = True

        def _run() -> None:
            output = None
            try:
                output = backend.Output(sample_rate, channels)
                chunk_frames = 1024
                pos = 0
                if on_progress:
                    on_progress(start_sec)
                while pos < clip.shape[0] and not self._stop.is_set():
                    block = clip[pos : pos + chunk_frames]
                    output.write(block)
                    pos += block.shape[0]
                    if on_progress:
                        on_progress(start_sec + pos / sample_rate)
            except OSError:
                pass
            finally:
                if output:
                    output.close(abort=self._stop.is_set())
                self._playing = False
                if on_finished:
                    on_finished()

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()