# BlackBox Range

A self-contained, intentionally vulnerable **attack-chain lab**. You play an authorized
red-teamer against *BlackBox Corp*, a fake data-security company, and work the full kill chain:

```
OSINT → recon → enumeration → initial access → credential discovery
      → lateral movement → privilege escalation → sensitive-data access → report
```

Built to exercise a specific toolset end-to-end, to validate the **Aegis Scanner** against a
known-vulnerable target, and to hide **15 CTF flags** at varying difficulty across the chain.

---

## ⚠️ Safety / rules of engagement

- **Never expose this to the public internet.** Every service here is deliberately exploitable;
  a public deployment gets hijacked and can be used to attack others. All ports bind to
  `127.0.0.1` only — keep it that way, or run it on an isolated/host-only VM.
- **Only attack this lab.** These techniques are legal here because you own the target.
- This repo is *source-hosted* on GitHub (like DVWA / Juice Shop): people clone it and run it
  locally. GitHub itself does **not** run it.

## Quickstart

```bash
git clone <your-repo-url> blackbox && cd blackbox
docker compose up --build -d
docker compose ps
```

| Host | URL / reach | Role |
|------|-------------|------|
| `web` (172.30.0.10) | http://localhost:8080 | Main web target — stages 1–4, 7 |
| `db` (172.30.0.11)  | localhost:3306 (MySQL 5.7) | SQLi backend / recon target |
| `legacy` (172.30.0.20) | http://localhost:8091 | Apache 2.4.49, CVE-2021-41773 |
| `internal` (172.30.0.30) | **no host port** — pivot to it | lateral movement + privesc + loot |

> **Note:** `legacy` is mapped to host port **8091** (8081 was already in use on this host).
> FLAGS.md and older docs may still say 8081 — adjust the port when following them.

The `internal` box is intentionally **not** published to your host. You only reach it *after*
getting a foothold on `web` and pivoting across the `172.30.0.0/24` network — that's the point.

Tear down: `docker compose down -v`

## Tool → stage map

Every tool from the target skillset has a job here. Format: `stage-tool`.

**OSINT** — `osint-exiftool` (doc/image metadata), `osint-theharvester` (limited locally),
`osint-curl` (view-source), `osint-whatweb` (stack fingerprint)
**Recon** — `recon-nmap` (`-sV` across the subnet), `recon-ipsweeper` (your host-discovery script),
`recon-portscanner` (your TCP scanner), `recon-nslookup`
**Enumeration** — `enum-gobuster` (dirs/files: `/admin`, `/backup`, `/tools`),
`enum-whatweb`, `enum-nikto` *(new)*
**Scanning** — `scan-aegis` (your framework — automated first pass),
`scan-owaspzap` (baseline/active scan to compare against Aegis)
**Web app** — `web-burpsuite` (Repeater/Intruder/Decoder), `web-owaspzap` (proxy),
`web-sqlmap` *(new — automate the SQLi you find by hand)*
**Exploitation** — `exploit-metasploit` (`apache_normalize_path_rce` vs the legacy box),
`exploit-msfvenom` *(new — build reverse-shell payloads)*
**Credentials** — `cred-john` (crack dumped MD5s), `cred-hydra` (online brute of the login),
`cred-hashcat` *(new — GPU/rule-based cracking)*
**Traffic** — `traffic-wireshark` / `traffic-tcpdump` (sniff the plaintext HTTP/MySQL on the bridge)
**Pivoting** *(new whole category — see BLUEPRINT)* — `pivot-proxychains`, `pivot-chisel`,
`pivot-ligolo`, `pivot-ssh` (dynamic `-D` tunnels)
**Privesc** — `privesc-linpeas` *(new)*, `privesc-pspy` *(new)*, `privesc-gtfobins` (technique)

`ad-adripper`, `se-zphisher`, and `se-set` don't fit a web range — ADripper needs a Windows AD
lab (look at **GOAD**), and the SE tools target people, not this site. Practice those separately.

## Aegis vs OWASP ZAP — the validation exercise

This is your resume-grade deliverable:

1. Point **Aegis** at `http://localhost:8080` and `http://localhost:8081`. Expected hits: missing
   security headers, directory enum, spoofed old `Server`/`X-Powered-By`, MySQL 5.7 on 3306, and
   the Apache 2.4.49 CVE match on the legacy box.
2. Run **ZAP** (baseline then active) against the same targets.
3. Manually confirm each finding in **Burp** — record true positives, false positives, and misses.
4. Write it up (see `reports/REPORT_TEMPLATE.md`) with a **scanner-comparison appendix**: what
   Aegis caught that ZAP didn't and vice-versa. That table *is* your proof Aegis works.


## Scoreboard (flag tracker)

A standalone, additive service for tracking your own progress through the 16 flags
(FLAG-01 … FLAG-15 plus the CVE bonus). It is **not** part of the target — it does not
run any of the vulnerable code and is unrelated to the attack chain.

- **URL:** http://localhost:8090  (bound to `127.0.0.1` only, like everything else)
- **Container:** `blackbox-scoreboard` at `172.30.0.40` on the `corp` network
- **Submit flags as plaintext:** paste the flag string you found (e.g.
  `BLACKBOX{...}`, or the cracked password for FLAG-12) into the box and hit **Submit**.
  The app SHA-256s your input and compares it to `scoreboard/flags.json`, which stores
  **only hashes** — so that file is safe to commit without spoiling the CTF. A correct
  flag is timestamped; a wrong one just says "Incorrect" (it won't tell you which flag
  you were close to). Already-captured flags can't be re-submitted. FLAG-02 and
  FLAG-08 share the same string (the legacy Apache banner — FLAG-08 is that banner
  pulled via SSRF), so submitting it captures whichever of the two is still open.
- **Progress bar:** shows `N / 16 flags captured`, computed from the solves table.
- **Persistence:** progress lives in a sqlite file on the named volume `scoreboard-data`,
  so `docker compose down` (without `-v`) keeps your captures. `docker compose down -v`
  wipes them.
- **Reset button:** at the bottom of the page — clears all progress back to empty. To
  guard against fat-fingering, you must type the word `RESET` into the confirmation field
  before it submits. There's no other auth (this is a solo, localhost-only lab tool).

## Layout

```
docker-compose.yml   4-host lab network
web/                 Flask app (SQLi, XSS, IDOR, SSRF, cmd-inj, LFI, upload)  + baked flags
db/init.sql          seed users (crackable MD5), products, secret flag, feedback
legacy/              Apache 2.4.49 CVE-2021-41773 box
internal/            SSH box: credential reuse -> sudo privesc -> crown jewels
reports/             pentest report template
BLUEPRINT.md         full 9-stage design + what to build next + new tools to learn
FLAGS.md             SPOILERS — the answer key
```

Start with **BLUEPRINT.md**. Peek at **FLAGS.md** only when stuck.
