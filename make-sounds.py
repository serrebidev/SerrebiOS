#!/usr/bin/python3
"""Make the SerrebiOS sound packs, Bright and Warm. Run it after a change and commit the sounds.

Every sound is computed here, from nothing but sine waves. No recording is used.
"""
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

RATE = 48000
SOUNDS = Path(__file__).resolve().parent / "overlay/usr/share/sounds"
# How each pack sounds: overtones as (multiple of the note, loudness, seconds until it has faded to a third).
BRIGHT = ((1, 1, .55), (2, .35, .4), (3.01, .18, .22), (5.4, .07, .1))
WARM = ((1, 1, .4), (3.93, .3, .09), (.5, .25, .5), (9.2, .06, .03))
# Each sound: notes as (start in seconds, MIDI note, loudness). Things that arrive go up, things that leave go down.
BRIGHT_SOUNDS = {
    "desktop-login": ((0, 62, .7), (.16, 69, .7), (.32, 74, .8), (.52, 78, .9), (.52, 66, .5), (.8, 81, .7)),
    "desktop-logout": ((0, 81, .7), (.2, 76, .7), (.4, 71, .7), (.65, 62, .9), (.65, 66, .6)),
    "device-added": ((0, 69, .8), (.13, 76, .9)),
    "device-removed": ((0, 76, .8), (.13, 69, .9)),
    "dialog-information": ((0, 78, .8), (.02, 74, .5)),
    "dialog-warning": ((0, 74, .8), (.18, 74, .8)),
    "dialog-error": ((0, 65, .9), (.17, 59, .9)),
    "message-new-instant": ((0, 81, .7), (.09, 86, .7)),
}
WARM_SOUNDS = {
    "desktop-login": ((0, 48, .9), (.04, 55, .7), (.08, 60, .7), (.12, 64, .7), (.45, 67, .6), (.6, 72, .7)),
    "desktop-logout": ((0, 72, .6), (.17, 67, .6), (.34, 64, .7), (.55, 55, .8), (.59, 48, .9)),
    "device-added": ((0, 60, .9), (.11, 67, .9)),
    "device-removed": ((0, 67, .9), (.11, 60, .9)),
    "dialog-information": ((0, 72, .9),),
    "dialog-warning": ((0, 67, .9), (.15, 67, .9)),
    "dialog-error": ((0, 53, .9), (.13, 47, .9)),
    "message-new-instant": ((0, 72, .8), (.08, 79, .8)),
}


def render(notes, overtones):
    length = max(start for start, _, _ in notes) + 1.6
    sound = np.zeros((int(length * RATE), 2))
    for number, (start, note, loudness) in enumerate(notes):
        time = np.arange(len(sound) - int(start * RATE)) / RATE
        pitch = 440 * 2 ** ((note - 69) / 12)
        tone = sum(part * np.sin(2 * np.pi * pitch * multiple * time) * np.exp(-time / fade) for multiple, part, fade in overtones)
        tone *= loudness * np.minimum(time / .006, 1)  # Without a soft start it clicks.
        side = .5 + .12 * (-1) ** number  # Barely apart, so nothing is lost on one speaker.
        sound[int(start * RATE):] += tone[:, None] * (side, 1 - side)
    sound *= np.minimum(np.arange(len(sound), 0, -1) / (RATE * .3), 1)[:, None]
    loudest = np.sqrt(np.convolve((sound ** 2).sum(1), np.ones(4800) / 4800)).max()  # The loudest tenth of a second
    return sound * min(.2 / loudest, .7 / np.abs(sound).max())


def main():
    for name, title, sounds, overtones in (("serrebios-bright", "SerrebiOS Bright", BRIGHT_SOUNDS, BRIGHT),
                                           ("serrebios-warm", "SerrebiOS Warm", WARM_SOUNDS, WARM)):
        folder = SOUNDS / name / "stereo"
        folder.mkdir(parents=True, exist_ok=True)
        (SOUNDS / name / "index.theme").write_text(
            f"[Sound Theme]\nName={title}\nInherits=ocean,freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
        for event, notes in sounds.items():
            with tempfile.NamedTemporaryFile(suffix=".wav") as file:
                with wave.open(file.name, "wb") as out:
                    out.setparams((2, 2, RATE, 0, "NONE", ""))
                    out.writeframes((render(notes, overtones) * 32767).astype("<i2").tobytes())
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", file.name, "-c:a", "libvorbis", "-q:a", "6",
                                "-fflags", "+bitexact", "-flags:a", "+bitexact", str(folder / f"{event}.oga")], check=True)


if __name__ == "__main__":
    main()
