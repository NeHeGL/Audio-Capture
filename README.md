# Audio Capture (Speaker Loopback)

![Audio Capture](app_image.jpg)

**2026 Jeff Molofee (NeHe)**

Records what your PC is actually playing through speakers or headphones — **not** what a microphone hears in the room.

## Why?

Recording “system audio” the usual way means pointing a mic at your speakers or enabling fragile workarounds like **Stereo Mix**. You pick up room noise, keyboard clicks, fan hum, and uneven levels.

This app uses Windows **WASAPI loopback**: a capture stream taken from your **playback device** (the same path Windows uses for output). You get a clean digital copy of browser tabs, games, calls, and music — with no microphone in the chain and no background sounds from your environment.

## Features

- **Speaker loopback capture** via [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) (WASAPI loopback devices)
- Live level meter while recording
- **Trim** start/end on an interactive timeline, then **preview** the selection (Space = play/stop)
- **Gain** adjustment (−6 to +24 dB) with peak readout
- Export trimmed audio: **WAV**, **OGG**, **OGA**, **FLAC**, **MP3**, **AIFF**, **AU** (via libsndfile / soundfile)

## What's New

### v1.0.1

- **Added:** custom app icon (speaker loopback motif) for the window, taskbar, and release `.exe`.
- **Fixed:** window icon loading on Windows when running from source (CustomTkinter + AppUserModel ID).

### v1.0.0

- First public release.

## Requirements

- **Windows 10/11** (WASAPI loopback is Windows-specific)
- Python **3.11+** if building from source

## Usage

1. Pick the **loopback** device that matches your active playback output (names often include “loopback” or mirror your speakers/headphones).
2. Click **Record**, play audio on the PC, then **Stop**.
3. Drag the trim handles, preview with **Play** (or Space).
4. Choose a format and click **Export…**.

## Run from source

```powershell
cd Audio-Capture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

## Building from source

Run **`build_windows.bat`** (double-click it, or run it from a command prompt in this folder). It needs Python 3.13 or newer on the PATH; it sets up a local `.venv`, installs the requirements and PyInstaller, and builds `dist\AudioCapture.exe`.

Releases are made the same way: the GitHub **Release** workflow (`.github/workflows/release.yml`, run from the Actions tab with a version such as `v1.2.3`) runs `build_windows.bat`, then publishes `Audio-Capture-vX.Y.Z-windows-x64.zip` holding the program, `README.md`, `LICENSE` and `app_image.jpg`.

## How loopback differs from a microphone

| Approach | What you capture | Typical problems |
|----------|------------------|------------------|
| Microphone | Airborne sound in the room | Background noise, bleed, uneven level |
| Stereo Mix (legacy) | Mixed desktop audio (driver-dependent) | Often missing, disabled, or low quality |
| **WASAPI loopback** (this app) | Digital stream from the playback device | Windows only; pick the correct loopback device |

## License

Licensed under the **GNU General Public License v3.0** (GPL-3.0). Free to use and change; if you share a modified version, you must share its source under the same license. See [LICENSE](LICENSE).

© 2026 Jeff Molofee

## Support

If you find this project useful, you can support my work on [Ko-fi](https://ko-fi.com/nehegl).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nehegl)
