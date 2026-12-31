# Audio Capture (Speaker Loopback)

## Easy setup (from the source code)

Download the source (**Code**, then **Download ZIP**) and unzip it. Then:

- **Windows:** double-click `setup.bat`.
- **Linux and macOS:** run `sh setup.sh`.

A small window offers **Start app**, **Build single program**, **Add shortcuts** and **Install / repair**. It installs what is needed, and asks before installing Python or other tools.

![Audio Capture](app_image.jpg)

**2026 Jeff Molofee (NeHe)**

Records what your PC is actually playing through speakers or headphones — **not** what a microphone hears in the room.

Runs on Windows, Linux and macOS. **Windows** is tested most. **Linux** is tested on Ubuntu. **macOS** is untested.

## Why?

Recording “system audio” the usual way means pointing a mic at your speakers or enabling fragile workarounds like **Stereo Mix**. You pick up room noise, keyboard clicks, fan hum, and uneven levels.

On Windows this app uses **WASAPI loopback**: a capture stream taken from your **playback device** (the same path Windows uses for output). You get a clean digital copy of browser tabs, games, calls, and music — with no microphone in the chain and no background sounds from your environment.

## Features

- **Speaker loopback capture**: WASAPI loopback on Windows (via [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch)), the output monitor of PulseAudio or PipeWire on Linux, a loopback driver on macOS
- Live level meter while recording
- **Trim** start/end on an interactive timeline, then **preview** the selection (Space = play/stop)
- **Gain** adjustment (−6 to +24 dB) with peak readout
- Export trimmed audio: **WAV**, **OGG**, **OGA**, **FLAC**, **MP3**, **AIFF**, **AU** (via libsndfile / soundfile)

## What's New

### v2.0.0

- **Added:** Linux and macOS builds.
- **Fixed:** Stop no longer takes five seconds when nothing is playing.

### v1.0.1

- **Added:** custom app icon (speaker loopback motif) for the window, taskbar, and release `.exe`.
- **Fixed:** window icon loading on Windows when running from source (CustomTkinter + AppUserModel ID).

### v1.0.0

- First public release.

## Requirements

- **Windows 10/11**, or
- **Linux** with PulseAudio or PipeWire and the `pulseaudio-utils` package (`build_linux.sh` installs it on Ubuntu and Debian), or
- **macOS** with [BlackHole](https://github.com/ExistentialAudio/BlackHole) (macOS cannot record its own speaker output; send the sound to BlackHole and record that)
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

### Linux and macOS

```sh
sh build_linux.sh    # builds dist/AudioCapture
sh build_mac.sh      # macOS, untested: needs Python with Tk
```

## How loopback differs from a microphone

| Approach | What you capture | Typical problems |
|----------|------------------|------------------|
| Microphone | Airborne sound in the room | Background noise, bleed, uneven level |
| Stereo Mix (legacy) | Mixed desktop audio (driver-dependent) | Often missing, disabled, or low quality |
| **WASAPI loopback** (this app) | Digital stream from the playback device | Pick the correct loopback device; macOS needs a driver |

## License

Licensed under the **GNU General Public License v3.0** (GPL-3.0). Free to use and change; if you share a modified version, you must share its source under the same license. See [LICENSE](LICENSE).

© 2026 Jeff Molofee

## Support

If you find this project useful, you can support my work on [Ko-fi](https://ko-fi.com/nehegl).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nehegl)
