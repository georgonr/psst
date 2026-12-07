#!/usr/bin/env python3
"""PSST (D122): one version for all platforms. A build is published only if its version equals the VERSION file in
the repo root (e.g. 26.12.0, shown as "26.12"). Build numbers (bN) may differ per platform, the version may not.

    check_version.py <file-or-dir> [...]      exit 0 = every artifact carries the version of VERSION
    check_version.py --print                  prints the version (for build scripts)

Supported: .apk (versionName "<V>-b<N>+date" or "<V>-test-b<N>+date"), .aab (same string in the manifest), .ipa
(CFBundleShortVersionString), .dmg (app inside, CFBundleShortVersionString; macOS only), .msi (ProductVersion via
msiinfo from msitools), .exe (R-2701-UX, Windows NSIS setup.exe: version resource of the installer, pure Python, any
OS), web build dir / psst-web-*.tar.gz (file "version" = "<V>-b<N> (date)").
"""
import glob
import os
import plistlib
import re
import shutil
import struct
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


def pe_version(path: Path) -> str:
    """R-2701-UX: version of a Windows PE file (NSIS setup.exe) from its .rsrc section. Returns the ProductVersion
    string of StringFileInfo (electron-builder writes the app version, e.g. 27.01.0) or, if missing, the numeric
    VS_FIXEDFILEINFO product version (e.g. 27.1.0.45). The resources are in the installer stub, before the payload."""
    with open(path, "rb") as f:
        head = f.read(4096)
        if head[:2] != b"MZ":
            raise ValueError("not a PE file")
        pe = struct.unpack_from("<I", head, 0x3C)[0]
        f.seek(pe)
        hdr = f.read(24)
        if hdr[:4] != b"PE\0\0":
            raise ValueError("no PE header")
        nsec, opt = struct.unpack_from("<H", hdr, 6)[0], struct.unpack_from("<H", hdr, 20)[0]
        f.seek(pe + 24 + opt)
        table = f.read(40 * nsec)
        for i in range(nsec):
            name, _vs, _va, raw_size, raw_ptr = struct.unpack_from("<8sIIII", table, 40 * i)
            if name.rstrip(b"\0") == b".rsrc":
                f.seek(raw_ptr)
                rsrc = f.read(raw_size)
                break
        else:
            raise ValueError("no .rsrc section")
    key = "ProductVersion".encode("utf-16le") + b"\0\0"
    i = rsrc.find(key)
    if i >= 6:
        start = i - 6                                  # String: wLength, wValueLength, wType, szKey, pad, Value
        j = i + len(key)
        j += (-(j - start)) % 4
        end = j
        while end + 1 < len(rsrc) and rsrc[end:end + 2] != b"\0\0":
            end += 2
        v = rsrc[j:end].decode("utf-16le", "replace").strip()
        if v:
            return v
    k = rsrc.find(struct.pack("<I", 0xFEEF04BD))
    if k < 0:
        raise ValueError("no version resource")
    ms, ls = struct.unpack_from("<II", rsrc, k + 16)
    return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"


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
    if n.endswith(".exe"):
        return pe_version(path)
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
    if n.endswith(".exe"):
        # R-2701-UX: NSIS ProductVersion string = the app version (27.01.0); the numeric fixed version is
        # 27.1.0.<build> — compare the first three parts numerically, the 4th is the build number
        if v == VERSION:
            return True
        try:
            want = [int(x) for x in VERSION.split(".")]
            got = [int(x) for x in v.split(".")]
        except ValueError:
            return False
        return got[:len(want)] == want and len(got) <= len(want) + 1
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
