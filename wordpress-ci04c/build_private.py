#!/usr/bin/env python3
"""Build a separate private WordPress installer; no published artifact."""
import argparse
import base64
import hashlib
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "0.1.2-beta1"
BUNDLE = "0.2.1-rc1-acms-navigation"
PIN = "8ee0ce78f6f64a38663dac4dffca525fe52b3ce0ebc0f8b01b56e865e8cbf7e6"
SIZE = 3912552
SLUG = "atlas-clarus-ci04c-yamato"
NAME = f"ATLAS_Clarus_CI04C_Yamato_WordPress_v{VERSION}.zip"

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def build(bundle, output):
    raw = bundle.read_bytes()
    check(len(raw) == SIZE and sha(raw) == PIN, "CI02 bundle identity mismatch")
    with zipfile.ZipFile(bundle) as z:
        check(z.testzip() is None, "bundle CRC")
        m = json.loads(z.read("atlas-clarus-browser-bundle/BUNDLE_MANIFEST.json"))
        check(m["version"] == BUNDLE and m["deployment_allowed"] is False, "candidate manifest")
    payload = b"<?php\nif (!defined('ABSPATH')) { exit; }\nreturn '" + base64.b64encode(raw) + b"';\n"
    wrapper = (HERE / "atlas-clarus-ci04c-yamato.php").read_bytes()
    check(PIN.encode() in wrapper and str(SIZE).encode() in wrapper, "wrapper pin mismatch")
    files = {"atlas-clarus-ci04c-yamato.php": wrapper, "payload.php": payload,
             "readme.txt": (HERE / "INSTALL.md").read_bytes()}
    output.mkdir(parents=True, exist_ok=True)
    target = output / NAME
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(SLUG + "/" + name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(target) as z:
        check(z.testzip() is None, "installer CRC")
        check(set(z.namelist()) == {SLUG + "/" + n for n in files}, "unexpected installer members")
        check(base64.b64decode(z.read(SLUG + "/payload.php").split(b"return '", 1)[1].split(b"';", 1)[0], validate=True) == raw, "embedded ZIP altered")
    return target

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    a = parser.parse_args()
    target = build(a.bundle, a.output_dir)
    first = target.read_bytes()
    repeat = build(a.bundle, a.output_dir).read_bytes()
    check(first == repeat, "installer not reproducible")
    report = {"status": "PASS_REPRODUCIBLE_YAMATO_STAGING_INSTALLER_BUILD", "plugin": SLUG,
              "plugin_version": VERSION, "bundle_version": BUNDLE, "bundle_sha256": PIN,
              "bundle_size": SIZE, "installer_sha256": sha(first),
              "installer_size": len(first), "public_deployment": False, "runtime_storage_scope": "YAMATO_CI04B_NAMESPACED", "staging_guard": "EXACT_URL_AND_TABLE_PREFIX",
              "real_wordpress_installation": "NOT_TESTED", "installer_publication": "NONE"}
    (a.output_dir / "installer-evidence.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
