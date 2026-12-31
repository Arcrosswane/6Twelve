"""Synthesises the complete original sound library for 6TWELVE.

Every file in assets/sounds is generated here from noise and oscillators with
numpy (no third-party recordings, no licensing ambiguity). Run:
    .venv/Scripts/python.exe tools/generate_audio.py
"""

import os
import wave

import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sounds")
RNG = np.random.default_rng(612)


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def noise(n, rng=None):
    return (rng or RNG).normal(0.0, 1.0, n)


def lowpass(x, cutoff):
    """One-pole low-pass; cutoff in Hz."""
    a = np.exp(-2.0 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1.0 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lowpass_fast(x, cutoff):
    """FFT brickwall-ish low-pass (fast for long loops)."""
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    spec *= 1.0 / (1.0 + (freqs / cutoff) ** 4)
    return np.fft.irfft(spec, len(x))


def highpass_fast(x, cutoff):
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    spec *= (freqs / cutoff) ** 4 / (1.0 + (freqs / cutoff) ** 4)
    return np.fft.irfft(spec, len(x))


def bandpass(x, lo, hi):
    return highpass_fast(lowpass_fast(x, hi), lo)


def fade(x, attack=0.005, release=0.02):
    n = len(x)
    a = max(1, int(attack * SR))
    r = max(1, int(release * SR))
    y = x.copy()
    y[:a] *= np.linspace(0, 1, a)
    y[-r:] *= np.linspace(1, 0, r)
    return y


def loop_xfade(x, fade_s=0.6):
    """Make a noise bed seamlessly loopable by crossfading its tail into its head."""
    f = int(fade_s * SR)
    body = x[:-f].copy()
    ramp = np.linspace(0, 1, f)
    body[:f] = body[:f] * ramp + x[-f:] * (1.0 - ramp)
    return body


def save(name, x, peak=0.85):
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x)) or 1.0
    x = x / m * peak
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"  {name:28s} {len(x) / SR:5.2f}s")


def thump(dur, f0, f1, decay=28.0, click=0.0, noise_amt=0.3, noise_cut=900.0):
    t = t_axis(dur)
    freq = f1 + (f0 - f1) * np.exp(-t * decay * 0.55)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * decay)
    sig = np.sin(phase) * env + noise(len(t)) * noise_amt * np.exp(-t * decay * 2.4)
    sig = lowpass_fast(sig, noise_cut)
    if click > 0:
        c = noise(min(len(t), int(0.02 * SR))) * np.exp(-np.arange(min(len(t), int(0.02 * SR))) / (0.004 * SR))
        sig[:len(c)] += c * click
    return fade(sig, 0.002, 0.02)


