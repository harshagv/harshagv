<!--
================================================================================
  README — harshagv · Cloud Cyber Enigma v3.4
  Palette   #050B12 → #07131A → #090D1E navy canvas · #39FF88 green accent
            #F8FAFC white text · #A4B4C4 subtle · #64748B muted   (src/scripts/theme.py)
  Static    src/banner/{hero,footer}.svg · src/imgs/{focus,stack}.svg · src/imgs/certs/*.svg
            ← python src/scripts/build_static.py
  Live      hero (status bar) · stats · heatmap · writing-N · snake on the `output` branch
            ← .github/workflows/snake.yml (every 6h + on push)
  Themes    every card has a -light.svg twin, picked via <picture> on GitHub's light theme
  Writing   the WRITING block below is rewritten by the workflow from the Medium feed
  Every image is self-hosted: no third-party render services to go down.
================================================================================
-->

<a href="https://harshagv.me">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/hero-light.svg" />
    <img src="https://raw.githubusercontent.com/harshagv/harshagv/output/hero.svg" width="100%" alt="Terminal banner. $ whoami → harsha g v. $ cat ./role → Cloud Security Engineer · DevSecOps SME · Zero Trust Advocate · Application Security Engineer. I build secure cloud systems that withstand threats. Live status bar: last push, streak and latest post." />
  </picture>
</a>

<p align="center">
  <a href="https://www.linkedin.com/in/harshagv/"><img src="https://img.shields.io/badge/LinkedIn-081520?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0iIzM5RkY4OCIgZD0iTTIwLjQ0NyAyMC40NTJoLTMuNTU0di01LjU2OWMwLTEuMzI4LS4wMjctMy4wMzctMS44NTItMy4wMzctMS44NTMgMC0yLjEzNiAxLjQ0NS0yLjEzNiAyLjkzOXY1LjY2N0g5LjM1MVY5aDMuNDE0djEuNTYxaC4wNDZjLjQ3Ny0uOSAxLjYzNy0xLjg1IDMuMzctMS44NSAzLjYwMSAwIDQuMjY3IDIuMzcgNC4yNjcgNS40NTV2Ni4yODZ6TTUuMzM3IDcuNDMzYy0xLjE0NCAwLTIuMDYzLS45MjYtMi4wNjMtMi4wNjUgMC0xLjEzOC45Mi0yLjA2MyAyLjA2My0yLjA2MyAxLjE0IDAgMi4wNjQuOTI1IDIuMDY0IDIuMDYzIDAgMS4xMzktLjkyNSAyLjA2NS0yLjA2NCAyLjA2NXptMS43ODIgMTMuMDE5SDMuNTU1VjloMy41NjR2MTEuNDUyek0yMi4yMjUgMEgxLjc3MUMuNzkyIDAgMCAuNzc0IDAgMS43Mjl2MjAuNTQyQzAgMjMuMjI3Ljc5MiAyNCAxLjc3MSAyNGgyMC40NTFDMjMuMiAyNCAyNCAyMy4yMjcgMjQgMjIuMjcxVjEuNzI5QzI0IC43NzQgMjMuMiAwIDIyLjIyMiAwaC4wMDN6Ii8%2BPC9zdmc%2B" alt="LinkedIn" /></a>
  <a href="https://harshagv.me"><img src="https://img.shields.io/badge/Website-081520?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMzlGRjg4IiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEyIDJsOCAzLjJWMTFjMCA1LTMuNCA5LjMtOCAxMS00LjYtMS43LTgtNi04LTExVjUuMnoiLz48cGF0aCBmaWxsPSJub25lIiBzdHJva2U9IiMzOUZGODgiIHN0cm9rZS13aWR0aD0iMi4yIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik04LjUgMTJsMi41IDIuNSA0LjUtNSIvPjwvc3ZnPg%3D%3D" alt="harshagv.me" /></a>
  <a href="https://medium.com/@harshagv"><img src="https://img.shields.io/badge/Medium-081520?style=for-the-badge&logo=medium&logoColor=39FF88" alt="Medium" /></a>
  <a href="https://x.com/harsha_gv"><img src="https://img.shields.io/badge/X-081520?style=for-the-badge&logo=x&logoColor=39FF88" alt="X (Twitter)" /></a>
  <br/>
  <a href="https://www.credly.com/users/harshagv/badges"><img src="https://img.shields.io/badge/Credly-081520?style=for-the-badge&logo=credly&logoColor=39FF88" alt="Credly" /></a>
  <a href="https://builder.aws.com/community/@harshagv"><img src="https://img.shields.io/badge/AWS%20Builder-081520?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMzlGRjg4IiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTYuNSAxOWE0LjUgNC41IDAgMCAxLS40Mi04Ljk4QTYgNiAwIDAgMSAxNy43IDguNiA0LjUgNC41IDAgMCAxIDE4IDE5SDYuNXoiLz48L3N2Zz4%3D" alt="AWS Builder" /></a>
  <a href="https://stackoverflow.com/users/10053482/harsha-g-v"><img src="https://img.shields.io/badge/Stack%20Overflow-081520?style=for-the-badge&logo=stackoverflow&logoColor=39FF88" alt="Stack Overflow" /></a>
  <a href="https://leetcode.com/harsha_gv/"><img src="https://img.shields.io/badge/LeetCode-081520?style=for-the-badge&logo=leetcode&logoColor=39FF88" alt="LeetCode" /></a>
</p>

<p align="center">
  <a href="#about"><kbd>~/about</kbd></a> ·
  <a href="#exploring"><kbd>~/exploring</kbd></a> ·
  <a href="#agents"><kbd>~/agents</kbd></a> ·
  <a href="#stack"><kbd>~/stack</kbd></a> ·
  <a href="#credentials"><kbd>~/credentials</kbd></a> ·
  <a href="#writing"><kbd>~/writing</kbd></a> ·
  <a href="#activity"><kbd>~/activity</kbd></a>
</p>

### `~/about`
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

Years in the digital trenches of **FinTech, crypto and banking**, hardening multi-cloud **(AWS / Azure)** and containerized platforms. I specialize in **Kubernetes security**, **secure SDLC enablement**, and building a pragmatic security posture from the ground up that stays resilient under adversarial pressure.

> **Mission** — fortify organizations and keep them digitally resilient in an ever-evolving threat landscape.

<a name="exploring"></a>
### `~/exploring` &nbsp;<sub>next-generation cloud-native security</sub>
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/focus-light.svg" />
  <img src="src/imgs/focus.svg" width="100%" alt="Currently exploring: eBPF for runtime defense · Agentic AI for autonomous response · PQC + FHE for post-quantum privacy · Blockchain for immutable audit trails." />
</picture>

<a name="agents"></a>
### `~/agents --supervised` &nbsp;<sub>autonomous where it's safe, accountable where it matters</sub>
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

Five systems I designed and built end to end: four multi-agent platforms and one self-updating open dataset. They scan, patch, deceive, attack, record and draft, and none of them signs off its own work. A site owner, an independent QA team, a passing re-test, an official source or a qualified accountant has the final say.

<a href="https://patchwarden.harshagv.me"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-patchwarden-light.svg?v=2" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-patchwarden.svg?v=2" width="100%" alt="Patchwarden: five agents that find, fix and watch PHP sites exposed to PHP2Shell; the site owner approves every change." /></picture></a>
<p align="right"><a href="https://patchwarden.harshagv.me"><kbd>↗ patchwarden.harshagv.me</kbd></a> <a href="https://github.com/harshagv/patchwarden"><kbd>&lt;/&gt; source</kbd></a></p>

<a href="https://artex-mirage.harshagv.me"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-artex-mirage-light.svg" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-artex-mirage.svg" width="100%" alt="ARTEX Mirage: autonomous cyber deception and adversarial security validation. Deceive. Detect. Challenge. Harden. Honeypots, simulated attacks on an isolated lab, and independent QA that no team can bypass." /></picture></a>
<p align="right"><a href="https://artex-mirage.harshagv.me"><kbd>↗ artex-mirage.harshagv.me</kbd></a> <a href="https://github.com/harshagv/artex-mirage"><kbd>&lt;/&gt; source</kbd></a></p>

<a href="https://cerberus-warden.harshagv.me"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-cerberus-warden-light.svg" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-cerberus-warden.svg" width="100%" alt="Cerberus Warden: three heads, one gate. A model-agnostic, three-team multi-agent system that turns a coding agent into an authorization-first security-validation platform: emulate, exploit, remediate, re-test, in scope and fully audited." /></picture></a>
<p align="right"><a href="https://cerberus-warden.harshagv.me"><kbd>↗ cerberus-warden.harshagv.me</kbd></a> <a href="https://github.com/harshagv/cerberus-warden"><kbd>&lt;/&gt; source</kbd></a></p>

<a href="https://cyber-incident-ledger.harshagv.me"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-cyber-incident-ledger-light.svg" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-cyber-incident-ledger.svg" width="100%" alt="Cyber Incident Ledger: every major cyber incident, sourced. An open, sourced record of major cybersecurity incidents. Data CC BY 4.0, code MIT." /></picture></a>
<p align="right"><a href="https://cyber-incident-ledger.harshagv.me"><kbd>↗ cyber-incident-ledger.harshagv.me</kbd></a> <a href="https://github.com/harshagv/cyber-incident-ledger"><kbd>&lt;/&gt; source</kbd></a></p>

<a href="https://lodgr.harshagv.me"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-lodgr-light.svg?v=2" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/project-a-lodgr.svg?v=2" width="100%" alt="Lodgr: eight agents that prepare work for CA and CPA practices; a qualified human signs every draft." /></picture></a>
<p align="right"><a href="https://lodgr.harshagv.me"><kbd>↗ lodgr.harshagv.me</kbd></a> <a href="https://github.com/harshagv/lodgr"><kbd>&lt;/&gt; source</kbd></a></p>


### `~/stack`
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/stack-light.svg" />
  <img src="src/imgs/stack.svg" width="100%" alt="Tech stack grouped by function. Cloud & Platform: AWS, Azure, Kubernetes, Docker, Terraform, Cloudflare. Identity & Secrets: Teleport, Entra ID, Duo, HashiCorp Vault, Jamf, Intune. DevSecOps & AppSec: Snyk, Trivy, Checkov, GitHub Advanced Security, SonarQube, Azure DevOps, GitHub Actions, Burp Suite, OWASP ZAP. Cloud & Container Security: Falco, StackRox, AWS Security Hub, GuardDuty, Defender for Cloud, Aqua Security. Detection & Response: CrowdStrike, SentinelOne, Splunk, ELK Stack, Microsoft Sentinel, Wazuh, Zscaler, Tenable Nessus. Observability: Datadog, Prometheus, Grafana. Languages: Python, Go, Bash." />
</picture>

### `~/credentials`
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

<table>
  <tr>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/aws-security-light.svg" /><img src="src/imgs/certs/aws-security.svg" width="44" height="44" align="left" alt="verified" /></picture><code>AWS</code>&nbsp; <a href="https://www.credly.com/badges/caa35793-d064-49be-8509-94685b90b26e"><b>Security — Specialty</b></a><br/><sub>Amazon Web Services</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/aws-sa-pro-light.svg" /><img src="src/imgs/certs/aws-sa-pro.svg" width="44" height="44" align="left" alt="verified" /></picture><code>AWS</code>&nbsp; <a href="https://www.credly.com/badges/70f4c532-01b6-41fc-85cd-05be931b6d67"><b>Solutions Architect — Professional</b></a><br/><sub>Amazon Web Services</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/aws-devops-pro-light.svg" /><img src="src/imgs/certs/aws-devops-pro.svg" width="44" height="44" align="left" alt="verified" /></picture><code>AWS</code>&nbsp; <a href="https://www.credly.com/badges/238268f2-9296-4d38-9a97-cf2c8c87cec6"><b>DevOps Engineer — Professional</b></a><br/><sub>Amazon Web Services</sub></td>
  </tr>
  <tr>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/cks-light.svg" /><img src="src/imgs/certs/cks.svg" width="44" height="44" align="left" alt="verified" /></picture><code>CKS</code>&nbsp; <a href="https://www.credly.com/badges/f4ff4177-1d50-4ba3-9387-c2c193ea1033"><b>Certified Kubernetes Security Specialist</b></a><br/><sub>CNCF · Linux Foundation</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/cka-light.svg" /><img src="src/imgs/certs/cka.svg" width="44" height="44" align="left" alt="verified" /></picture><code>CKA</code>&nbsp; <a href="https://www.credly.com/badges/fff121e3-2158-4d11-bee4-7563344c9599"><b>Certified Kubernetes Administrator</b></a><br/><sub>CNCF · Linux Foundation</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/kcna-light.svg" /><img src="src/imgs/certs/kcna.svg" width="44" height="44" align="left" alt="verified" /></picture><code>KCNA</code>&nbsp; <a href="https://www.credly.com/badges/d257f0c3-d1c0-4bf3-be03-f49e32715e58"><b>Kubernetes and Cloud Native Associate</b></a><br/><sub>CNCF · Linux Foundation</sub></td>
  </tr>
  <tr>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/isc2-cc-light.svg" /><img src="src/imgs/certs/isc2-cc.svg" width="44" height="44" align="left" alt="verified" /></picture><code>CC</code>&nbsp; <a href="https://www.credly.com/badges/c74071e9-8c82-41f9-97fc-4f0809057d9b"><b>Certified in Cybersecurity</b></a><br/><sub>ISC2</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/csm-light.svg" /><img src="src/imgs/certs/csm.svg" width="44" height="44" align="left" alt="verified" /></picture><code>CSM</code>&nbsp; <a href="https://badgecert.com/bc/html/profile.jsp?k=fdoihhc"><b>Certified ScrumMaster</b></a><br/><sub>Scrum Alliance</sub></td>
    <td width="33%" valign="top"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/certs/cspo-light.svg" /><img src="src/imgs/certs/cspo.svg" width="44" height="44" align="left" alt="verified" /></picture><code>CSPO</code>&nbsp; <a href="https://badgecert.com/bc/html/profile.jsp?k=xyhdzjz"><b>Certified Scrum Product Owner</b></a><br/><sub>Scrum Alliance</sub></td>
  </tr>
</table>

<sub>Every credential links to its verifiable badge · <a href="https://www.credly.com/users/harshagv/badges">all badges on Credly →</a></sub>

### `~/writing`
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

<!-- WRITING:START -->
<a href="https://medium.com/@harshagv/the-privilege-escalation-play-a-practical-guide-to-suid-exploits-in-dvwa-f4c7afc58e61"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-1-light.svg?v=7e93566b" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-1.svg?v=7e93566b" width="100%" alt="The Privilege Escalation Play: A Practical Guide to SUID Exploits in DVWA — Feb 02, 2026" /></picture></a>
<a href="https://medium.com/@harshagv/forging-the-arsenal-your-automated-dvwa-pentest-lab-using-kali-vm-85c668f95dde"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-2-light.svg?v=f3373b98" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-2.svg?v=f3373b98" width="100%" alt="Forging the Arsenal: Your Automated DVWA PenTest Lab using Kali VM — Feb 02, 2026" /></picture></a>
<a href="https://medium.com/@harshagv/ssh-scp-setup-between-host-and-vm-ubuntu-kali-using-virtualbox-da067a3975de"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-3-light.svg?v=28d8293e" /><img src="https://raw.githubusercontent.com/harshagv/harshagv/output/writing-3.svg?v=28d8293e" width="100%" alt="SSH &amp; SCP Setup Between Host and VM (Ubuntu/Kali) Using VirtualBox — Aug 05, 2025" /></picture></a>
<!-- WRITING:END -->

### `~/activity`
<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/imgs/divider-light.svg" /><img src="src/imgs/divider.svg" width="100%" alt="" /></picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/stats-light.svg" />
  <img src="https://raw.githubusercontent.com/harshagv/harshagv/output/stats.svg" width="100%" alt="GitHub stats for harshagv over the last 12 months: contributions, commits, pull requests, reviews, issues, repos, stars, streaks, top languages and weekly activity." />
</picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/heatmap-light.svg" />
  <img src="https://raw.githubusercontent.com/harshagv/harshagv/output/heatmap.svg" width="100%" alt="Contribution heatmap for the last 12 months, lighting up week by week." />
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/snake-phosphor.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/output/snake.svg" />
  <img width="100%" alt="Contribution graph being eaten by a snake" src="https://raw.githubusercontent.com/harshagv/harshagv/output/snake.svg" />
</picture>

<a href="https://harshagv.me">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/harshagv/harshagv/master/src/banner/footer-light.svg" />
    <img src="src/banner/footer.svg" width="100%" alt="Harsha G V / Cloud &amp; Cybersecurity. Thanks for stopping by. Let's secure what's next. Cloud security · DevSecOps · AppSec · AI security. Cloud. Cyber. Enigma." />
  </picture>
</a>
