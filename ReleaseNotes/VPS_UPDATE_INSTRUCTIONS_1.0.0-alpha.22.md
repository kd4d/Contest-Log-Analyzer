# VPS Update Instructions: v1.0.0-alpha.22

**Release Date:** December 8, 2025  
**Target Version:** v1.0.0-alpha.22

---

## Production Server (Hostinger)

| Item | Value |
|------|--------|
| **URL** | https://cla.kd4d.org |
| **Hostinger login** | hPanel — Google sign-in (`kd4d@kd4d.org`) |
| **Access** | Hostinger **Docker Manager** or VPS browser/SSH terminal |
| **Server** | `srv1269198` (Debian) |
| **Project path** | `/docker/Contest-Log-Analyzer` |

**Do not** run git commands in `/docker` alone — the repository is in `/docker/Contest-Log-Analyzer`.

Full Hostinger details: [Docs/InstallationGuide.md](../Docs/InstallationGuide.md) Section 3.0.

---

## Quick Update (3 Commands)

**Open Docker Manager (or SSH) on the Hostinger VPS and run:**

```bash
cd /docker/Contest-Log-Analyzer
git fetch --tags origin
git checkout v1.0.0-alpha.22
docker compose up --build -d
```

**Note:** If you use a custom compose file on the server, add `-f docker-compose.prod.yml` to the `docker compose` commands.

To **halt then restart** without rebuild (only if the server bind-mounts the repo and you already checked out the tag):

```bash
cd /docker/Contest-Log-Analyzer
docker compose stop web
docker compose up -d web
```

For this release, prefer `git checkout` plus `docker compose up --build -d` so the container picks up the new `chart_rate` code.

---

## What These Commands Do

1. **`cd /docker/Contest-Log-Analyzer`** - Navigate to your installation directory
2. **`git fetch --tags origin`** - Download the latest tags from GitHub
3. **`git checkout v1.0.0-alpha.22`** - Switch to the v1.0.0-alpha.22 release
4. **`docker compose up --build -d`** - Rebuild the Docker image with new code and restart containers in detached mode

---

## Verify the Update

After running the update commands:

1. **Check that containers are running:**
   ```bash
   cd /docker/Contest-Log-Analyzer
   docker compose ps
   ```
   You should see the `web` container (often named `contest-log-analyzer-web-1`) with status "Up".

2. **Check the logs for any errors:**
   ```bash
   docker compose logs web
   ```

3. **Visit your website:**
   - Open https://cla.kd4d.org
   - Run a **two-log, multi-band** analysis (e.g. CQ WW)
   - QSO Dashboard → Strategy → Rate Differential → **Bar Graph**
   - Change band buttons (e.g. 20 vs 40) and confirm the chart updates

---

## If Something Goes Wrong

### Rollback to Previous Version

```bash
cd /docker/Contest-Log-Analyzer
git checkout v1.0.0-alpha.21
docker compose up --build -d
```

See [VPS_UPDATE_INSTRUCTIONS_1.0.0-alpha.21.md](VPS_UPDATE_INSTRUCTIONS_1.0.0-alpha.21.md) for additional troubleshooting (static files, migrations, 504 timeouts).

---

## What's New in This Release

- **Per-band rate charts:** Bar Graph on Rate Differential uses band-specific JSON after re-analysis.

---

## After Update

- **Re-run analysis** for existing sessions to generate per-band rate chart artifacts.

---

**Update completed successfully when:**
- Containers show status "Up" in `docker compose ps`
- Website loads normally
- Per-band Bar Graph selection shows different plots after a fresh analysis