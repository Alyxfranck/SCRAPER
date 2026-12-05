# Website Inspector Suite

A Docker-based suite of web analysis tools, orchestrated by a single Python
CLI. Each tool runs in its own container so dependencies never conflict and
failures are isolated.

## ⚠️ Legal notice

**Only scan domains you own or have explicit written permission to test.**
Aggressive tools (port scans, fuzzers, vulnerability scanners, credential
brute-forcing) can disrupt services, trigger security alerts/WAF bans, or
violate computer-misuse laws if run against systems you don't control. This
suite enforces an allowlist (`scope.txt`) and an explicit confirmation flag
before any aggressive tool runs, but that is a safety net, not a legal
substitute for authorization.

## Tiers

### Passive (run by default, no authorization required)
| Tool | What it does |
|---|---|
| `headers` | HTTP response + security header analysis |
| `dns_whois` | DNS records (A/AAAA/MX/NS/TXT) and WHOIS |
| `techfingerprint` | Technology/CMS/framework fingerprinting (webanalyze) |
| `linkcheck` | Broken link crawl (shallow, rate-limited) |
| `tls` | TLS/cert/cipher inspection (testssl.sh) |
| `playwright` | Headless browser screenshot, console + network capture |
| `lighthouse` | Performance, accessibility, SEO, best-practices audit |

### Aggressive (requires scope allowlist + `--i-have-authorization`)
| Tool | What it does |
|---|---|
| `nmap` | Port scan + NSE vuln/service scripts |
| `ffuf` | Directory/file brute-force fuzzing |
| `nuclei` | CVE/misconfiguration template scanning |
| `nikto` | Web server scanner (dangerous files, outdated software) |
| `sqlmap` | SQL injection detection (and exploitation if confirmed) |
| `dalfox` | Reflected/DOM XSS fuzzing |
| `wapiti` | Black-box fuzzing for injection/XSS/misconfig |
| `amass` | Active subdomain enumeration (brute force + resolution) |
| `zap` | OWASP ZAP full/active scan (run via its own CLI, see below) |

### Extremely aggressive (separate `bruteforce` profile, never run by default)
| Tool | What it does |
|---|---|
| `hydra` | Credential brute-forcing. Requires you to mount your own `userlist`/`passlist` files under `./wordlists/`; refuses to run with any built-in defaults. |

## Setup

```bash
cd website-inspector
cp scope.txt scope.txt.bak   # review and edit
echo "example.com" >> scope.txt   # only domains you're authorized to actively test
docker compose build
```

## Usage

```bash
# Passive scan (default, no authorization flag needed)
python3 inspector.py example.com

# Specific tools only
python3 inspector.py example.com --tools headers,tls,dns_whois

# All aggressive tools (requires scope.txt entry + flag)
python3 inspector.py example.com --aggressive --i-have-authorization

# Everything
python3 inspector.py example.com --all --i-have-authorization
```

Results are written to `data/<domain>/<timestamp>/`, including each tool's raw
output, a `<tool>.log` file, and a merged `report.json` summary.

### Running ZAP

ZAP is driven through its own packaged scripts rather than a single argument,
so run it directly:

```bash
docker compose --profile aggressive run --rm zap zap-baseline.py -t https://example.com -J /zap/wrk/zap.json
# active/full scan (more aggressive):
docker compose --profile aggressive run --rm zap zap-full-scan.py -t https://example.com -J /zap/wrk/zap.json
```

### Running Hydra

```bash
# place userlist/passlist under ./wordlists/ first
docker compose --profile bruteforce run --rm hydra example.com http-post-form \
  /wordlists/users.txt /wordlists/passwords.txt
```

## Design notes

* Every tool builds from a minimal Dockerfile; no shared "kitchen sink" image.
* Containers only mount `./data` (and `./wordlists` for hydra/ffuf) — no
  access to the rest of the host filesystem.
* All containers share a dedicated bridge network (`inspector`), not host
  networking.
* `scope.txt` is the single source of truth for what may be actively tested;
  `inspector.py` refuses to run aggressive tools against anything not listed.
* Add new tools by creating `tools/<name>/Dockerfile` (+ entrypoint) and
  registering the service in `docker-compose.yml` and `inspector.py`.
