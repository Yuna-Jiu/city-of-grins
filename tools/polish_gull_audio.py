"""
Gently polish the 3 user-recorded outer-coast gull clips:
  - Always back up original recordings to work/gull_audio_backup/ before processing
  - Trim each 10-11s dense clip to a natural 4.8-5.6s breezy coastal flyby phrase
  - Apply gentle sky-distance high-shelf softening + smooth 1.0s fade-in & 1.5s fade-out
    (no abrupt hard cuts, no ear-piercing close-mic screech)
  - Normalize to a consistent gentle coastal RMS level and encode cleanly to MP3

Run via:
  "E:\\blender-5.3.0-windows-x64\\blender.exe" -b --factory-startup --python-exit-code 1 -P tools/polish_gull_audio.py
"""

import math
import os
import shutil
import subprocess
import wave
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AUDIO_DIR = os.path.join(ROOT, "godot", "assets", "audio")
BAK_DIR = os.path.join(ROOT, "work", "gull_audio_backup")
FFMPEG = r"C:\Users\优奈玖\.mimocode\bin\ffmpeg.exe"
SR = 44100
os.makedirs(BAK_DIR, exist_ok=True)

# Curated natural windows (start_s, duration_s) from each original gull recording
CLIPS = [
    ("gull_call_01.mp3", 0.45, 5.20),
    ("gull_call_02.mp3", 0.35, 5.60),
    ("gull_call_03.mp3", 0.25, 4.90),
]


def load_mono(path):
    p = subprocess.run(
        [FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def biquad(x, b0, b1, b2, a1, a2):
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(max(n + 1024, 4096))))
    freqs = np.fft.rfftfreq(nfft, d=1.0 / SR)
    w = 2.0 * math.pi * freqs / SR
    z1 = np.exp(-1j * w)
    H = (b0 + b1 * z1 + b2 * z1 * z1) / (1.0 + a1 * z1 + a2 * z1 * z1)
    return np.fft.irfft(np.fft.rfft(x, n=nfft) * H, n=nfft)[:n]


def lowpass(x, fc, q=0.707):
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    a = sw / (2.0 * q)
    a0 = 1.0 + a
    return biquad(x, ((1 - cw) / 2) / a0, (1 - cw) / a0, ((1 - cw) / 2) / a0, (-2 * cw) / a0, (1 - a) / a0)


def highpass(x, fc, q=0.707):
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    a = sw / (2.0 * q)
    a0 = 1.0 + a
    return biquad(x, ((1 + cw) / 2) / a0, -(1 + cw) / a0, ((1 + cw) / 2) / a0, (-2 * cw) / a0, (1 - a) / a0)


def process_clip(name, start_s, dur_s):
    live_path = os.path.join(AUDIO_DIR, name)
    bak_path = os.path.join(BAK_DIR, name)
    if not os.path.exists(bak_path):
        shutil.copy2(live_path, bak_path)
        print(f"[GULL] Backed up original -> {bak_path}")

    x = load_mono(bak_path)
    i0 = int(start_s * SR)
    i1 = min(len(x), i0 + int(dur_s * SR))
    seg = x[i0:i1].copy()

    # Soften harsh near-mic high frequencies so gulls feel high in the sunlit open air
    seg = highpass(seg, 320.0, 0.7)
    seg = lowpass(seg, 4400.0, 0.75)

    # Subtle open-bay air reflection (soft single distant bounce ~95ms & ~175ms)
    n = len(seg)
    air = np.zeros(n + int(0.30 * SR), dtype=np.float64)
    air[:n] += seg
    d1, d2 = int(0.095 * SR), int(0.175 * SR)
    soft_echo = lowpass(seg, 2400.0, 0.7)
    air[d1 : d1 + n] += soft_echo * 0.16
    air[d2 : d2 + n] += soft_echo * 0.08
    seg = air[:n]

    # Smooth cosine-shaped fade-in (1.0s) and fade-out (1.5s) -> zero abrupt cuts!
    fi = min(int(1.0 * SR), n // 3)
    fo = min(int(1.5 * SR), n // 2)
    seg[:fi] *= 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi)))
    seg[-fo:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo)))

    # Consistent gentle coastal level (target RMS ~ -19 dBFS, peak <= -3 dBFS)
    rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-9)
    seg *= 0.11 / rms
    peak = float(np.max(np.abs(seg)) + 1e-9)
    if peak > 0.72:
        seg *= 0.72 / peak

    tmp_wav = os.path.join(BAK_DIR, name.replace(".mp3", "_tmp.wav"))
    pcm = np.clip(seg * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(tmp_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", tmp_wav, "-codec:a", "libmp3lame", "-b:a", "192k", live_path],
        check=True,
    )
    os.remove(tmp_wav)
    print(f"[GULL] Polished {name}: {len(seg)/SR:.2f}s, rms={20*math.log10(np.sqrt(np.mean(seg**2))+1e-9):.1f}dB, peak={20*math.log10(np.max(np.abs(seg))+1e-9):.1f}dB")


def main():
    for name, start_s, dur_s in CLIPS:
        process_clip(name, start_s, dur_s)


if __name__ == "__main__":
    main()
