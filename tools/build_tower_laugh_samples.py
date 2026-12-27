"""
Generate 3 studio-grade vintage cassette + acoustic horn + 27m hollow stone tower
samples from the user's original recording without touching the live game asset.

Output directory: work/tower_audio_samples/
  - sample_A_authentic_tape.wav   (Original pitch/speed + vintage tape/horn + stone shaft + mechanical clicks)
  - sample_B_cool_mocking.wav     (Natural aged-motor 0.915x ~ -1.54 semitones, cooler mocking tone)
  - sample_C_tower_eruption.wav   (0.935x ~ -1.16 st, restrained close start -> huge roaring tower echo on outburst)

Run via:
  "E:\\blender-5.3.0-windows-x64\\blender.exe" -b --factory-startup --python-exit-code 1 -P tools/build_tower_laugh_samples.py
"""

import math
import os
import subprocess
import wave
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_WAV = os.path.join(ROOT, "godot", "assets", "audio", "tower_tape_laugh.wav")
OUT_DIR = os.path.join(ROOT, "work", "tower_audio_samples")
FFMPEG = r"C:\Users\优奈玖\.mimocode\bin\ffmpeg.exe"
SR = 48000
os.makedirs(OUT_DIR, exist_ok=True)


def load_mono_f32(path, sr=SR):
    p = subprocess.run(
        [FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def save_stereo_wav16(path, stereo, sr=SR):
    """stereo: shape (N, 2) float in [-1, 1]."""
    peak = float(np.max(np.abs(stereo))) + 1e-9
    if peak > 0.94:
        stereo = stereo * (0.94 / peak)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"[AUDIO] wrote {path} ({len(stereo)/sr:.2f}s, peak={np.max(np.abs(stereo)):.3f})")


def biquad_filter(x, b0, b1, b2, a1, a2):
    """Exact FFT frequency-domain application of a stable biquad (fast, zero-loop in Python)."""
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(max(n + 2048, 4096))))
    freqs = np.fft.rfftfreq(nfft, d=1.0 / SR)
    w = 2.0 * math.pi * freqs / SR
    z1 = np.exp(-1j * w)
    z2 = z1 * z1
    H = (b0 + b1 * z1 + b2 * z2) / (1.0 + a1 * z1 + a2 * z2)
    X = np.fft.rfft(x, n=nfft)
    return np.fft.irfft(X * H, n=nfft)[:n]


def eq_highpass(x, fc, q=0.707):
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    alpha = sw / (2.0 * q)
    a0 = 1.0 + alpha
    return biquad_filter(x, ((1 + cw) / 2) / a0, -(1 + cw) / a0, ((1 + cw) / 2) / a0, (-2 * cw) / a0, (1 - alpha) / a0)


def eq_lowpass(x, fc, q=0.707):
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    alpha = sw / (2.0 * q)
    a0 = 1.0 + alpha
    return biquad_filter(x, ((1 - cw) / 2) / a0, (1 - cw) / a0, ((1 - cw) / 2) / a0, (-2 * cw) / a0, (1 - alpha) / a0)


def eq_peak(x, fc, gain_db, q=1.4):
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    alpha = sw / (2.0 * q)
    a0 = 1.0 + alpha / A
    return biquad_filter(
        x,
        (1.0 + alpha * A) / a0,
        (-2.0 * cw) / a0,
        (1.0 - alpha * A) / a0,
        (-2.0 * cw) / a0,
        (1.0 - alpha / A) / a0,
    )


def eq_bandpass(x, fc, q=1.5):
    w0 = 2.0 * math.pi * fc / SR
    cw, sw = math.cos(w0), math.sin(w0)
    alpha = sw / (2.0 * q)
    a0 = 1.0 + alpha
    return biquad_filter(x, alpha / a0, 0.0, -alpha / a0, (-2.0 * cw) / a0, (1.0 - alpha) / a0)


