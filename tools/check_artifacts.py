"""Compare the packages of one Actions run: right files, right sums, the same inputs on all three systems, and nothing else inside."""
import argparse
import collections
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tarfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
from package import NAME, PROFILE, ROOT, ROUTES, TOOLS, VERSION, text
from desktop import digest

EXPECTED = {"Windows-X64": (f"{NAME}-Windows-x64.exe", f"{NAME}-Easy-Setup-Windows-x64.zip"),
            "Linux-X64": (f"{NAME}-Linux-x64.AppImage", f"{NAME}-Linux-x64.tar.gz"),
            "macOS-ARM64": (f"{NAME}-macOS-arm64.dmg", f"{NAME}-macOS-arm64.zip")}
COMMON = {"LICENSE", "patches/LICENSE", "VERSION", "runtime.zip", *(f"tools/{t}.py" for t in TOOLS), *(f"tests/{r}-pal.route" for r in ROUTES)}


def need(condition, message):
    if not condition:
        raise SystemExit(message)


def runtime(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            top, kind = name.split("/")[0], name.rsplit(".", 1)[-1]
            need(".." not in name and (name in ("CMakeLists.txt", "LICENSE") or top in ("cmake", "runtime", "recomp", "host", "tests") and
                 (kind in ("cmake", "cpp", "hpp", "wgsl", "inc") or name.endswith(("/LICENSE", "/NOTICE", "/rcheevos-LICENSE.txt")))), f"Unexpected runtime file {name}")
        return {name: hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    root = p.parse_args().folder
    paths = {}
    for system, names in EXPECTED.items():
        folder = root / f"{NAME}-{system}"
        need({f.name for f in folder.iterdir()} == {*names, "SHA256SUMS"}, f"Unexpected files for {system}")
        lines = set((folder / "SHA256SUMS").read_text().splitlines())
        need(lines == {f"{digest(folder / n)}  {n}" for n in names}, f"Wrong sums for {system}")
        paths.update({n: folder / n for n in names})
        print("\n".join(sorted(lines)))
    exe, setup = (paths[n] for n in EXPECTED["Windows-X64"])
    with zipfile.ZipFile(setup) as archive:
        need(sorted(archive.namelist()) == sorted((exe.name, PROFILE.name)) and archive.read(exe.name) == exe.read_bytes()
             and text(PROFILE) == archive.read(PROFILE.name).replace(b"\r\n", b"\n"), "Easy Setup differs from the program or the profile")
    # Virus scanners distrust programs that carry a large compressed block. The files inside must stay readable for them.
    data = exe.read_bytes()
    with zipfile.ZipFile(exe) as archive, zipfile.ZipFile(io.BytesIO(archive.read("runtime.zip"))) as inner:
        need(all(f.compress_type == zipfile.ZIP_STORED for f in (*archive.infolist(), *inner.infolist())), "The program holds compressed files")
    entropy = -sum(n / len(data) * math.log2(n / len(data)) for n in collections.Counter(data).values())
    need(entropy < 6.5, f"The program looks packed: entropy {entropy:.2f} of 8")
    need(all(t.encode("utf-16-le") in data for t in ("CompanyName", "PipeKnight", "FileDescription", "LegalCopyright", VERSION)), "Version details are missing")
    print(f"{exe.name}: {len(data)} bytes, nothing compressed inside, entropy {entropy:.2f} of 8, version details present")
    parts = {}
    with zipfile.ZipFile(exe) as archive:
        parts["Windows"] = {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}
    with tarfile.open(paths[f"{NAME}-Linux-x64.tar.gz"]) as archive:
        prefix = f"{NAME}/support/"
        parts["Linux"] = {m.name[len(prefix):]: archive.extractfile(m).read() for m in archive if m.isfile() and m.name.startswith(prefix)}
    with zipfile.ZipFile(paths[f"{NAME}-macOS-arm64.zip"]) as archive:
        prefix = f"{NAME}.app/Contents/Resources/"
        parts["macOS"] = {n[len(prefix):]: archive.read(n) for n in archive.namelist() if n.startswith(prefix)}
        need(text(PROFILE) == archive.read(PROFILE.name), "The macOS profile differs")
    extra = {"Windows": {"portable.ps1"}, "Linux": set(), "macOS": {"AppRun"}}
    sources = runtime(parts["Windows"]["runtime.zip"])
    for system, files in parts.items():
        need(set(files) == COMMON | extra[system], f"Unexpected contents for {system}: {sorted(set(files) ^ (COMMON | extra[system]))}")
        need(runtime(files["runtime.zip"]) == sources, f"{system} has other runtime sources")
        for name in COMMON - {"runtime.zip", "VERSION"}:
            need(files[name] == text(ROOT / name), f"{system}: {name} differs from the checkout")
        need(files["VERSION"].decode().strip() == VERSION, f"{system}: wrong version")
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    for task in ("prepare", "start"):
        need(set(profile[task]["program"]) == {exe.name, f"{NAME}-Linux-x64.AppImage", f"{NAME}.app"}, f"Wrong programs in the profile's {task}")
    print(f"All packages hold the same {len(sources)} runtime sources and {len(COMMON)} support files, and nothing else")


if __name__ == "__main__":
    main()