# --------------------------------------------------------------------------
# Ambience loops
# --------------------------------------------------------------------------
def gen_ambience():
    # Forest night: soft moving wind + leaf hiss + a single distant owl-like call.
    dur = 16.0
    n = int(SR * dur)
    wind = lowpass_fast(noise(n), 240.0) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.08 * t_axis(dur)))
    leaves = bandpass(noise(n), 1600.0, 5200.0) * (0.35 + 0.3 * np.sin(2 * np.pi * 0.13 * t_axis(dur) + 1.2))
    bed = wind * 1.5 + leaves * 0.18
    save("forest_ambience.wav", loop_xfade(bed, 1.2), 0.55)

    wind_only = lowpass_fast(noise(int(SR * 10)), 320.0) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t_axis(10.0)))
    wind_only += bandpass(noise(len(wind_only)), 500.0, 1400.0) * 0.15
    save("wind_loop.wav", loop_xfade(wind_only, 1.0), 0.5)

    # Residential night: calmer wind, faint cricket ticks.
    dur = 14.0
    n = int(SR * dur)
    t = t_axis(dur)
    wind = lowpass_fast(noise(n), 200.0) * 1.2
    crickets = np.zeros(n)
    cr = np.random.default_rng(11)
    for _ in range(18):
        st = cr.uniform(0.2, dur - 0.8)
        f = cr.uniform(3600, 4600)
        for k in range(5):
            s = int((st + k * 0.055) * SR)
            seg_t = np.arange(int(0.035 * SR)) / SR
            crickets[s:s + len(seg_t)] += np.sin(2 * np.pi * f * seg_t) * np.exp(-seg_t * 90) * cr.uniform(0.15, 0.4)
    bed = wind + bandpass(noise(n), 700.0, 2200.0) * 0.05 + crickets * 0.12
    save("residential_ambience.wav", loop_xfade(bed, 1.2), 0.45)

    # House interior room tone: quiet low hum with tiny air hiss.
    dur = 8.0
    n = int(SR * dur)
    t = t_axis(dur)
    room = np.sin(2 * np.pi * 50.0 * t) * 0.25 + np.sin(2 * np.pi * 100.0 * t + 0.4) * 0.12
    air = lowpass_fast(noise(n), 420.0) * 0.8 + bandpass(noise(n), 900.0, 2400.0) * 0.05
    # make exactly periodic by trimming to integer cycles for the tonal part
    save("house_ambience.wav", loop_xfade(room * 0.25 + air, 0.8), 0.3)

    # Attic: dry, slightly uneasy low resonance with sparse wood ticks.
    dur = 10.0
    n = int(SR * dur)
    t = t_axis(dur)
    drone = np.sin(2 * np.pi * 64.0 * t) * 0.5 + np.sin(2 * np.pi * 96.5 * t) * 0.2
    air = lowpass_fast(noise(n), 260.0) * 1.1
    ticks = np.zeros(n)
    for _ in range(6):
        s = int(RNG.uniform(0.5, dur - 0.6) * SR)
        tl = int(0.04 * SR)
        ticks[s:s + tl] += noise(tl) * np.exp(-np.arange(tl) / (0.007 * SR)) * RNG.uniform(0.2, 0.7)
    save("attic_ambience.wav", loop_xfade(drone * 0.22 + air + bandpass(ticks, 300.0, 1800.0), 0.7), 0.38)

    # Rain loop for weather toggle.
    dur = 8.0
    n = int(SR * dur)
    rain = bandpass(noise(n), 500.0, 6500.0) * 1.6 + lowpass_fast(noise(n), 300.0) * 0.5
    save("rain_loop.wav", loop_xfade(rain, 0.8), 0.5)

    # Fridge compressor hum and PC fan whir.
    t = t_axis(4.0)
    fridge = np.sin(2 * np.pi * 60 * t) * 0.22 + np.sin(2 * np.pi * 120 * t) * 0.15 + np.sin(2 * np.pi * 240 * t + 0.3) * 0.04
    fridge += lowpass_fast(noise(len(t)), 500.0) * 0.25
    save("fridge_hum.wav", loop_xfade(fridge, 0.3), 0.35)
    fan = bandpass(noise(len(t)), 300.0, 1500.0) * 0.8 + np.sin(2 * np.pi * 147 * t) * 0.10 + np.sin(2 * np.pi * 294 * t) * 0.04
    save("computer_fan.wav", loop_xfade(fan, 0.3), 0.35)

    # Car engine idle + driving loops, tyres.
    t = t_axis(3.0)
    idle_freq = 34.0 + 1.5 * np.sin(2 * np.pi * 2.0 * t)
    ph = 2 * np.pi * np.cumsum(idle_freq) / SR
    eng = sum(np.sin(ph * k) / k for k in range(1, 7)) * 0.6
    eng += np.sin(ph * 0.5) * 0.4 + bandpass(noise(len(t)), 80.0, 600.0) * 0.35
    eng *= 0.85 + 0.15 * np.sin(2 * np.pi * 7.0 * t)
    save("car_engine_loop.wav", loop_xfade(lowpass_fast(eng, 900.0), 0.25), 0.55)
    drive_freq = 82.0 + 5.0 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(drive_freq) / SR
    eng2 = sum(np.sin(ph * k) / (k ** 1.2) for k in range(1, 8)) * 0.6 + bandpass(noise(len(t)), 60.0, 900.0) * 0.45
    save("car_drive_loop.wav", loop_xfade(lowpass_fast(eng2, 1300.0), 0.25), 0.5)
    tyres = bandpass(noise(len(t)), 180.0, 1800.0) * 0.9 + lowpass_fast(noise(len(t)), 120.0) * 0.8
    save("tyre_roll_loop.wav", loop_xfade(tyres, 0.25), 0.45)

    # Heartbeat for hiding tension.
    dur = 1.05
    hb = np.zeros(int(SR * dur))
    for start, amp in ((0.0, 0.9), (0.27, 0.65)):
        s = int(start * SR)
        th = thump(0.22, 70, 42, 26.0, noise_amt=0.08, noise_cut=180.0)
        hb[s:s + len(th)] += th * amp
    save("heartbeat_loop.wav", hb, 0.55)


