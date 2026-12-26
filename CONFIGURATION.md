# NEXUS 2090 — Configuration & Architecture

## 1. Seven-Source Comparison Report

| Source | Primary Role | License | Dependencies / Hosting | Caching &amp; Refresh | Compatibility Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [ryanpolasky/ryme.md](https://github.com/ryanpolasky/ryme.md) | Animated SVG/GIF banners &amp; terminal effects | MIT | React/Vite + Cloudflare Functions (`wrangler.toml`) | Static SVG export in `assets/banners/` | Exported SVGs render natively on GitHub with zero external uptime dependency. |
| [spokospace/github-stats](https://github.com/spokospace/github-stats) | Live GitHub GraphQL/REST intelligence | Unspecified | Cloudflare Pages + KV (`wrangler.toml`) | Self-hosted via `scripts/generate_assets.py` (6h cron) | Public `github.spoko.space` is hardcoded to `spokospace`; self-rendered SVGs in `assets/generated/` use real `akshayXT` data. |
| [zyh3699/awesome-github-readme-profile](https://github.com/zyh3699/awesome-github-readme-profile) | 3D contribution universe pattern | Custom (`NOASSERTION`) | `yoshi389111/github-profile-3d-contrib@latest` | Daily cron (`30 18 * * *`) | Outputs SVG to `profile-3d-contrib/` via `GITHUB_TOKEN`. |
| [abhisheknaiidu/awesome-github-profile-readme](https://github.com/abhisheknaiidu/awesome-github-profile-readme) | 2D animation &amp; layout patterns | CC0-1.0 | Markdown/HTML + Shields.io | Static / CDN cached | Only NEXUS-aligned badges and clean layouts selected. |
| [lowlighter/metrics](https://github.com/lowlighter/metrics) | Advanced analytics (habits, languages, isocalendar) | MIT | GitHub Action (`lowlighter/metrics@latest`) | 6h cron via `METRICS_TOKEN` | Requires a classic/fine-grained PAT stored in `METRICS_TOKEN` secret. |
| [Platane/snk](https://github.com/Platane/snk) | Contribution snake animation | Unspecified | GitHub Action (`Platane/snk@v3`) | 12h cron to `output` branch | Kept strictly separate from 3D contribution graph; uses NEXUS `#00F5FF` / `#8A2BE2` palette. |
| [DenverCoder1/readme-typing-svg](https://github.com/DenverCoder1/readme-typing-svg) | Dynamic typing/deleting SVG banner | MIT | Hosted endpoint `readme-typing-svg.demolab.com` | CDN cached | Configured with `JetBrains Mono` and `#00F5FF` neon cyan. |

---

## 2. Automation Schedules &amp; Permissions

| Workflow | Schedule (UTC) | Permissions | Required Secrets | Output Target |
| :--- | :--- | :--- | :--- | :--- |
| `.github/workflows/snake.yml` | Every 12h (`0 */12 * * *`) | `contents: write` | `GITHUB_TOKEN` | `output` branch (`snake.svg`, `snake-dark.svg`) |
| `.github/workflows/contribution-3d.yml` | Daily (`30 18 * * *`) | `contents: write` | `GITHUB_TOKEN` | `profile-3d-contrib/` |
| `.github/workflows/metrics.yml` | Every 6h (`0 */6 * * *`) | `contents: write` | `METRICS_TOKEN` | `assets/metrics.*.svg` |
| `.github/workflows/stats-update.yml` | Every 6h (`0 */6 * * *`) | `contents: write` | `GITHUB_TOKEN` | `assets/generated/live-stats.svg`, `live-projects.svg` |
| `.github/workflows/profile-activity.yml` | Every 4h (`15 */4 * * *`) | `contents: write` | `GITHUB_TOKEN` | `assets/generated/telemetry-clock.svg` |
| `.github/workflows/validation.yml` | Push / PR to `main` | `contents: read` | None | CI status check |

---

## 3. Real-Time vs. Scheduled Data Disclosure

- **Scheduled (GitHub Actions):** `live-stats.svg`, `live-projects.svg`, `telemetry-clock.svg`, `snake-dark.svg`, `profile-night-rainbow.svg`, and `metrics.*.svg` are regenerated on cron schedules and display their exact sync timestamps.
- **Dynamic Client-Side (GitHub Page `index.html`):** Fetches live `api.github.com/users/akshayxt` data in the browser on page load.