def resample_with_wow_flutter(x, speed=1.0, wow_depth=0.0032, flutter_depth=0.0009, seed=101):
    """Natural analog tape speed scaling + slow motor wow & capstan flutter (zero metallic artifacts)."""
    rng = np.random.default_rng(seed)
    n_out = int(len(x) / speed)
    t = np.arange(n_out, dtype=np.float64) / SR
    # Instantaneous playback speed variation
    drift = (
        wow_depth * np.sin(2.0 * math.pi * 0.62 * t + 0.4)
        + wow_depth * 0.45 * np.sin(2.0 * math.pi * 1.17 * t + 1.9)
        + flutter_depth * np.sin(2.0 * math.pi * 6.4 * t + 0.7)
        + flutter_depth * 0.5 * np.sin(2.0 * math.pi * 11.3 * t + 2.3)
    )
    inst_rate = speed * (1.0 + drift)
    pos = np.cumsum(inst_rate)
    pos = np.clip(pos, 0.0, len(x) - 2.0001)
    idx = pos.astype(np.int64)
    frac = pos - idx
    # Catmull-Rom / cubic Hermite interpolation for pristine audio fidelity
    i0 = np.clip(idx - 1, 0, len(x) - 1)
    i1 = idx
    i2 = np.clip(idx + 1, 0, len(x) - 1)
    i3 = np.clip(idx + 2, 0, len(x) - 1)
    y0, y1, y2, y3 = x[i0], x[i1], x[i2], x[i3]
    c0 = y1
    c1 = 0.5 * (y2 - y0)
    c2 = y0 - 2.5 * y1 + 2.0 * y2 - 0.5 * y3
    c3 = 0.5 * (y3 - y0) + 1.5 * (y1 - y2)
    return ((c3 * frac + c2) * frac + c1) * frac + c0


def make_mech_click(kind="press", seed=7):
    """Synthesize physically plausible vintage piano-key cassette deck clicks."""
    rng = np.random.default_rng(seed)
    dur = 0.22 if kind == "press" else 0.18
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)

    def add_hit(t0, amp, f_hi, q_hi, tau_hi, f_lo, tau_lo):
        i0 = int(t0 * SR)
        m = n - i0
        if m <= 0:
            return
        lt = np.arange(m, dtype=np.float64) / SR
        burst = rng.normal(0.0, 1.0, m) * np.exp(-lt / tau_hi)
        hi = eq_bandpass(burst, f_hi, q_hi)
        hi /= np.max(np.abs(hi)) + 1e-9
        # Damped wooden-cabinet / steel-chassis body thump
        lo = np.sin(2.0 * math.pi * f_lo * lt * np.exp(-lt * 6.0)) * np.exp(-lt / tau_lo)
        out[i0:] += amp * (0.72 * hi + 0.42 * lo)

    if kind == "press":
        # Initial key depression + latch engagement clunk
        add_hit(0.015, 0.34, 2100.0, 1.8, 0.008, 175.0, 0.024)
        add_hit(0.072, 0.52, 1350.0, 1.6, 0.013, 128.0, 0.036)
        # Subtle pinch-roller snap
        add_hit(0.118, 0.22, 3100.0, 2.2, 0.006, 240.0, 0.016)
    else:
        # Auto-stop spring release clack (snappier metallic rebound)
        add_hit(0.010, 0.56, 1750.0, 1.9, 0.011, 145.0, 0.030)
        add_hit(0.052, 0.28, 2900.0, 2.4, 0.007, 290.0, 0.015)

    return out


