"""Memory-safe audio build for long durations: same DSP as engine.audio.build, staged with disk intermediates."""
import gc, os, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000
P = "/workspace/docu-35m"
MOOD = "mystery"
MUSIC_DB = -17.0
SFX_DB = -9.0
CH = 1 << 23
OV = 4096

sys.path.insert(0, "/tmp/skill-extract/mora/reachmora-2d-longform")
os.chdir("/tmp/skill-extract/mora/reachmora-2d-longform")

from engine import audio as A
from engine import shots as SH
from engine import render as R

work = os.path.join(P, "work")
G = {}
L = None
N = None


def timeline():
    R.setup(P)
    if "tl" not in G:
        G["tl"] = R._G["tl"]
        G["cast"] = R._G["cast"]
        G["env"] = R._G["env"]
    return G["tl"]


def chunked_filter(x, order, fc, kind):
    """lp/hp-style 1-pole..biquad filter over float32 x, chunked, returns float32 y."""
    b, a = __import__("scipy.signal", fromlist=["butter"]).butter(order, fc / (SR / 2), kind)
    from scipy.signal import lfilter
    y = np.empty(len(x), np.float32)
    c0 = 0
    while c0 < len(x):
        c1 = min(c0 + CH + OV, len(x))
        e = lfilter(b, a, x[c0:c1].astype(np.float64)).astype(np.float32)
        tail = e[OV:] if c0 else e[:c1]
        if c0: y[c0 + OV:c1] = tail
        else: y[c0:c1] = tail
        c0 = c1 - OV if c1 < len(x) else c1
    return y


def voice_env_gate():
    """env + gate from stem_voice.wav (chunked reads)."""
    vf = os.path.join(work, "stem_voice.wav")
    Nf = int(L * SR)
    vm = np.zeros(Nf, np.float32)
    with sf.SoundFile(vf) as f:
        c0 = 0
        while c0 < Nf:
            c1 = min(c0 + CH, Nf)
            x = f.read(c1 - c0, dtype="float32", always_2d=True)
            vm[c0:c0 + len(x)] = np.abs(x[:len(vm[c0:c1])]).mean(1)
            c0 = c1
    env = chunked_filter(vm, 1, 6.0, "low")
    del vm
    pos = env[env > 0]
    gate = env > (np.percentile(pos, 40) * .5 if len(pos) else 0)
    del pos
    gc.collect()
    return env, gate


def stage1_voice():
    tl = timeline()
    vf = R.voice_path(P)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vf, "-ac", "2", "-ar", str(SR), "-f", "f32le", os.path.join(work, "vraw.f32")], check=True)
    vu = np.memmap(os.path.join(work, "vraw.f32"), dtype=np.float32, mode="r").reshape(-1, 2)
    voice = np.zeros((N, 2), np.float32)
    for (a, b, o) in tl.voice_segments():
            ai, bi = int(a * SR), int(b * SR)
            A.place(voice, vu[ai:bi], o)
    sf.write(os.path.join(work, "stem_voice.wav"), voice[:int(L * SR)], SR, subtype="FLOAT")
    del voice, vu
    gc.collect()
    env, gate = voice_env_gate()
    vref = chunked_rms("stem_voice.wav", gate)
    np.savez(os.path.join(work, "ref.npz"), vref=vref)
    print("stage1 voice ok: N", N, "L", round(L, 1), "vref", round(vref, 5), flush=True)
    return vref


def chunked_rms(stem, mask=None, thresh=0.0):
    """RMS of samples whose frame |mean| passes mask (chunked file reads)."""
    s2 = 0.0
    n2 = 0
    with sf.SoundFile(os.path.join(work, stem)) as f:
        c0 = 0
        while c0 < int(L * SR):
            c1 = min(c0 + CH, int(L * SR))
            x = np.atleast_2d(f.read(c1 - c0, dtype="float32", always_2d=True)).astype(np.float64)
            if len(x) < c1 - c0: mask = mask[:c0 + len(x)]
            if mask is None:
                seg = np.abs(x).mean(1) > thresh
            else:
                seg = mask[c0:c1]
            if seg.any():
                s2 += float((x[seg] ** 2).sum())
                n2 += int(seg.sum()) * 2
            c0 = c1
    return n2 and (s2 / max(n2, 1)) ** .5 or 0.1


