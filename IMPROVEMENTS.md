# BlackBox — Room for Improvement

An honest audit of the current build and a prioritized roadmap. The lab is a solid full-chain
starter; these are the things that make it more realistic, more complete, and more portfolio-worthy.

---

## A. Known gaps in the current build (fix these first)

1. **`/run?cmd=` is an unrealistic debug endpoint.** It hands you RCE with no exploitation. It's in
   there to make the walkthrough deterministic, but a "real" target wouldn't have it. **Harder mode:**
   delete the `/run` route and force RCE through the command-injection (`/tools`) or the
   upload-then-execute path only.
2. **FLAG-05 / FLAG-06 / FLAG-08 are behaviour-proven, not string-verifiable.** There's no baked
   token you can grep. Add an **"admin bot"**: a small headless-Chrome/requests loop that logs in as
   admin and visits `/feedback` and `/search` every 30s. When your stored/reflected XSS fires, have
   it exfil the admin cookie or post a unique flag — now those flags are real and demonstrate impact.
   For SSRF, add an internal-only endpoint (e.g. `http://172.30.0.20/internal/flag`) returning a
   dedicated `FLAG-08` string that is *only* reachable server-side.
3. **Cracking depends on the shipped wordlist.** `Winter2024!` isn't in rockyou. That's realistic,
   but document that the `wordlists/blackbox.txt` list stands in for "OSINT-derived guesses." Better:
   teach rule/mask attacks instead (`hashcat -m 0 -a 3 ?u?l?l?l?l?l?d?d?d?d?s`) so the crack is earned.
4. **The web foothold ships with `sshpass`/`ssh` pre-installed.** Convenient, but it short-circuits
   the pivot lesson. For a stricter lab, remove them and require the learner to tunnel
   (`chisel`/`ligolo-ng`) or upload a static SSH binary.
5. **Passwords are unsalted MD5.** Fast to crack (the point), but not modern. Add a second tier of
   users with bcrypt so the learner sees the difference between "instant" and "infeasible."
6. **No TLS anywhere.** Fine for the sniffing lesson (plaintext creds on the bridge), but add an
   HTTPS vhost with a weak/self-signed cert as a separate finding class.

---

## B. Missing vulnerability classes worth adding

Each is a self-contained learning exercise and broadens tool coverage:

- **Exposed `.git`** — `git init` inside a served directory, commit the source with a secret, then
  practise `git-dumper` + `trufflehog`. Classic real-world finding.
- **Weak/`alg:none` JWT** — an `/api/login` issuing a JWT; flaws: `alg:none`, weak HMAC secret,
  no expiry. Tooling: `jwt_tool`, Burp's JWT extensions.
- **XXE** — an XML import endpoint with external entities enabled → local file read / SSRF.
- **Insecure deserialization** — a Python `pickle` or PHP `unserialize` sink → RCE.
- **Mass assignment / privilege escalation via parameter** — a profile-update endpoint that lets you
  set `role=admin` in the POST body.
- **Race condition** — a "redeem coupon"/transfer endpoint vulnerable to TOCTOU (great with Burp
  Turbo Intruder).
- **Second-order SQLi** — payload stored in feedback, executed when an admin view renders it.
- **Open redirect + SSRF chain** — deepen the pivot.

Prioritize by what your target roles ask for: for OSCP-style prep, `.git`, XXE, and deserialization
give the most transfer.

---

## C. Deepen the network / pivot story

- **Second internal host reachable only via the first** (`172.30.0.31`) — forces double-pivoting and
  real `proxychains` chains, not a single SSH hop.
- **A Windows box** for `ad-adripper`. This range is Linux-only, so your AD tool has no target here.
  Stand up **GOAD (Game of Active Directory)** or a minimal Samba-AD DC container and point ADripper
  at it — that's where Kerberoast/AS-REP/BloodHound-path features actually get exercised.
- **Internal service on a non-standard port** to reward thorough `nmap`/your `portscanner`.
- **A cron job on `internal`** running a `jdoe`-writable script as root → an alternative privesc that
  `pspy` is designed to catch (right now `sudo -l` is the only route).

---

## D. Make it a proper training product

- **`make` targets / helper script** — `make up`, `make reset`, `make flags` (checks how many you've
  found) instead of raw compose commands.
- **A scoreboard container** — submit flags to a tiny web form that validates hashes and tracks
  progress/time. Turns solo practice into something you can share.
- **Difficulty toggles** via env vars — e.g. `EASY_MODE=1` keeps `/run`, `HARD_MODE=1` removes debug
  endpoints, enables WAF-style input filtering you must bypass.
- **A basic WAF/ModSecurity layer** on hard mode so payloads need encoding/obfuscation — teaches
  filter bypass, which mirrors real engagements.

---

## E. Blue-team / detection angle (big differentiator)

Most vulnerable labs only teach offense. Add the defensive half and you stand out:

- Ship the containers with **logging** (web access logs, auth logs, MySQL general log) and give the
  learner a task: "find your own attack in the logs."
- Add a lightweight **IDS (Suricata)** or **Wazuh** agent and write detection rules for the SQLi,
  the CVE exploit, and the SSH brute — then re-run your attack and confirm the alerts fire.
- Write **remediation branches**: a `patched` git branch where each vuln is fixed, so you can show
  before/after and prove you understand the fix, not just the exploit.

---

## F. Hygiene, docs, and portfolio polish

- **CI check** — a GitHub Action that builds the compose stack and asserts each container comes up
  healthy, so the repo never rots.
- **Architecture diagram** in the README (the 4-host network + attack path) — recruiters skim.
- **Per-vuln remediation notes** already belong in the report template; also add them inline as code
  comments so the repo teaches the fix.
- **A short demo GIF/asciinema** of one full chain (OSINT → root) at the top of the README.
- **Licence + disclaimer** file stating "intentionally vulnerable, lab use only" — professional and
  covers you.
- **Tag releases** (`v0.1`, `v0.2`…) as you add vuln classes, mirroring how you version ADripper.

---

## Suggested order

1. Section A (fix the honesty gaps) — quick, makes the lab credible.
2. Add 2–3 items from B that match your target job descriptions.
3. Section E (detection) — the differentiator that turns this from "another DVWA clone" into a
   red-**and**-blue portfolio piece.
4. GOAD/AD box (C) so ADripper finally has a home.
5. Polish (D, F) once the content is solid.