# --------------------------------------------------------------------------
# Foley one-shots
# --------------------------------------------------------------------------
def gen_footsteps():
    for i, (f0, cut, nz) in enumerate(((115, 700, 0.35), (95, 600, 0.5), (130, 850, 0.3))):
        s = thump(0.24, f0, 55, 30.0, click=0.25, noise_amt=nz, noise_cut=cut)
        s = np.concatenate([s, np.zeros(int(0.04 * SR))])
        save(f"footstep_wood_{i + 1}.wav", s, 0.62)
    for i, (f0, cr) in enumerate(((92, 340.0), (105, 280.0))):
        s = thump(0.24, f0, 52, 26.0, click=0.2, noise_amt=0.4, noise_cut=750.0)
        t = t_axis(0.18)
        creak = np.sin(2 * np.pi * cr * t * (1.0 + 0.15 * t)) * np.exp(-((t - 0.05) ** 2) / 0.0025) * 0.35
        s[:len(creak)] += creak
        save(f"footstep_stair_{i + 1}.wav", s, 0.62)
    for i, (cut, nz) in enumerate(((1300, 0.8), (900, 0.95), (1700, 0.6))):
        t = t_axis(0.16)
        s = noise(len(t)) * np.exp(-t * 42.0) * nz + np.sin(2 * np.pi * 78 * t) * np.exp(-t * 38) * 0.5
        s = bandpass(s, 180.0, cut)
        save(f"footstep_concrete_{i + 1}.wav", fade(s, 0.002, 0.02), 0.55)
    for i, (lo, hi) in enumerate(((350, 2600), (500, 3800))):
        t = t_axis(0.2)
        env = np.exp(-((t - 0.06) ** 2) / 0.0028)
        s = bandpass(noise(len(t)) * env, lo, hi)
        save(f"footstep_grass_{i + 1}.wav", fade(s, 0.004, 0.03), 0.42)
    for i, (f0, dur) in enumerate(((180, 0.55), (240, 0.7), (150, 0.45))):
        t = t_axis(dur)
        # stick-slip creak: bursts of narrow-band resonance
        mod = (np.sin(2 * np.pi * (18 + 5 * i) * t) > 0.35).astype(float)
        mod = lowpass_fast(mod, 60.0)
        f = f0 * (1.0 + 0.25 * np.sin(2 * np.pi * 1.7 * t + i))
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * mod * np.sin(np.pi * t / dur) ** 1.5
        sig += bandpass(noise(len(t)), 400, 2200) * mod * 0.12
        save(f"floor_creak_{i + 1}.wav", sig, 0.4)
    for i, f0 in enumerate((82, 70, 88)):
        s = thump(0.28, f0, 44, 24.0, click=0.18, noise_amt=0.55, noise_cut=520.0)
        if i == 1:
            s[:int(0.12 * SR)] += bandpass(noise(int(0.12 * SR)), 250, 900) * 0.12
        save(f"intruder_footstep_{i + 1}.wav", s, 0.6)