def chunked_duck(env, med):
    Nf = int(L * SR)
    duck = np.zeros((Nf, 2), np.float32)
    c0 = 0
    while c0 < Nf:
        c1 = min(c0 + CH + OV, Nf)
        spch = np.clip(env[c0:c1] / np.float32(med), 0, 1)
        d = (1 - .45 * chunked_biquad_like(spch, 3, 3.0).clip(0, 1)).astype(np.float32)
        tail = d[OV:] if c0 else d[:c1]
        if c0: duck[c0 + OV:c1] = tail
        else: duck[c0:c1] = tail
        c0 = c1 - OV if c1 < Nf else c1
    return duck


def chunked_biquad_like(x, order, fc):
    from scipy.signal import butter, lfilter
    b, a = butter(order, fc / (SR / 2), "low")
    y = np.empty(len(x), np.float32)
    c0 = 0
    while c0 < len(x):
        c1 = min(c0 + CH + OV, len(x))
        e = lfilter(b, a, x[c0:c1].astype(np.float64)).astype(np.float32)
        tail = e[OV:] if c0 else e[:c1]
        if c0: y[c0 + OV:c1] = tail
        else: y[c0:c1] = tail
        c0 = c1 - OV if c1 < len(x) else c1
    return y


def stage2_music():
    L = globals()["L"]
    tl = timeline()
    mutes = [(s["t0"], s["t1"]) for s in tl.shots if s["silent"] and s["spec"].get("kind") == "title"]
    music = A.music_bed(L, MOOD, mutes)[:N]
    gc.collect()
    env, gate = voice_env_gate()
    med = np.percentile(env[gate], 50) + 1e-9
    c0 = 0
    vref = float(np.load(os.path.join(work, "ref.npz"))["vref"])
    mref = music_rms(music)
    music *= np.float32(vref * 10 ** (MUSIC_DB / 20) / mref)
    while c0 < int(L * SR):
        c1 = min(c0 + CH + OV, int(L * SR))
        spch = np.clip(env[c0:c1] / np.float32(med), 0, 1)
        from scipy.signal import butter, lfilter
        b_, a_ = butter(1, 3.0 / (SR / 2), "low")
        lf = lfilter(b_, a_, spch.astype(np.float64)).astype(np.float32).clip(0, 1)
        music[c0:c1] *= ((1 - .45 * lf).astype(np.float32))[:, None]
        c0 = c1 - OV if c1 < int(L * SR) else c1
    del env
    gc.collect()
    t32 = np.arange(N, dtype=np.float32) / np.float32(SR)
    fade = np.minimum(t32 / np.float32(.4), 1.0)
    fade *= np.clip((np.float32(L - .2) - t32) / np.float32(1.2), 0, 1)
    music *= fade[:, None]
    sf.write(os.path.join(work, "stem_music.wav"), music.astype(np.float32), SR, subtype="FLOAT")
    del music
    gc.collect()
    print("stage2 music ok", flush=True)


def music_rms(music):
    s2 = 0.0
    n2 = 0
    for c0 in range(0, int(L * SR), CH):
        c1 = min(c0 + CH, int(L * SR))
        seg = np.abs(music[c0:c1]).mean(1) > 1e-5
        if seg.any():
            s2 += float((music[c0:c1][seg].astype(np.float64) ** 2).sum())
            n2 += int(seg.sum()) * 2
    return (s2 / max(n2, 1)) ** .5 + 1e-9


