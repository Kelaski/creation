"""Checks the two exported builds and packs them for a release (run by tools/release.sh).

    python release_pack.py <stage dir> <out dir> <tag>

stage/windows and stage/linux hold the raw exports. Writes out/creation-auto-update-windows.zip and
out/creation-auto-update-linux.tar.gz, each with one top folder, creation-auto-update, the Linux
binary marked executable. The names carry no version because the game updates itself in place, so
a versioned folder would go stale; the GitHub release tag and title still show the version, and
version.txt inside says which build it is. The updater finds the archives by their -windows.zip /
-linux.tar.gz ending under the release's own download URL.
A dev test build (a dev-v... tag) is packed as creation-dev-* instead and must carry override.cfg,
which gives it its own window title and user data; a live build must not carry one.
Fails if a build is missing the game, its embedded data, GodotSteam or the Steam API library.
"""
import io
import sys
import tarfile
import zipfile
from pathlib import Path

NEEDED = {
    "windows": {
        "creation.exe": b"MZ",
        "libgodotsteam.windows.template_release.x86_64.dll": b"MZ",
        "steam_api64.dll": b"MZ",
        "steam_appid.txt": None,
        "version.txt": None,
    },
    "linux": {
        "creation.x86_64": b"\x7fELF",
        "libgodotsteam.linux.template_release.x86_64.so": b"\x7fELF",
        "libsteam_api.so": b"\x7fELF",
        "steam_appid.txt": None,
        "version.txt": None,
    },
}
NAME = "creation-auto-update"  # the top folder and the archives' stem (tools/release.sh uses it too)
DEV_NAME = "creation-dev"  # the same for a dev test build (a dev-v... tag), which also carries override.cfg
GAME = {"windows": "creation.exe", "linux": "creation.x86_64"}
EXECUTABLE = {"creation.x86_64"}


def fail(msg: str) -> None:
    sys.exit("release_pack: " + msg)


def check(platform: str, folder: Path) -> list[Path]:
    files = sorted(p for p in folder.iterdir() if p.is_file())
    names = {p.name for p in files}
    for name, magic in NEEDED[platform].items():
        if name not in names:
            fail(f"{platform}: {name} missing (have: {', '.join(sorted(names))})")
        if magic and (folder / name).read_bytes()[: len(magic)] != magic:
            fail(f"{platform}: {name} is not a {platform} binary")
    game = (folder / GAME[platform]).read_bytes()
    # An embedded PCK ends the binary with its size and the "GDPC" magic.
    if game[-4:] != b"GDPC":
        fail(f"{platform}: {GAME[platform]} has no embedded game data (embed_pck off?)")
    if platform == "linux":
        lib = (folder / "libgodotsteam.linux.template_release.x86_64.so").read_bytes()
        if b"$ORIGIN" not in lib:
            print("release_pack: warning: libgodotsteam.so has no $ORIGIN rpath; libsteam_api.so may not be found")
    extra = names - set(NEEDED[platform])
    if extra:
        print(f"release_pack: {platform}: also shipping {', '.join(sorted(extra))}")
    size = sum(p.stat().st_size for p in files) / 1e6
    print(f"release_pack: {platform}: ok, {len(files)} files, {size:.0f} MB")
    return files


def main() -> None:
    stage, out, tag = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    dev = tag.startswith("dev-v")
    top = DEV_NAME if dev else NAME
    print(f"release_pack: packing {tag} as {top}")
    win = check("windows", stage / "windows")
    lin = check("linux", stage / "linux")
    for platform, files in (("windows", win), ("linux", lin)):
        has_override = any(p.name == "override.cfg" for p in files)
        if dev != has_override:
            fail(f"{platform}: a {'dev' if dev else 'live'} build must {'' if dev else 'not '}carry override.cfg")

    zpath = out / f"{top}-windows.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in win:
            z.write(p, f"{top}/{p.name}")

    tpath = out / f"{top}-linux.tar.gz"
    with tarfile.open(tpath, "w:gz", compresslevel=9) as t:
        for p in lin:
            data = p.read_bytes()
            info = tarfile.TarInfo(f"{top}/{p.name}")
            info.size = len(data)
            info.mtime = int(p.stat().st_mtime)
            is_exec = p.name in EXECUTABLE or p.suffix == ".so"
            info.mode = 0o755 if is_exec else 0o644
            t.addfile(info, io.BytesIO(data))

    for path in (zpath, tpath):
        print(f"release_pack: {path.name} {path.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