def gen_doors():
    # Door open: latch click, hinge creak, air whoosh.
    dur = 0.95
    n = int(SR * dur)
    t = t_axis(dur)
    out = np.zeros(n)
    latch = thump(0.08, 240, 120, 55, click=0.9, noise_amt=0.5, noise_cut=3000)
    out[:len(latch)] += latch * 0.6
    env = np.sin(np.pi * np.clip((t - 0.06) / 0.68, 0, 1)) ** 1.2
    f = 150 + 55 * np.sin(2 * np.pi * 0.9 * t) + 30 * t
    hinge = np.sin(2 * np.pi * np.cumsum(f) / SR) * env * 0.2
    hinge += bandpass(noise(n), 300, 1600) * env * 0.15
    out += hinge
    save("door_open.wav", out, 0.6)

    dur = 0.5
    n = int(SR * dur)
    t = t_axis(dur)
    slam = thump(0.42, 98, 46, 20.0, click=0.7, noise_amt=0.7, noise_cut=1100.0)
    out = np.zeros(n)
    out[:len(slam)] += slam
    latch = thump(0.06, 200, 110, 60, click=0.8, noise_amt=0.4, noise_cut=2600)
    out[int(0.02 * SR):int(0.02 * SR) + len(latch)] += latch * 0.5
    save("door_close.wav", out, 0.7)

    # Deadbolt lock: metallic slide + clunk.
    dur = 0.5
    t = t_axis(dur)
    slide = bandpass(noise(len(t)), 1400, 4200) * np.sin(np.pi * np.clip(t / 0.16, 0, 1)) ** 2 * 0.5
    slide += np.sin(2 * np.pi * 1900 * t) * np.sin(np.pi * np.clip(t / 0.14, 0, 1)) ** 2 * 0.12
    clunk = thump(0.16, 170, 70, 42, click=0.9, noise_amt=0.5, noise_cut=3500)
    out = slide.copy()
    s = int(0.15 * SR)
    out[s:s + len(clunk)] += clunk
    clunk2 = thump(0.1, 220, 100, 50, click=0.7, noise_amt=0.4, noise_cut=3000)
    s2 = int(0.27 * SR)
    out[s2:s2 + len(clunk2)] += clunk2 * 0.5
    save("door_lock.wav", out, 0.65)
    # Unlock: reversed-feel slide + lighter clack.
    out2 = slide.copy() * 0.8
    c = int(0.06 * SR)
    out2[c:c + len(clunk2)] += clunk2
    c2 = int(0.2 * SR)
    out2[c2:c2 + len(clunk)] += clunk * 0.55
    save("door_unlock.wav", out2, 0.6)
    # Locked rattle: handle jiggle against deadbolt.
    dur = 0.7
    out = np.zeros(int(SR * dur))
    for st, amp in ((0.0, 0.8), (0.16, 1.0), (0.34, 0.7), (0.5, 0.4)):
        r = thump(0.12, 330, 170, 48, click=0.6, noise_amt=0.5, noise_cut=2800)
        s = int(st * SR)
        out[s:s + len(r)] += r * amp
        out[s:s + int(0.06 * SR)] += bandpass(noise(int(0.06 * SR)), 900, 3200) * 0.15 * amp
    save("door_locked.wav", out, 0.62)
    # Handle movement
    t = t_axis(0.22)
    h = bandpass(noise(len(t)), 600, 2600) * np.exp(-((t - 0.07) ** 2) / 0.003) * 0.8 + np.sin(2 * np.pi * 260 * t) * np.exp(-((t - 0.08) ** 2) / 0.002) * 0.4
    save("door_handle.wav", fade(h, 0.004, 0.03), 0.55)

    # Cupboard wooden door creak.
    dur = 0.8
    t = t_axis(dur)
    f = 210 + 70 * np.sin(2 * np.pi * 1.2 * t) + 40 * np.sin(2 * np.pi * 3.3 * t)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.3
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * env * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 2.37) / SR) * env * 0.22
    sig += bandpass(noise(len(t)), 500, 2500) * env * 0.15
    save("cupboard_door.wav", sig, 0.5)