def stage3_sfx():
    tl = timeline()
    mutes = [(s["t0"], s["t1"]) for s in tl.shots if s["silent"] and s["spec"].get("kind") == "title"]
    whips = R.whip_flags(tl)
    sfx = np.zeros((N, 2), np.float32)
    for (a, b) in mutes:
        A.place(sfx, A.boom(), a, .6)
    for i, s in enumerate(tl.shots):
        if whips[i]:
            A.place(sfx, A.whoosh(.45), s["t1"] - .3, .45, A.rng.uniform(-.3, .3))
        if s["spec"].get("kind") == "title" and not s["silent"]:
            A.place(sfx, A.boom(), s["t0"], .4)
        shot = SH.build(s, tl, G["cast"], G["env"])
        for name, t in shot.sfx_events():
            if name == "steps":
                walk_d = (s["t1"] - s["t0"]) if any(a_.walk for a_ in shot.actors) else 1.1
                for k in range(int(walk_d / .285)):
                    A.place(sfx, A.step(), t + .1 + k * .285, .35, -.4 + .03 * k)
            elif name == "tick":
                for k in range(18):
                    A.place(sfx, A.tick(), t + .05 + k * .07, .35, .2)
            elif name in A.SFX:
                A.place(sfx, A.SFX[name](), t, .8 if name != "thud" else 1.0, A.rng.uniform(-.3, .3))
        if shot.pol:
            A.place(sfx, A.sting(), shot.pol["t"], .5)
        del shot
    for c0 in range(0, N, 1 << 24):
        c1 = min(c0 + (1 << 24) + 2048, N)
        sfx[c0:c1] += (A.lp(A.rng.standard_normal(c1 - c0, dtype=np.float32), 400).astype(np.float32) * np.float32(0.003))[:, None]
    vref = float(np.load(os.path.join(work, "ref.npz"))["vref"])
    s2 = 0.0
    n2 = 0
    for c0 in range(0, int(L * SR), CH):
        c1 = min(c0 + CH, int(L * SR))
        seg = np.abs(sfx[c0:c1]).mean(1) > 1e-3
        if seg.any():
            s2 += float((sfx[c0:c1][seg].astype(np.float64) ** 2).sum())
            n2 += int(seg.sum()) * 2
    srms = (s2 / max(n2, 1)) ** .5 + 1e-9 if n2 else 1.0
    sfx *= np.float32(vref * 10 ** (SFX_DB / 20) / srms)
    sv, _r = sf.read(os.path.join(work, "stem_voice.wav"), start=0, stop=int(L * SR), dtype="float32", always_2d=True)
    vpk = float(np.abs(sv).max()) + 1e-9
    del sv
    spk = float(np.abs(sfx).max())
    if spk > .7 * vpk:
        sfx *= np.float32(.7 * vpk / spk)
    sf.write(os.path.join(work, "stem_sfx.wav"), sfx[:int(L * SR)], SR, subtype="FLOAT")
    del sfx
    gc.collect()
    print("stage3 sfx ok", flush=True)


def stage4_mix():
    Nf = int(L * SR)
    mv = os.path.join(work, "mix_raw.wav")
    with sf.SoundFile(os.path.join(work, "stem_voice.wav")) as fv, sf.SoundFile(os.path.join(work, "stem_music.wav")) as fm, sf.SoundFile(os.path.join(work, "stem_sfx.wav")) as fs, sf.SoundFile(mv, "w", SR, 2, subtype="FLOAT") as out:
        c0 = 0
        while c0 < Nf:
            c1 = min(c0 + CH, Nf)
            x = fv.read(c1 - c0, dtype="float32", always_2d=True)
            x += fm.read(c1 - c0, dtype="float32", always_2d=True)
            x += fs.read(c1 - c0, dtype="float32", always_2d=True)
            out.write(np.clip(x, -2.5, 2.5))
            c0 = c1
    print("stage4 mix ok ->", mv, flush=True)


if __name__ == "__main__":
    which = sys.argv[1]
    tl = timeline()
    L = tl.duration
    N = int(L * SR) + SR
    if which == "1":
        stage1_voice()
    elif which == "2":
        stage2_music()
    elif which == "3":
        stage3_sfx()
    elif which == "4":
        stage4_mix()
