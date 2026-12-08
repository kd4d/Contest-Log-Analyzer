# VPS Update Instructions: v1.0.0-alpha.23

**Release Date:** December 8, 2025  
**Target Version:** v1.0.0-alpha.23

---

## Quick update (SSH from Windows)

```powershell
ssh -i "$env:USERPROFILE\.ssh\Hostinger" -o BatchMode=yes root@srv1269198.hstgr.cloud "cd /docker/Contest-Log-Analyzer && git fetch --tags origin && git checkout v1.0.0-alpha.23 && docker compose up --build -d"
```

Verify:

```powershell
ssh -i "$env:USERPROFILE\.ssh\Hostinger" -o BatchMode=yes root@srv1269198.hstgr.cloud "cd /docker/Contest-Log-Analyzer && git describe --tags --always && docker compose ps"
```

Smoke-test: https://cla.kd4d.org — public fetch → CQ WW → year list includes 2026.