def gen_house():
    # Light switch click (two-part snap).
    out = np.zeros(int(0.16 * SR))
    for st, f, a in ((0.0, 2400, 0.9), (0.035, 1500, 0.5)):
        cl = thump(0.04, f, f * 0.5, 95, click=1.0, noise_amt=0.8, noise_cut=6000)
        s = int(st * SR)
        out[s:s + len(cl)] += cl * a
    save("light_switch.wav", out, 0.6)

    # Garage motor: rolling chain + low gear hum for 2.4s.
    dur = 2.4
    t = t_axis(dur)
    env = np.clip(t / 0.2, 0, 1) * np.clip((dur - t) / 0.25, 0, 1)
    hum = np.sin(2 * np.pi * 86 * t) * 0.35 + np.sin(2 * np.pi * 172 * t) * 0.2 + np.sin(2 * np.pi * 258 * t) * 0.08
    chain = bandpass(noise(len(t)), 700, 2800) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    rattle = np.zeros(len(t))
    for k in range(int(dur * 22)):
        s = int((k / 22.0) * SR)
        if s + 400 < len(t):
            rattle[s:s + 400] += noise(400) * np.exp(-np.arange(400) / 70.0) * 0.18
    rattle = bandpass(rattle, 1200, 4200)
    save("garage_open.wav", fade((hum + chain + rattle) * env, 0.03, 0.05), 0.55)
    save("garage_close.wav", fade((hum * 0.85 + chain * 1.1 + rattle) * env, 0.03, 0.05), 0.55)

    # Rummaging objects in a cupboard (bottles, wrappers, clothes).
    for idx, seed in enumerate((3, 9)):
        rng = np.random.default_rng(seed)
        dur = 1.5
        out = np.zeros(int(dur * SR))
        for _ in range(9):
            st = rng.uniform(0.02, dur - 0.3)
            s = int(st * SR)
            if rng.random() < 0.5:
                # plastic / glass bottle tock
                tl = int(0.12 * SR)
                tt = np.arange(tl) / SR
                f = rng.uniform(380, 900)
                cl = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.4 * tt)) * np.exp(-tt * 48) * rng.uniform(0.2, 0.5)
                out[s:s + tl] += cl
            else:
                # wrapper crinkle
                tl = int(0.3 * SR)
                cr = bandpass(noise(tl, rng), 1800, 6500) * np.sin(np.pi * np.arange(tl) / tl) ** 2 * rng.uniform(0.15, 0.4)
                out[s:s + tl] += cr
        save(f"object_rummage_{idx + 1}.wav", fade(out, 0.01, 0.05), 0.5)

    # Clothing rustle
    for idx, (lo, hi) in enumerate(((250, 1500), (400, 2400))):
        dur = 0.7
        t = t_axis(dur)
        env = np.sin(np.pi * t / dur) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t + idx))
        sig = bandpass(noise(len(t)), lo, hi) * env
        save(f"clothing_rustle_{idx + 1}.wav", sig, 0.38)

    # Flashlight click
    out = np.zeros(int(0.12 * SR))
    for st, f in ((0.0, 2800), (0.045, 1900)):
        cl = thump(0.03, f, f * 0.55, 100, click=1.0, noise_amt=0.5, noise_cut=6500)
        s = int(st * SR)
        out[s:s + len(cl)] += cl
    save("flashlight_click.wav", out, 0.5)

    # Soft UI click
    t = t_axis(0.07)
    save("ui_click.wav", np.sin(2 * np.pi * 880 * t) * np.exp(-t * 70) + noise(len(t)) * np.exp(-t * 160) * 0.25, 0.35)


