"""Download the Poly Haven assets (CC0) listed in loci_build/assets.json.

    python3 scripts/fetch_assets.py

Textures go to textures/<asset>/{diff,nor,arm}.jpg (2K), models to
models/<asset>/ (1K glTF). Files are checked against the MD5 Poly Haven
publishes; those already there are skipped. Also writes textures/means.json,
the mean linear colour of every texture: the lighting bake only needs that.
"""
import hashlib
import io
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(REPO, "scripts", "loci_build", "assets.json")
API = "https://api.polyhaven.com/files/{}"
MAPS = {"diff.jpg": "Diffuse", "nor.jpg": "nor_gl", "arm.jpg": "arm"}
# Public-domain paintings for the Archive's frames (Wikimedia Commons)
PAINTINGS = {
    "painting_astronomer": "Johannes_Vermeer_-_The_Astronomer_-_1668.jpg",
    "painting_ice": "Caspar_David_Friedrich_-_Das_Eismeer_-_Hamburger_Kunsthalle_-_02.jpg",
}
HEADERS = {"User-Agent": "Mozilla/5.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as res:
        return res.read()


def save(path, info):
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if hashlib.md5(fh.read()).hexdigest() == info["md5"]:
                return 0
    data = get(info["url"])
    if hashlib.md5(data).hexdigest() != info["md5"]:
        raise RuntimeError(f"bad checksum: {info['url']}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


def texture(name):
    files = json.loads(get(API.format(name)))
    total = 0
    for out, key in MAPS.items():
        entry = files.get(key) or (files.get("col_1") if key == "Diffuse" else None)  # fabrics come in several colours
        if entry is None:
            print(f"  {name}: no {key} map")
            continue
        total += save(os.path.join(REPO, "textures", name, out), entry["2k"]["jpg"])
    return name, total


def inside(folder, rel):
    """The path of `rel` under `folder`; refuses names that climb out of it."""
    path = os.path.realpath(os.path.join(folder, rel))
    if not path.startswith(os.path.realpath(folder) + os.sep):
        raise RuntimeError(f"unsafe path: {rel}")
    return path


def model(name):
    entry = json.loads(get(API.format(name)))["gltf"]["1k"]["gltf"]
    folder = os.path.join(REPO, "models", name)
    total = save(os.path.join(folder, f"{name}.gltf"), entry)
    for rel, info in entry["include"].items():
        total += save(inside(folder, rel), info)
    return name, total


def painting(stem, title):
    path = os.path.join(REPO, "textures", "decals", f"{stem}_diff.png")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        raw = get(f"https://commons.wikimedia.org/wiki/Special:FilePath/{title}?width=960")
        Image.open(io.BytesIO(raw)).convert("RGB").save(path)


def mean_colour(path):
    px = np.asarray(Image.open(path).convert("RGB").resize((256, 256), Image.BOX), dtype=np.float64) / 255
    linear = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
    return [round(float(v), 4) for v in linear.mean(axis=(0, 1))]


def main():
    for stem, title in PAINTINGS.items():
        painting(stem, title)
    with open(LIST) as fh:
        assets = json.load(fh)
    with ThreadPoolExecutor(8) as pool:
        jobs = [pool.submit(texture, t) for t in assets["textures"]] + [pool.submit(model, m) for m in assets["models"]]
        for job in jobs:
            name, size = job.result()
            print(f"  {name}: {f'{size / 1e6:.1f} MB' if size else 'up to date'}")
    means = {t: mean_colour(os.path.join(REPO, "textures", t, "diff.jpg")) for t in assets["textures"]}
    with open(os.path.join(REPO, "textures", "means.json"), "w") as fh:
        json.dump(means, fh, indent=1)


main()
