#!/usr/bin/env python3
"""
Website Inspector Suite orchestrator.

Runs passive and (optionally) aggressive web analysis tools, each in its own
Docker container via `docker compose run`, and writes results under
./data/<domain>/<timestamp>/.

Usage:
  python3 inspector.py <url> --tools headers,dns_whois,tls
  python3 inspector.py <url> --passive
  python3 inspector.py <url> --aggressive --i-have-authorization
  python3 inspector.py <url> --all --i-have-authorization
"""
import argparse
import fnmatch
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SCOPE_FILE = ROOT / "scope.txt"
DATA_DIR = ROOT / "data"

PASSIVE_TOOLS = [
    "headers",
    "dns_whois",
    "techfingerprint",
    "linkcheck",
    "tls",
    "playwright",
    "lighthouse",
]

AGGRESSIVE_TOOLS = [
    "nmap",
    "ffuf",
    "nuclei",
    "nikto",
    "sqlmap",
    "dalfox",
    "wapiti",
    "amass",
]
# zap and hydra are handled separately: zap needs its own CLI flags/image,
# hydra needs userlist/passlist and the "bruteforce" profile.

# Per-tool timeout overrides (seconds). Default is 300s; crawling/fuzzing
# tools and ones that may probe non-responsive ports get more headroom.
TOOL_TIMEOUTS = {
    "linkcheck": 180,
    "lighthouse": 180,
    "playwright": 120,
    "tls": 200,
    "nmap": 300,
    "ffuf": 330,
    "nuclei": 300,
    "sqlmap": 300,
    "wapiti": 300,
    "amass": 360,
}


def normalize_target(raw: str) -> str:
    if "://" not in raw:
        raw = "http://" + raw
    return raw


def domain_of(target: str) -> str:
    return urlparse(target).hostname or target


def load_scope() -> list:
    if not SCOPE_FILE.exists():
        return []
    lines = []
    for line in SCOPE_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            lines.append(line)
    return lines


def in_scope(domain: str, scope: list) -> bool:
    return any(fnmatch.fnmatch(domain, pattern) for pattern in scope)


def run_tool(service: str, target: str, out_dir: Path, profile: str = None, extra_args=None, timeout: int = 300):
    container_data = "/data" if service != "zap" else "/zap/wrk"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["docker", "compose"]
    if profile:
        cmd += ["--profile", profile]
    cmd += ["run", "--rm", "-v", f"{out_dir}:{container_data}", service, target]
    if extra_args:
        cmd += extra_args

    print(f"\n==> running {service} against {target} (timeout {timeout}s)")
    try:
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        stdout, stderr, returncode = result.stdout, result.stderr, result.returncode
        status = "ok" if returncode == 0 else f"exit {returncode}"
    except subprocess.TimeoutExpired as exc:
        # `docker compose run` leaves the container running server-side even
        # after the local CLI process is killed, so clean it up explicitly.
        subprocess.run(["docker", "compose", "kill", service], cwd=ROOT, capture_output=True, text=True)
        subprocess.run(["docker", "compose", "rm", "-f", service], cwd=ROOT, capture_output=True, text=True)
        stdout = (exc.stdout or b"").decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        returncode = None
        status = f"timed out after {timeout}s (container killed)"

    log_path = out_dir / f"{service}.log"
    log_path.write_text(stdout + "\n" + stderr)
    print(f"    {service}: {status} (log: {log_path.relative_to(ROOT)})")
    return returncode == 0


def merge_report(out_dir: Path, target: str, ran: list):
    report = {"target": target, "generated_at": datetime.now(timezone.utc).isoformat(), "tools": {}}
    for name in ran:
        for candidate in [f"{name}.json", f"{name}.jsonl", f"{name}.csv", f"{name}.txt", f"{name}.xml"]:
            path = out_dir / candidate
            if path.exists():
                report["tools"][name] = {"output_file": candidate}
                break
        else:
            report["tools"][name] = {"output_file": None}
    report_path = out_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2))
    print(f"\nSummary written to {report_path.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser(description="Website inspector suite orchestrator")
    parser.add_argument("target", help="URL or domain to inspect")
    parser.add_argument("--tools", help="comma-separated list of tools to run")
    parser.add_argument("--passive", action="store_true", help="run all passive tools")
    parser.add_argument("--aggressive", action="store_true", help="run all aggressive tools")
    parser.add_argument("--all", action="store_true", help="run passive + aggressive tools")
    parser.add_argument("--i-have-authorization", action="store_true",
                         help="required to run aggressive tools; confirms you are authorized to actively test the target")
    args = parser.parse_args()

    target = normalize_target(args.target)
    domain = domain_of(target)

    if args.tools:
        tools = [t.strip() for t in args.tools.split(",") if t.strip()]
    elif args.all:
        tools = PASSIVE_TOOLS + AGGRESSIVE_TOOLS
    elif args.aggressive:
        tools = AGGRESSIVE_TOOLS
    else:
        tools = PASSIVE_TOOLS

    wants_aggressive = any(t in AGGRESSIVE_TOOLS for t in tools)
    if wants_aggressive:
        scope = load_scope()
        if not in_scope(domain, scope):
            sys.exit(
                f"Refusing to run aggressive tools against '{domain}': not listed in scope.txt.\n"
                "Add it to scope.txt only if you own this target or have written permission to actively test it."
            )
        if not args.i_have_authorization:
            sys.exit(
                "Aggressive tools require --i-have-authorization to confirm you are authorized "
                "to actively scan this target."
            )

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = DATA_DIR / domain / timestamp
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Target: {target}\nOutput: {out_dir.relative_to(ROOT)}")

    ran = []
    for tool in tools:
        profile = "aggressive" if tool in AGGRESSIVE_TOOLS else None
        run_tool(tool, target, out_dir, profile=profile, timeout=TOOL_TIMEOUTS.get(tool, 300))
        ran.append(tool)

    merge_report(out_dir, target, ran)


if __name__ == "__main__":
    main()
