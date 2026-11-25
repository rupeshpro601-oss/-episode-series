#!/usr/bin/env bash
# Sandbox setup: python deps, static ffmpeg, skia's missing system GL stubs, ASR model.
# On a normal machine only the pip line and the model download are needed
# (run the skill's own scripts/setup.sh instead of this file).
set -e
PY=${PYTHON:-python3}
$PY -m pip install -q skia-python numpy scipy soundfile sherpa-onnx edge-tts pyelftools 2>/dev/null \
  || $PY -m pip install -q --break-system-packages skia-python numpy scipy soundfile sherpa-onnx edge-tts pyelftools
command -v ffmpeg >/dev/null || {
  $PY -m pip install -q imageio-ffmpeg 2>/dev/null || $PY -m pip install -q --break-system-packages imageio-ffmpeg
  mkdir -p "$HOME/.local/bin"
  FF=$($PY -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
  ln -sf "$FF" "$HOME/.local/bin/ffmpeg"
  export PATH="$HOME/.local/bin:$PATH"
}
python3 - "$@" <<'PYEOF'
import ctypes, glob, math, os, subprocess, sys
if ctypes.util.find_library("EGL") or os.path.exists("/usr/lib/x86_64-linux-gnu/libEGL.so.1"):
    print("system GL present; no stubs needed"); sys.exit(0)
import numpy  # noqa
stub_dir = os.path.expanduser("~/.local/skia-stubs")
os.makedirs(stub_dir, exist_ok=True)
skiaso = glob.glob(os.path.expanduser("~/.local/lib/python*/site-packages/skia.*.so"))
skiaso += glob.glob("/usr/local/lib/python*/dist-packages/skia.*.so")
assert skiaso, "skia extension not found"
from elftools.elf.elffile import ELFFile
syms = set()
for p in skiaso:
    e = ELFFile(open(p, "rb"))
    for s in e.get_section_by_name(".dynsym").iter_symbols():
        if s["st_shndx"] == "SHN_UNDEF" and s.name and s.name.startswith(("gl", "egl", "EGL", "GL")):
            syms.add(s.name)
c = os.path.join(stub_dir, "stubs.c")
with open(c, "w") as f:
    f.write("long stub(void){return 0;}\n")
    for s in sorted(syms):
        f.write(f'long {s}(void) __attribute__((weak, alias("stub")));\n')
subprocess.check_call(["gcc", "-shared", "-fPIC", "-o", os.path.join(stub_dir, "libEGL.so.1"), c])
subprocess.check_call(["gcc", "-shared", "-fPIC", "-o", os.path.join(stub_dir, "libGL.so.1"), c])
print("stubs in", stub_dir, "-> always run engine with LD_LIBRARY_PATH=%s" % stub_dir)
PYEOF
M=${RM_MODELS:-$HOME/models}; mkdir -p "$M"
NAME=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
if [ ! -f "$M/$NAME/encoder.int8.onnx" ]; then
  python3 - "$M" "$NAME" <<'PYEOF'
import os, requests, sys
m, name = sys.argv[1], sys.argv[2]
url = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{name}.tar.bz2"
dst = os.path.join(m, name + ".tar.bz2")
with requests.get(url, stream=True, timeout=120) as r:
    r.raise_for_status()
    with open(dst, "wb") as f:
        for ch in r.iter_content(1 << 22):
            f.write(ch)
print("model downloaded:", dst)
PYEOF
  python3 - "$M" "$NAME" <<'PYEOF'
import os, sys, tarfile
m, name = sys.argv[1], sys.argv[2]
with tarfile.open(os.path.join(m, name + ".tar.bz2"), "r:bz2") as t:
    t.extractall(m)
os.remove(os.path.join(m, name + ".tar.bz2"))
print("model ready:", os.path.join(m, name))
PYEOF
fi
echo "setup complete. nproc=$(nproc)"
