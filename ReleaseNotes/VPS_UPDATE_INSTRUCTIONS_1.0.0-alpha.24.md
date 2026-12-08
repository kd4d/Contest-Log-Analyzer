# VPS Update: v1.0.0-alpha.24

```powershell
ssh -i "$env:USERPROFILE\.ssh\Hostinger" -o BatchMode=yes root@srv1269198.hstgr.cloud "cd /docker/Contest-Log-Analyzer && git fetch --tags origin && git checkout v1.0.0-alpha.24 && docker compose up --build -d"
```