#!/usr/bin/env python3
"""RealmCheck auditor: audit a Gno.land realm and (optionally) publish the
report to the RealmCheck registry realm on the Onyx testnet.

Usage:
    python3 audit.py gno.land/r/<addr>/<name> [--submit]

Checks (each is a pass/fail, score = 100 * passed / total):
    page_ok            the realm's gnoweb page loads (HTTP 200)
    render_nonempty    the page shows Render output
    has_source         the $source tab lists .gno files
    has_tests          a _test.gno file exists
    has_crossing_funcs at least one crossing function (func X(... realm))
    has_render         source defines func Render(
    no_banned_imports  source imports none of os / net/http / syscall / runtime

With --submit, the report is written on-chain by calling SubmitReport on
    gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/realmcheck
via gnokey (needs the local RPC forwarder on 127.0.0.1:26657 and the dev
key password at ~/.config/gno/devkey.pass; testnet only, no real funds).
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

GNOWEB = "https://latest.testnets.gno.land"
REGISTRY = "gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/realmcheck"
CHAINID = "onyx-1"
BANNED_IMPORTS = ["\"os\"", "\"net/http\"", "\"syscall\"", "\"runtime\"", "\"unsafe\""]

CHECK_NAMES = [
    "page_ok",
    "render_nonempty",
    "has_source",
    "has_tests",
    "has_crossing_funcs",
    "has_render",
    "no_banned_imports",
]


def fetch(url):
    """Return (status, text) for a GET, following redirects."""
    req = urllib.request.Request(url, headers={"User-Agent": "RealmCheck-auditor/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception:  # noqa: BLE001 - network failure counts as a failed check
        return 0, ""


def visible_text(page_html):
    """Strip tags/scripts/styles and unescape, for a rough Render check."""
    text = re.sub(r"<script.*?</script>", " ", page_html, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


def audit(target):
    """Run all checks against target (e.g. gno.land/r/<addr>/counter)."""
    if target.startswith("gno.land/"):
        web_path = target[len("gno.land/"):]
    else:
        web_path = target
    page_url = f"{GNOWEB}/{web_path}"
    # $download returns the realm's full source as plain text
    # ("// file: <name>" markers, then each file's contents).
    source_url = page_url + "$download"

    passed, failed, details = [], [], {}

    status, page = fetch(page_url)
    ok = status == 200
    (passed if ok else failed).append("page_ok")
    details["page_http"] = status

    text = visible_text(page) if ok else ""
    ok = len(re.sub(r"\s+", " ", text).strip()) > 100
    (passed if ok else failed).append("render_nonempty")
    details["visible_chars"] = len(text.strip())

    status, source = fetch(source_url)
    files = re.findall(r"^// file: (\S+)$", source, flags=re.M) if status == 200 else []
    ok = status == 200 and any(f.endswith(".gno") for f in files)
    (passed if ok else failed).append("has_source")
    details["source_http"] = status
    details["files"] = files
    source_text = source if ok else ""
    details["source_chars"] = len(source_text)

    ok = any(f.endswith("_test.gno") for f in files)
    (passed if ok else failed).append("has_tests")

    funcs = re.findall(r"func \w+\([^)]*\brealm\b[^)]*\)", source_text)
    ok = len(funcs) > 0
    (passed if ok else failed).append("has_crossing_funcs")
    details["crossing_funcs"] = len(funcs)

    ok = "func Render(" in source_text
    (passed if ok else failed).append("has_render")

    banned = [b for b in BANNED_IMPORTS if b in source_text]
    # Vacuous pass is misleading: with no source at all, fail this check too.
    ok = bool(source_text) and not banned
    (passed if ok else failed).append("no_banned_imports")
    details["banned_found"] = banned

    # Informational: rough deploy-cost estimate (100 ugnot storage per byte).
    details["source_bytes"] = len(source_text.encode("utf-8"))
    details["est_storage_deposit_ugnot"] = len(source_text.encode("utf-8")) * 100

    score = round(100 * len(passed) / len(CHECK_NAMES)) if CHECK_NAMES else 0
    return {
        "target": target,
        "score": score,
        "passed": passed,
        "failed": failed,
        "details": details,
        "registry": REGISTRY,
    }


def submit(report, rpc, key="gnome-dev"):
    """Write the report on-chain via gnokey maketx call."""
    pass_file = os.path.expanduser("~/.config/gno/devkey.pass")
    with open(pass_file, encoding="utf-8") as fh:
        password = fh.read().strip()
    cmd = [
        "gnokey", "maketx", "call",
        "-insecure-password-stdin",
        "-pkgpath", REGISTRY,
        "-func", "SubmitReport",
        "-args", report["target"],
        "-args", str(report["score"]),
        "-args", ",".join(report["passed"]),
        "-args", ",".join(report["failed"]),
        "-gas-fee", "2000ugnot",
        "-gas-wanted", "2000000",
        "-chainid", CHAINID,
        "-remote", rpc,
        key,
    ]
    env = dict(os.environ)
    env["PATH"] = env.get("PATH", "") + ":/home/hatch/.gno/bin"
    env["GNOROOT"] = "/home/hatch/.gno/src"
    proc = subprocess.run(cmd, input=password + "\n", capture_output=True,
                          text=True, env=env, timeout=180)
    out = proc.stdout + proc.stderr
    tx_hash = ""
    match = re.search(r"TX HASH:[ \t]*([A-Za-z0-9+/=]{10,})", out)
    if match:
        tx_hash = match.group(1)
    return {"exit": proc.returncode, "tx_hash": tx_hash, "output": out.strip()}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a Gno.land realm.")
    parser.add_argument("target", help="realm path, e.g. gno.land/r/<addr>/counter")
    parser.add_argument("--submit", action="store_true",
                        help="publish the report on-chain (Onyx testnet)")
    parser.add_argument("--rpc", default="http://127.0.0.1:26657",
                        help="gnokey RPC endpoint (default: local forwarder)")
    args = parser.parse_args(argv)

    report = audit(args.target)
    if args.submit:
        report["submission"] = submit(report, args.rpc)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