def gen_car():
    # Door open/close: latch + low thunk.
    dur = 0.55
    out = np.zeros(int(dur * SR))
    latch = thump(0.07, 320, 160, 60, click=0.9, noise_amt=0.5, noise_cut=3600)
    out[:len(latch)] += latch * 0.6
    t = t_axis(0.4)
    creak = bandpass(noise(len(t)), 200, 900) * np.sin(np.pi * t / 0.4) ** 2 * 0.16
    out[int(0.08 * SR):int(0.08 * SR) + len(creak)] += creak
    save("car_door_open.wav", out, 0.55)
    th = thump(0.35, 82, 40, 22.0, click=0.6, noise_amt=0.7, noise_cut=650.0)
    out = np.zeros(int(0.45 * SR))
    out[:len(th)] += th
    save("car_door_close.wav", out, 0.72)

    # Starter crank then engine catch.
    dur = 1.5
    t = t_axis(dur)
    out = np.zeros(len(t))
    crank = bandpass(noise(len(t)), 120, 700) * 0.5 + np.sin(2 * np.pi * 18 * t) * 0.5
    mask = ((t > 0.0) & (t < 1.1))
    out += crank * mask * 0.6
    eng_start = int(1.05 * SR)
    te = np.arange(len(t) - eng_start) / SR
    f = 30 + 70 * np.exp(-te * 2.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    eng = (np.sin(ph) + 0.5 * np.sin(ph * 2) + 0.3 * np.sin(ph * 3)) * np.clip(te / 0.12, 0, 1) * np.exp(-te * 0.9)
    out[eng_start:] += lowpass_fast(eng, 900.0) * 1.1
    save("car_start.wav", fade(out, 0.01, 0.05), 0.62)

    # Brake squeak hint (short) and horn-like none.
    t = t_axis(0.3)
    sq = np.sin(2 * np.pi * 1900 * t * (1 - 0.2 * t)) * np.sin(np.pi * t / 0.3) ** 2
    save("car_brake.wav", bandpass(sq, 900, 4500), 0.35)

    # Door handle / key
    t = t_axis(0.25)
    key = thump(0.06, 900, 420, 70, click=0.7, noise_amt=0.6, noise_cut=5000)
    out = np.zeros(len(t))
    out[:len(key)] += key * 0.7
    out[int(0.1 * SR):int(0.1 * SR) + len(key)] += key * 0.4
    save("car_key.wav", out, 0.5)


def gen_ending():
    # Understated low pad for the ending card only (not gameplay background music).
    dur = 6.0
    t = t_axis(dur)
    pad = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 82.4 * t) * 0.3 + np.sin(2 * np.pi * 110 * t) * 0.25 + np.sin(2 * np.pi * 164.8 * t) * 0.12)
    pad *= np.clip(t / 1.2, 0, 1) * np.clip((dur - t) / 2.5, 0, 1)
    save("ending_pad.wav", pad, 0.42)
    # Emergency call connect tones (two soft DTMF-like beeps) + line hiss.
    dur = 2.2
    t = t_axis(dur)
    out = lowpass_fast(noise(len(t)), 3200) * 0.06
    for st, f1, f2 in ((0.15, 697, 1209), (0.42, 770, 1336)):
        s = int(st * SR)
        tl = int(0.14 * SR)
        tt = np.arange(tl) / SR
        out[s:s + tl] += (np.sin(2 * np.pi * f1 * tt) + np.sin(2 * np.pi * f2 * tt)) * 0.22
    save("emergency_call.wav", out, 0.4)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("[audio] generating original sound library ...")
    gen_ambience()
    gen_footsteps()
    gen_doors()
    gen_house()
    gen_car()
    gen_ending()
    print("[audio] done")


if __name__ == "__main__":
    main()
