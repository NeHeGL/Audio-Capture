"""Windows: WASAPI loopback of a playback device, through PyAudioWPatch."""
from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pyaudiowpatch as pyaudio

SOURCE_NOTE = "Records what you hear (WASAPI loopback — not the microphone)."
DEVICE_HINT = "Use the loopback device that matches your active playback output."
NO_DEVICE = "No WASAPI loopback device found. Enable stereo mix or use default output."


@dataclass
class LoopbackDevice:
    index: int
    name: str
    default_sample_rate: float
    max_input_channels: int


def list_loopback_devices() -> list[LoopbackDevice]:
    pa = pyaudio.PyAudio()
    try:
        devices: list[LoopbackDevice] = []
        seen: set[int] = set()
        try:
            for info in pa.get_loopback_device_info_generator():
                idx = int(info["index"])
                if idx in seen:
                    continue
                seen.add(idx)
                devices.append(
                    LoopbackDevice(
                        index=idx,
                        name=info["name"],
                        default_sample_rate=float(info["defaultSampleRate"]),
                        max_input_channels=int(info["maxInputChannels"]),
                    )
                )
        except (OSError, AttributeError):
            pass
        if devices:
            return devices
        try:
            wasapi_info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
        except OSError:
            return []
        for i in range(pa.get_device_count()):
            info = pa.get_device_info_by_index(i)
            if info.get("hostApi") != wasapi_info["index"]:
                continue
            if info.get("maxInputChannels", 0) < 1:
                continue
            if "loopback" in info["name"].lower():
                devices.append(
                    LoopbackDevice(
                        index=i,
                        name=info["name"],
                        default_sample_rate=float(info["defaultSampleRate"]),
                        max_input_channels=int(info["maxInputChannels"]),
                    )
                )
        return devices
    finally:
        pa.terminate()


def default_loopback_device_index() -> int | None:
    pa = pyaudio.PyAudio()
    try:
        wasapi_info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
        default_speakers = pa.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
        for loopback in pa.get_loopback_device_info_generator():
            if default_speakers["name"] in loopback["name"]:
                return int(loopback["index"])
    except (OSError, ValueError, KeyError):
        pass
    finally:
        pa.terminate()
    devices = list_loopback_devices()
    return devices[0].index if devices else None


class Source:
    def __init__(self, device_index: int, block_duration_sec: float) -> None:
        self._interrupted = False
        self._pa = pyaudio.PyAudio()
        try:
            info = self._pa.get_device_info_by_index(device_index)
            self.sample_rate = int(info["defaultSampleRate"])
            self.channels = int(info["maxInputChannels"])
            if self.channels < 1:
                self.channels = 2
            self._frames = int(self.sample_rate * block_duration_sec)
            # int24/32 paths via float on some drivers are quieter; int16 loopback is full-scale on Windows.
            self._stream = self._pa.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self._frames,
            )
        except Exception:
            self._pa.terminate()
            raise

    def read(self) -> np.ndarray | None:
        try:
            # Windows delivers nothing while nothing is playing, so wait here where Stop can end it
            while self._stream.get_read_available() < self._frames:
                if self._interrupted:
                    return None
                time.sleep(0.01)
            data = self._stream.read(self._frames, exception_on_overflow=False)
        except OSError:
            return None
        arr = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        return arr.reshape(-1, self.channels)

    def interrupt(self) -> None:
        self._interrupted = True

    def close(self) -> None:
        try:
            self._stream.stop_stream()
            self._stream.close()
        except OSError:
            pass
        self._pa.terminate()


class Output:
    def __init__(self, sample_rate: int, channels: int) -> None:
        self._pa = pyaudio.PyAudio()
        try:
            self._stream = self._pa.open(format=pyaudio.paFloat32, channels=channels,
                                         rate=sample_rate, output=True)
        except Exception:
            self._pa.terminate()
            raise

    def write(self, frames: np.ndarray) -> None:
        self._stream.write(frames.tobytes())

    def close(self, abort: bool = False) -> None:
        try:
            self._stream.stop_stream()
            self._stream.close()
        except OSError:
            pass
        self._pa.terminate()