def make_tape_bed(n_samples, motor_spinup_s=0.38, hiss_level=0.0115, seed=303):
    """Warm analog cassette hiss + subtle DC motor spin-up hum + tiny magnetic dust crackles."""
    rng = np.random.default_rng(seed)
    t = np.arange(n_samples, dtype=np.float64) / SR
    white = rng.normal(0.0, 1.0, n_samples)
    # Shape white noise into realistic ferric-oxide cassette tape hiss (warm roll-off above 5.5kHz)
    hiss = eq_lowpass(eq_highpass(white, 280.0, 0.7), 5600.0, 0.8)
    hiss = eq_peak(hiss, 2400.0, 3.0, 1.0)
    hiss /= np.sqrt(np.mean(hiss ** 2)) + 1e-9
    hiss *= hiss_level

    # Subtle 50Hz/100Hz + motor whir spin-up (sweeps 62Hz -> 114Hz in first 0.38s)
    f_motor = 62.0 + 52.0 * (1.0 - np.exp(-t / (motor_spinup_s * 0.42)))
    phase = 2.0 * math.pi * np.cumsum(f_motor) / SR
    motor = (0.65 * np.sin(phase) + 0.30 * np.sin(2.0 * phase) + 0.12 * np.sin(3.0 * phase))
    # Fade motor down gently after spin-up so it stays subliminal
    motor_env = 0.0055 * (0.35 + 0.65 * np.exp(-t / 0.55))
    hum = 0.0022 * np.sin(2.0 * math.pi * 50.0 * t) + 0.0012 * np.sin(2.0 * math.pi * 100.0 * t)

    # Very sparse, subtle aged-tape micro-crackles
    crackles = np.zeros(n_samples, dtype=np.float64)
    n_pops = max(4, int(n_samples / SR * 1.4))
    for _ in range(n_pops):
        idx = int(rng.integers(int(0.05 * SR), max(int(0.06 * SR) + 1, n_samples - 200)))
        amp = rng.uniform(0.015, 0.045) * rng.choice([-1.0, 1.0])
        plen = int(rng.integers(12, 42))
        lt = np.arange(plen, dtype=np.float64) / SR
        crackles[idx : idx + plen] += amp * rng.normal(0.0, 1.0, plen) * np.exp(-lt / 0.0005)
    crackles = eq_highpass(crackles, 900.0, 0.7)

    # Smooth fade-in after play click
    fade = np.clip(t / 0.08, 0.0, 1.0)
    return (hiss + motor * motor_env + hum + crackles) * fade


def vintage_horn_chain(voice, drive=2.3, warmth_boost=0.0):
    """Vintage cassette saturation + upward-aimed brass acoustic horn frequency shaping."""
    # Gentle pre-compression / leveling so quiet 'chi' & chuckles stay crisp before horn
    rms = np.sqrt(np.mean(voice ** 2)) + 1e-9
    x = voice / (rms * 5.2)

    # Soft analog magnetic tape saturation (asymmetric slight 2nd-harmonic warmth)
    x = np.tanh(drive * (x + 0.035 * (x ** 2))) / math.tanh(drive)

    # Acoustic brass horn & aged cassette frequency curve:
    # Roll off modern sub-bass & bright condenser sibilance; focus resonant horn midrange
    x = eq_highpass(x, 185.0, 0.85)
    x = eq_lowpass(x, 4300.0, 0.90)
    x = eq_peak(x, 920.0, 4.0, 1.5)     # Classic brass horn throat resonance
    x = eq_peak(x, 2050.0, 3.0, 1.7)    # Articulation & biting sarcasm presence
    x = eq_peak(x, 3300.0, -2.5, 1.6)   # Tame harshness / bright teen-like sheen
    if warmth_boost != 0.0:
        x = eq_peak(x, 420.0, warmth_boost, 1.2)

    # Second subtle horn-speaker soft clip
    x = np.tanh(1.35 * x) / math.tanh(1.35)
    return x


def make_stone_shaft_ir(dur_s=3.4, rt60=2.35, seed=909):
    """Physically motivated stereo IR for the 27m-tall octagonal limestone hollow tower shaft."""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    ir = np.zeros((n, 2), dtype=np.float64)

    # 1. Early octagonal stone wall reflections (apothem 8.4m -> 16.8m round-trip ~ 49ms,
    #    diagonal corner bounce ~ 55ms, upward 24m vault bounce ~ 142ms, second vertical bounce ~ 280ms)
    early_taps = [
        (0.038, 0.30, 0.24),
        (0.049, 0.42, 0.46),
        (0.056, 0.34, 0.28),
        (0.074, 0.28, 0.35),
        (0.098, 0.24, 0.20),
        (0.138, 0.32, 0.30),  # 24m vault ceiling return!
        (0.165, 0.22, 0.26),
        (0.215, 0.18, 0.16),
        (0.278, 0.16, 0.19),  # Second vertical shaft return
    ]
    for delay_s, gl, gr in early_taps:
        idx = int(delay_s * SR)
        if idx < n - 8:
            # Slight smeared reflection (limestone roughness)
            ir[idx, 0] += gl
            ir[idx + 2, 0] -= gl * 0.22
            ir[idx + 1, 1] += gr
            ir[idx + 3, 1] -= gr * 0.22

    # 2. Dense reverberant stone-chamber tail with realistic limestone high-frequency damping
    # Build two frequency bands: warm stone body (longer decay) + crisp upper air (faster decay)
    decay_lo = np.exp(-6.9078 * t / rt60)
    decay_hi = np.exp(-6.9078 * t / (rt60 * 0.48))
    onset = np.clip((t - 0.030) / 0.045, 0.0, 1.0)
    for ch in range(2):
        noise = rng.normal(0.0, 1.0, n)
        body = eq_lowpass(eq_highpass(noise, 140.0, 0.7), 1650.0, 0.8) * decay_lo
        air = eq_lowpass(eq_highpass(noise, 1500.0, 0.7), 4400.0, 0.8) * decay_hi
        tail = (0.85 * body + 0.42 * air) * onset
        ir[:, ch] += tail * 0.085

    # Normalize IR energy cleanly so wet mix levels are predictable
    energy = np.sqrt(np.mean(np.sum(ir ** 2, axis=0))) + 1e-9
    ir /= energy * 0.85
    return ir


