#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the nuwa source selection, overlay names and upstream asset checksums."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads((ROOT / "sources.json").read_text())
DEVICE = "LineageOS/android_device_xiaomi_nuwa"
COMMON = "LineageOS/android_device_xiaomi_sm8550-common"
BASE = "OpenSmartisanOS/android_frameworks_base"
HOME = "OpenSmartisanOS/android_packages_apps_Launcher3"
POLICY = "OpenSmartisanOS/android_system_sepolicy"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(directory, *args):
    return subprocess.check_output(
        ["git", "-C", str(directory), *args], text=True,
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0",
                 GIT_LFS_SKIP_SMUDGE="1"),
    ).strip()


def check_sources(upstream, fetch):
    # The four kernel/hardware refs are for a future build, not this inspection.
    checkout = [key for key in PINS if not key.startswith(
        ("LineageOS/android_kernel_", "LineageOS/android_hardware_"))]
    for key in checkout:
        require(re.fullmatch(r"(LineageOS|OpenSmartisanOS)/[a-zA-Z0-9_-]+", key), key)
        sha = PINS[key]
        require(re.fullmatch("[a-f0-9]{40}", sha), key)
        path = upstream / key
        if not path.exists() and fetch:
            print(f"Fetching {key} at {sha[:12]}", flush=True)
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                stage = Path(tmp) / "repo"
                stage.mkdir()
                git(stage, "init", "-q")
                git(stage, "remote", "add", "origin", f"https://github.com/{key}.git")
                git(stage, "fetch", "-q", "--no-tags", "--depth=1", "origin", sha)
                git(stage, "checkout", "-q", "--detach", sha)
                stage.rename(path)
        require((path / ".git").exists(), f"Missing {path}. Use --fetch to download it.")
        require(git(path, "rev-parse", "HEAD") == sha, f"{key}: expected HEAD {sha}")
        require(not git(path, "status", "--porcelain", "-uno"), f"{key}: tracked changes")
    print(f"PASS {len(checkout)} source revisions")


def check_manifest(file, expected):
    doc = ET.parse(ROOT / "manifests" / file)
    projects = [p.attrib for p in doc.findall("project")]
    actual = {p["path"]: p["name"] for p in projects}
    require(len(actual) == len(projects) and actual == expected, f"{file}: unexpected paths")
    for p in projects:
        require(p["remote"] == "github" and p["revision"] == PINS[p["name"]], p["name"])
    removed = [(p.attrib["path"], p.attrib["name"]) for p in doc.findall("remove-project")]
    replace = [(path, name.replace("OpenSmartisanOS/", "LineageOS/"))
               for path, name in expected.items()
               if name.startswith("OpenSmartisanOS/") and path != "packages/apps/Sidebar"]
    require(sorted(removed) == sorted(replace), f"{file}: unexpected replacements")
    print(f"PASS {file} ({len(projects)} paths)")


def check_integration(upstream):
    devices = {"device/xiaomi/nuwa": DEVICE}
    for repo in (DEVICE, COMMON):
        for dep in json.loads((upstream / repo / "lineage.dependencies").read_text()):
            devices[dep["target_path"]] = "LineageOS/" + dep["repository"]
    check_manifest("nuwa.xml", devices)
    check_manifest("experimental/onestep.xml", {
        "frameworks/base": BASE, "packages/apps/Launcher3": HOME,
        "packages/apps/Settings": "OpenSmartisanOS/android_packages_apps_Settings",
        "packages/apps/Sidebar": "OpenSmartisanOS/android_packages_apps_Sidebar",
        "system/sepolicy": POLICY,
    })
    private = upstream / POLICY / "private"
    require(re.search(r"^sidebar\s+u:object_r:sidebar_service:s0\s*$",
                      (private / "service_contexts").read_text(), re.M), "sidebar context")
    require(re.search(r"^type\s+sidebar_service,", (private / "service.te").read_text(), re.M),
            "sidebar type")
    print("PASS sidebar service type and context")


def check_overlay(resources, table, package, count):
    overlay = resources.parent.name
    names = set()
    for xml in resources.glob("*/*.xml"):
        kind = xml.parent.name.split("-")[0]
        if kind != "values":
            names.add(f"{package}:{kind}/{xml.stem}")
            continue
        for item in ET.parse(xml).getroot():
            kind = item.get("type", item.tag)
            if kind.endswith("-array"):
                kind = "array"
            names.add(f"{package}:{kind}/{item.attrib['name']}")
    data = table.read_text()
    known = {line.split(" = ")[0] for line in data.splitlines()}
    require(len(names) == count, f"{overlay}: expected {count} names, got {len(names)}")
    require(names <= known, f"{overlay}: missing {sorted(names - known)}")
    print(f"PASS {overlay} ({count} resource names)")


def check_hashes(directory, pairs, count):
    seen = set()
    for sha, name in pairs:
        path = (directory / name).resolve()
        require(directory.resolve() in path.parents and path not in seen, f"Bad path: {name}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == sha, f"SHA-256: {name}")
        seen.add(path)
    require(len(seen) == count, f"{directory.name}: expected {count}, got {len(seen)}")
    print(f"PASS {directory.name} ({count} SHA-256 checks)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="parent of LineageOS/ and OpenSmartisanOS/")
    parser.add_argument("--fetch", action="store_true", help="download missing study repositories")
    args = parser.parse_args()
    up = args.upstream.resolve()
    check_sources(up, args.fetch)
    check_integration(up)
    device = up / DEVICE / "overlay"
    check_overlay(device / "FrameworkResOverlayNuwa/res", up / BASE / "core/res/framework-stable-ids.txt",
                  "android", 33)
    check_overlay(device / "SystemUIOverlayNuwa/res", up / BASE / "packages/SystemUI/systemui-stable-ids.txt",
                  "com.android.systemui", 8)
    vendor = up / "LineageOS/android_vendor_lineage"
    check_overlay(vendor / "overlay/rro_packages/Launcher3Overlay/res", up / HOME / "stable-ids-bp4a.txt",
                  "com.android.launcher3", 1)
    home = up / HOME / "assets/smartisan"
    rows = (home / "manifest.sha256").read_text().splitlines()
    check_hashes(home, [line.split(None, 1) for line in rows if line and not line.startswith("#")], 160)
    ui = up / BASE / "packages/SystemUI"
    pairs = re.findall(r"([0-9a-f]{64})\s+\$\(location (res/[^)]+)\)", (ui / "Android.bp").read_text())
    check_hashes(ui, pairs, 9)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, ET.ParseError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"FAIL {error}")
