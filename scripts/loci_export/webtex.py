"""WebP files for the web player (needs `cwebp`, e.g. brew install webp)."""
import hashlib
import os
import subprocess

import numpy as np

SIZES = {"d": (1024, 82), "n": (1024, 80), "r": (512, 74)}  # diffuse, normal, ao/rough/metal
KINDS = {"d": ("diff",), "n": ("nor",), "r": ("arm", "rough")}


def _cwebp(src, dst, quality, size=None, sharp=True):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    cmd = ["cwebp", "-quiet", "-q", str(quality), "-m", "6"]
    if sharp:
        cmd.append("-sharp_yuv")
    if size:
        cmd += ["-resize", str(size), str(size)]
    subprocess.run(cmd + [src, "-o", dst], check=True)


def write_array(array, path, quality=90):
    """0..1 float array (row 0 at the bottom, as Blender has it) -> WebP."""
    h, w = array.shape[:2]
    px = (np.clip(array[::-1], 0, 1) * 255 + 0.5).astype(np.uint8)
    ppm = path + ".ppm"
    with open(ppm, "wb") as fh:
        fh.write(f"P6\n{w} {h}\n255\n".encode())
        fh.write(px.tobytes())
    _cwebp(ppm, path, quality)
    os.remove(ppm)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - 0.055)


def tile_set(name, sources, out_dir, max_size=1024):
    """Write <name>_{d,n,r}.webp, and half-size copies in s/ for phones.
    `sources`: {"diff": path, "nor": path, "arm" or "rough": path}. Returns the
    keys written and a short hash of the sources, which versions the web URLs."""
    if not os.path.exists(sources.get("diff", "")):
        raise FileNotFoundError(f"no colour texture for {name} ({sources.get('diff')}): run `just textures` first")
    done, digest = [], hashlib.md5()
    for key, (size, quality) in SIZES.items():
        src = next((sources[k] for k in KINDS[key] if k in sources), None)
        if not src or not os.path.exists(src):
            continue
        done.append(key)
        with open(src, "rb") as fh:
            digest.update(fh.read())
        for folder, s in ((out_dir, min(size, max_size)), (os.path.join(out_dir, "s"), min(size, max_size) // 2)):
            dst = os.path.join(folder, f"{name}_{key}.webp")
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                _cwebp(src, dst, quality, s)
    return done, digest.hexdigest()[:8]