def fft_convolve_stereo(mono_signal, ir_stereo):
    n_out = len(mono_signal) + len(ir_stereo) - 1
    nfft = 1 << int(math.ceil(math.log2(n_out)))
    X = np.fft.rfft(mono_signal, n=nfft)
    out = np.zeros((n_out, 2), dtype=np.float64)
    for ch in range(2):
        H = np.fft.rfft(ir_stereo[:, ch], n=nfft)
        out[:, ch] = np.fft.irfft(X * H, n=nfft)[:n_out]
    return out


def render_variant(src, out_name, speed, wow, drive, warmth_db, wet_curve_mode="steady"):
    # 1. Resample voice with natural analog motor speed & wow/flutter
    voice = resample_with_wow_flutter(src, speed=speed, wow_depth=wow, flutter_depth=wow * 0.28, seed=101)

    # 2. Trim excessive trailing silence after the laugh finishes (keep ~0.25s natural tail)
    # Original laugh ends around 6.75s -> scaled by 1/speed
    voice_end = min(len(voice), int((6.82 / speed) * SR))
    voice = voice[:voice_end]

    # 3. Vintage cassette + brass acoustic horn chain
    if wet_curve_mode == "eruption":
        # Push drive & slight level lift dynamically when the burst of loud laughter hits (~4.15s / speed)
        t_v = np.arange(len(voice), dtype=np.float64) / SR
        split_t = 4.15 / speed
        # Smooth ramp from 0.0 to 1.0 across [split_t - 0.35, split_t + 0.35]
        burst_mask = 0.5 * (1.0 + np.tanh((t_v - split_t) / 0.28))
        # Subtle dynamic shaping: quiet 'chi' & snicker slightly tighter, outburst blooms fuller
        gain_env = 0.80 + 0.42 * burst_mask
        horn_voice = vintage_horn_chain(voice * gain_env, drive=drive, warmth_boost=warmth_db)
    else:
        horn_voice = vintage_horn_chain(voice, drive=drive, warmth_boost=warmth_db)

    # 4. Assemble full tape playback timeline:
    #    [0.00..0.52s] Press click + motor spinup & hiss anticipation
    #    [0.52..0.52+dur] Horn voice on running tape
    #    [after voice..+1.15s] Empty running tape hiss while tower echo decays
    #    [stop click] Mechanical auto-stop clack -> dead silence except final click echo
    lead_in = int(0.52 * SR)
    tail_run = int(1.15 * SR)
    stop_sample = lead_in + len(horn_voice) + tail_run
    total_tape = stop_sample + int(0.25 * SR)

    tape_mono = np.zeros(total_tape, dtype=np.float64)
    # Tape bed runs continuously from 0.07s (press lock) until stop_sample (auto-stop clack!)
    bed_start = int(0.07 * SR)
    bed_len = stop_sample - bed_start
    tape_bed = make_tape_bed(bed_len, motor_spinup_s=0.38, hiss_level=0.011, seed=303)
    # Subtle drop-off on tape stop
    tape_bed[-int(0.012 * SR) :] *= np.linspace(1.0, 0.0, int(0.012 * SR))
    tape_mono[bed_start:stop_sample] += tape_bed

    # Insert horn voice
    tape_mono[lead_in : lead_in + len(horn_voice)] += horn_voice * 0.72

    # 5. Send running horn output into the 27m octagonal limestone shaft IR
    ir = make_stone_shaft_ir(dur_s=3.4, rt60=2.55 if wet_curve_mode == "eruption" else 2.25, seed=909)

    if wet_curve_mode == "eruption":
        # Dynamic reverb send: restrained intimate echo on early 'chi'/chuckles -> massive hollow-tower boom on loud laugh!
        t_all = np.arange(len(tape_mono), dtype=np.float64) / SR
        burst_t = 0.52 + (4.15 / speed)
        send_env = 0.36 + 0.88 * 0.5 * (1.0 + np.tanh((t_all - burst_t) / 0.25))
        wet_signal = fft_convolve_stereo(tape_mono * send_env, ir)
        wet_gain = 0.44
        dry_gain = 0.84
    else:
        wet_signal = fft_convolve_stereo(tape_mono, ir)
        wet_gain = 0.36
        dry_gain = 0.86

    # Combine dry (centered close horn) + wide stone-shaft stereo reflection
    n_final = stop_sample + int(1.45 * SR)  # Let tower echo linger gently past the stop clack
    stereo = np.zeros((n_final, 2), dtype=np.float64)
    stereo[: len(tape_mono), 0] += tape_mono * dry_gain
    stereo[: len(tape_mono), 1] += tape_mono * dry_gain
    w_len = min(n_final, len(wet_signal))
    stereo[:w_len] += wet_signal[:w_len] * wet_gain

    # 6. Add crisp close mechanical deck clicks (mostly dry + tiny shaft room splash)
    press_click = make_mech_click("press", seed=11)
    stop_click = make_mech_click("stop", seed=29)
    click_ir = make_stone_shaft_ir(dur_s=1.2, rt60=1.2, seed=404)
    press_wet = fft_convolve_stereo(press_click, click_ir) * 0.14
    stop_wet = fft_convolve_stereo(stop_click, click_ir) * 0.16

    stereo[: len(press_click), 0] += press_click * 0.62
    stereo[: len(press_click), 1] += press_click * 0.62
    pl = min(n_final, len(press_wet))
    stereo[:pl] += press_wet[:pl]

    s_end = min(n_final, stop_sample + len(stop_click))
    stereo[stop_sample:s_end, 0] += stop_click[: s_end - stop_sample] * 0.65
    stereo[stop_sample:s_end, 1] += stop_click[: s_end - stop_sample] * 0.65
    sw_end = min(n_final, stop_sample + len(stop_wet))
    stereo[stop_sample:sw_end] += stop_wet[: sw_end - stop_sample]

    # Gentle fade-out on final 0.25s so zero DC click at file end
    fade_n = int(0.25 * SR)
    stereo[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]

    # Normalize to comfortable -1.5 dBFS peak (~0.84)
    peak = float(np.max(np.abs(stereo))) + 1e-9
    stereo = stereo * (0.84 / peak)

    save_stereo_wav16(os.path.join(OUT_DIR, out_name), stereo, sr=SR)


def main():
    src = load_mono_f32(SRC_WAV, SR)
    print(f"[AUDIO] Loaded source: {len(src)/SR:.3f}s")

    # Sample A: Authentic pitch (1.00x), true vintage tape + brass horn + 27m stone shaft
    render_variant(
        src,
        "sample_A_authentic_tape.wav",
        speed=1.00,
        wow=0.0032,
        drive=2.2,
        warmth_db=1.5,
        wet_curve_mode="steady",
    )

    # Sample B: Aged slow motor (0.915x ~ -1.54 semitones), cooler mocking presence
    render_variant(
        src,
        "sample_B_cool_mocking.wav",
        speed=0.915,
        wow=0.0040,
        drive=2.45,
        warmth_db=2.2,
        wet_curve_mode="steady",
    )

    # Sample C: Restrained close 'chi' & snicker -> roaring stone-shaft eruption on outburst (0.935x ~ -1.16 st)
    render_variant(
        src,
        "sample_C_tower_eruption.wav",
        speed=0.935,
        wow=0.0038,
        drive=2.7,
        warmth_db=2.0,
        wet_curve_mode="eruption",
    )


if __name__ == "__main__":
    main()
