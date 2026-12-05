#!/usr/bin/env python3
"""Build a separate, non-deployable ACMS navigation candidate from pinned RC28."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "0.2.0-rc28-source-provenance"
VERSION = "0.2.1-rc1-acms-navigation"
BASE_SHA = "79a7b9a3df20d0ba6e2620b1d16d39316cce5d2c8534b622d7260fe896da12d8"
BASE_SIZE = 3912275
MASTER = "8283ab91b10f89ac758d09ecf5fb4d6343536600a06dd468b1cc1ecf4ec747c4"
PREFIX = "atlas-clarus-browser-bundle/"
ANCHOR = b'<div class="actions"><a class="button primary" href="#library">Open the library</a><a class="button" href="#workflows">Explore workflows</a></div>'
URL = "https://arbe-lambda-star.com/atlas-clarus-acms/"
LINK = ('\n        <p class="boundary"><a href="' + URL +
        '" target="_blank" rel="noopener noreferrer">Open ACMS · Spectral colour creation (online)</a>. '
        'Optional external navigation; the offline master library remains unchanged. '
        'No colour, spectrum, recipe or ICC data is sent by this link.</p>').encode("utf-8")
OLD_LABEL = ('<span id="version">v' + BASE + '</span>').encode()
NEW_LABEL = ('<span id="version">v' + VERSION + '</span>').encode()
CHANGED = {"index.html", "BUNDLE_MANIFEST.json", "SHA256SUMS.txt"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_package(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(z.testzip() is None, "ZIP CRC failure")
        require(len(names) == len(set(names)), "duplicate ZIP members")
        require(all(n.startswith(PREFIX) and not n.endswith("/") and
                    ".." not in Path(n).parts for n in names), "unexpected ZIP path")
        return {n[len(PREFIX):]: z.read(n) for n in names}

def sums(files):
    return "".join(f"{sha(files[n])}  {n}\n" for n in sorted(files)
                   if n != "SHA256SUMS.txt").encode()

def check_sums(files):
    require(files["SHA256SUMS.txt"] == sums(files), "member checksums differ")

def derive(base_path, out):
    raw = base_path.read_bytes()
    require(len(raw) == BASE_SIZE and sha(raw) == BASE_SHA, "RC28 identity mismatch")
    old = read_package(base_path)
    check_sums(old)
    manifest = json.loads(old["BUNDLE_MANIFEST.json"])
    require(manifest["version"] == BASE and manifest["master_sha256"] == MASTER
            and manifest["master_rows"] == 13283, "RC28 master/version mismatch")
    html = old["index.html"]
    require(html.count(ANCHOR) == 1 and html.count(OLD_LABEL) == 1,
            "unique insertion/version anchor missing")
    require(URL.encode() not in html, "ACMS link already present")
    new = dict(old)
    new["index.html"] = html.replace(ANCHOR, ANCHOR + LINK, 1).replace(OLD_LABEL, NEW_LABEL, 1)
    manifest.update({
        "version": VERSION,
        "status": "ACMS_NAVIGATION_RESEARCH_CANDIDATE",
        "deployment_allowed": False,
        "base_bundle_version": BASE,
        "base_bundle_sha256": BASE_SHA,
        "base_bundle_size": BASE_SIZE,
        "acms_navigation": {
            "url": URL, "mode": "OPTIONAL_EXTERNAL_LINK",
            "data_handoff": "NONE", "live_acceptance": "NOT_TESTED",
            "public_release": "NOT_AUTHORIZED"
        }
    })
    new["BUNDLE_MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    new["SHA256SUMS.txt"] = sums(new)
    require(set(old) == set(new), "archive member list changed")
    require({n for n in old if old[n] != new[n]} == CHANGED, "unexpected payload change")
    require(new["index.html"].replace(ANCHOR + LINK, ANCHOR, 1).replace(NEW_LABEL, OLD_LABEL, 1) == html,
            "HTML changed outside navigation and version")
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"ATLAS_Clarus_Browser_Bundle_v{VERSION}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(new):
            info = zipfile.ZipInfo(PREFIX + name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, new[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    actual = read_package(target)
    require(actual == new, "candidate ZIP content mismatch")
    check_sums(actual)
    require(sha(base_path.read_bytes()) == BASE_SHA, "base ZIP mutated")
    return target, len(old) - len(CHANGED)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    with tempfile.TemporaryDirectory(prefix="ube11-ci02-") as tmp:
        root = Path(tmp)
        results = []
        for n in (1, 2):
            base_out = root / f"base-{n}"
            subprocess.run([sys.executable, str(ROOT / "browser-bundle/build_bundle.py"),
                            "--output-dir", str(base_out)], cwd=ROOT, check=True)
            base = base_out / f"ATLAS_Clarus_Browser_Bundle_v{BASE}.zip"
            results.append(derive(base, output if n == 1 else root / "candidate-repeat"))
        (candidate, unchanged), (repeat, unchanged_repeat) = results
        require(candidate.read_bytes() == repeat.read_bytes() and unchanged == unchanged_repeat,
                "candidate is not reproducible")
        report = {
            "status": "PASS_REPRODUCIBLE_NAVIGATION_CANDIDATE",
            "version": VERSION, "base_version": BASE, "base_sha256": BASE_SHA,
            "base_size": BASE_SIZE, "master_sha256": MASTER, "master_rows": 13283,
            "candidate_sha256": sha(candidate.read_bytes()), "candidate_size": candidate.stat().st_size,
            "changed_members": sorted(CHANGED), "unchanged_members": unchanged,
            "candidate_reproducibility": "PASS", "embedded_checksums": "PASS",
            "navigation_url": URL, "data_handoff": "NONE",
            "live_navigation_acceptance": "NOT_TESTED",
            "wordpress_candidate": "NOT_BUILT",
            "deployment_allowed": False
        }
        (output / "evidence.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
