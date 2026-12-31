#!/bin/sh
# build_mac.sh - builds Audio Capture as a program on macOS: dist/AudioCapture
# Needs Python 3.11+ with Tk (brew install python-tk@3.12) and, to record, BlackHole
# (brew install blackhole-2ch). Not tested: the author has no Mac.
# macOS builds the same way as Linux, so this runs that script: one set of build steps for both.
exec sh "$(dirname "$0")/build_linux.sh"
