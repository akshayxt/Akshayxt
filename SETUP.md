# NEXUS 2090 — Setup Guide

## Remaining Manual Setup (On GitHub)

1. **Create `METRICS_TOKEN` Secret:**
   - Go to **GitHub Settings → Developer settings → Personal access tokens (Tokens classic)**.
   - Generate a token with `read:user` and `public_repo` scopes.
   - In `akshayxt/Akshayxt` → **Settings → Secrets and variables → Actions**, add `METRICS_TOKEN`.

2. **Enable Workflow Permissions:**
   - Go to **Settings → Actions → General → Workflow permissions**.
   - Select **Read and write permissions** so `snake.yml`, `contribution-3d.yml`, `stats-update.yml`, and `profile-activity.yml` can commit generated SVGs.

3. **Run Initial Workflows:**
   - Open the **Actions** tab and manually trigger (`Run workflow`) on:
     - `Snake` (creates the `output` branch with `snake.svg` &amp; `snake-dark.svg`)
     - `3D Contribution Graph` (creates `profile-3d-contrib/profile-night-rainbow.svg`)
     - `Metrics` (creates `assets/metrics.*.svg`)
     - `NEXUS Stats Update` &amp; `NEXUS Profile Activity`

4. **Local Validation:**
   ```bash
   python scripts/generate_assets.py --mode all
   python scripts/validate_readme.py
   ```
