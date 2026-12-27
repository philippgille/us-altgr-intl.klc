"""Prepare the pinned Fedora 44 reference and run the keyboard checks."""

import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import urlopen

REPO = Path(__file__).resolve().parents[1]
FEDORA = "https://dl.fedoraproject.org/pub/fedora/linux"
RELEASE = f"{FEDORA}/releases/44/Everything/x86_64/os/Packages"
UPDATES = f"{FEDORA}/updates/44/Everything/x86_64/Packages"
RPMS = {
    f"{RELEASE}/x/xkeyboard-config-2.47-1.fc44.noarch.rpm": "9f8656378173b895203e8ea66227b23087dd494b031b274ef88090812c257a54",
    f"{UPDATES}/l/libX11-common-1.8.13-3.fc44.noarch.rpm": "2db18bf693dfb285a17e520a4007063edb4c88b4f2ac2ed6e66ffab1e318c37d",
    f"{RELEASE}/l/libxkbcommon-1.13.1-2.fc44.x86_64.rpm": "9c24e901d5daffbd0b78c06af4e63a00fcfec104fea05917314d781d0d439677",
    f"{RELEASE}/l/libxkbcommon-utils-1.13.1-2.fc44.x86_64.rpm": "3ab6efc8ac9e3ea101c38e4e4ce75fb4fe65d361204e87bd4fd7da0c58e27bc1",
}


def verify(name, data, expected):
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        sys.exit(f"{name}: SHA-256 mismatch: expected {expected}, got {digest}")


def package(url, expected, directory):
    # Extract exactly the bytes checked, even when using a local package cache.
    name = url.rsplit("/", 1)[1]
    if directory:
        data = (directory / name).read_bytes()
    else:
        print(f"Downloading {name}", flush=True)
        with urlopen(url, timeout=30) as response:
            data = response.read()
    verify(name, data, expected)
    return data


def run(work, packages):
    for url, digest in RPMS.items():
        data = package(url, digest, packages)
        subprocess.run(["bsdtar", "-xf", "-"], input=data, cwd=work, check=True)

    share = work / "usr/share"
    symbols = share / "xkeyboard-config-2/symbols/us"
    symbols_excerpt = REPO / "fedora/xkeyboard-config/us"
    full = share / "X11/locale/en_US.UTF-8/Compose"
    excerpt = REPO / "fedora/libX11/Compose"
    inputs = {
        symbols: "cd38b88f81c4d37505fd4908d2bf37eedb26eb8dd80897b3120d987a97079b22",
        symbols_excerpt: "56af02255c6816d799b5623e17a43a0a49ca54aa986cacb931a25aadc192f8d4",
        full: "a3077ce7fdae43776b9a485d8a9689c0bfeb0cd17348a87b7a06818e59554ea1",
        excerpt: "04a6dfb66db2faab3057a50eca550d7b1d88da5471eddfa4c8662184219e9c5d",
    }
    for path, digest in inputs.items():
        verify(path, path.read_bytes(), digest)

    # Both processes must load Fedora's library at startup, even when the
    # Python bindings were built against a different version in the container.
    env = {**os.environ, "LD_LIBRARY_PATH": str(work / "usr/lib64")}
    # Invoke xkbcli's subcommand directly: its wrapper looks under /usr/libexec.
    compiler = work / "usr/libexec/xkbcommon/xkbcli-compile-compose"
    for source, target in [(full, "full.compose"), (excerpt, "excerpt.compose")]:
        with (work / target).open("wb") as output:
            subprocess.run(
                [compiler, "--locale", "en_US.UTF-8", source],
                env=env,
                stdout=output,
                check=True,
            )

    subprocess.run(
        [sys.executable, REPO / "tests/validate.py"], cwd=work, env=env, check=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--packages", type=Path, help="read packages here instead of downloading"
    )
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as directory:
            run(Path(directory), args.packages)
    except OSError as error:
        sys.exit(str(error))
    except subprocess.CalledProcessError as error:
        sys.exit(f"{error.cmd[0]} failed (exit {error.returncode})")
