#!/usr/bin/env python3
"""PSST (D122): one version for all platforms. A build is published only if its version equals the VERSION file in
the repo root (e.g. 26.12.0, shown as "26.12"). Build numbers (bN) may differ per platform, the version may not.

    check_version.py <file-or-dir> [...]      exit 0 = every artifact carries the version of VERSION
    check_version.py --print                  prints the version (for build scripts)

Supported: .apk (versionName "<V>-b<N>+date" or "<V>-test-b<N>+date"), .aab (same string in the manifest), .ipa
(CFBundleShortVersionString), .dmg (app inside, CFBundleShortVersionString; macOS only), .msi (ProductVersion via
msiinfo from msitools), web build dir / psst-web-*.tar.gz (file "version" = "<V>-b<N> (date)").
"""
import glob
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = (ROOT / "VERSION").read_text().strip()
assert re.fullmatch(r"\d{2}\.\d{1,2}\.\d+", VERSION), f"VERSION file must look like 26.12.0, got {VERSION!r}"
ANDROID_RE = re.compile(rf"^{re.escape(VERSION)}(-test)?-b\d+\+\d{{4}}-\d{{2}}-\d{{2}}$")


def aapt2():
    if os.environ.get("AAPT2"):
        return os.environ["AAPT2"]
    found = sorted(glob.glob(os.path.expanduser("~/.psst-tools/build-tools-*/aapt2")))
    for root in (os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT")):
        if root:
            found += sorted(glob.glob(os.path.join(root, "build-tools", "*", "aapt2")))
    return found[-1] if found else shutil.which("aapt2")


def version_of(path: Path) -> str:
    n = path.name
    if n.endswith(".apk"):
        out = subprocess.run([aapt2(), "dump", "badging", str(path)], check=True, capture_output=True, text=True).stdout
        return re.search(r"versionName='([^']*)'", out).group(1)
    if n.endswith(".aab"):
        with zipfile.ZipFile(path) as z:
            data = z.read("base/manifest/AndroidManifest.xml")
        m = re.search(rb"(\d{2}\.\d{1,2}\.\d+(?:-test)?-b\d+\+\d{4}-\d{2}-\d{2})", data)
        return m.group(1).decode() if m else "?"
    if n.endswith(".ipa"):
        with zipfile.ZipFile(path) as z:
            info = next(x for x in z.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", x))
            return plistlib.loads(z.read(info))["CFBundleShortVersionString"]
    if n.endswith(".dmg") and not shutil.which("hdiutil"):
        # Linux (CI publish job): 7z reads the HFS+ image
        if not shutil.which("7z"):
            sys.exit("check_version: neither hdiutil nor 7z available to read the DMG")
        out = tempfile.mkdtemp()
        subprocess.run(["7z", "x", "-y", f"-o{out}", str(path), "*.app/Contents/Info.plist", "-r"], check=True,
                       capture_output=True)
        info = next(Path(out).rglob("*.app/Contents/Info.plist"))
        v = plistlib.loads(info.read_bytes())["CFBundleShortVersionString"]
        shutil.rmtree(out)
        return v
    if n.endswith(".dmg"):
        mnt = tempfile.mkdtemp()
        subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", mnt, str(path)], check=True,
                       capture_output=True)
        try:
            app = next(Path(mnt).glob("*.app"))
            return plistlib.loads((app / "Contents/Info.plist").read_bytes())["CFBundleShortVersionString"]
        finally:
            subprocess.run(["hdiutil", "detach", mnt], capture_output=True)
            os.rmdir(mnt)
    if n.endswith(".msi"):
        if not shutil.which("msiinfo"):
            sys.exit("check_version: msiinfo not found (msitools: apt-get install msitools / brew install msitools)")
        out = subprocess.run(["msiinfo", "export", str(path), "Property"], check=True, capture_output=True, text=True).stdout
        return re.search(r"^ProductVersion\t(\S+)", out, re.M).group(1)
    if path.is_dir():
        return (path / "version").read_text().strip()
    if n.endswith((".tar.gz", ".tgz")):
        with tarfile.open(path) as t:
            m = next(x for x in t.getmembers() if x.name.rstrip("/").split("/")[-1] == "version" and x.isfile())
            return t.extractfile(m).read().decode().strip()
    sys.exit(f"check_version: unsupported artifact {n}")


def ok(path: Path, v: str) -> bool:
    n = path.name
    if n.endswith((".apk", ".aab")):
        return bool(ANDROID_RE.match(v))
    if n.endswith(".msi"):
        # MSI ProductVersion is numeric (may carry a 4th part, drops leading zeros: 27.01.0 -> 27.1.0.0)
        try:
            want = [int(x) for x in VERSION.split(".")]
            got = [int(x) for x in v.split(".")]
        except ValueError:
            return False
        return got[:len(want)] == want and all(x == 0 for x in got[len(want):])
    if path.is_dir() or n.endswith((".tar.gz", ".tgz")):
        return v.startswith(VERSION + "-b")
    return v == VERSION


def main():
    if sys.argv[1:] == ["--print"]:
        print(VERSION)
        return 0
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for a in sys.argv[1:]:
        p = Path(a)
        v = version_of(p)
        if ok(p, v):
            print(f"OK   {p.name}: version {v} = VERSION {VERSION}")
        else:
            print(f"FAIL {p.name}: version {v!r}, the VERSION file says {VERSION} — one version for all platforms (D122); not published")
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main())
