#!/usr/bin/env bash
# Restore Drill: доводить, що бекап придатний до відновлення, і вимірює фактичний час відновлення.
# 1) знімає еталон з робочої БД; 2) робить бекап; 3) відновлює в ізольоване місце;
# 4) перевіряє integrity_check, кількість рядків і контрольну суму даних; 5) друкує час (порівняння з RTO).
set -euo pipefail
DB="${DB:-taskflow.db}"
WORK=$(mktemp -d)
fingerprint() { python3 - "$1" <<'PY'
import hashlib, sqlite3, sys
c = sqlite3.connect(sys.argv[1])
rows = c.execute("SELECT * FROM tasks ORDER BY id").fetchall()
print(len(rows), hashlib.sha256(repr(rows).encode()).hexdigest()[:16], c.execute("PRAGMA integrity_check").fetchone()[0])
PY
}
echo "[$(date -u +%FT%TZ)] drill start, source=$DB"
read -r N0 H0 I0 <<<"$(fingerprint "$DB")"
echo "  source: rows=$N0 hash=$H0 integrity=$I0"
T0=$(date +%s.%N)
DB="$DB" BACKUP_DIR="$WORK/backups" "$(dirname "$0")/backup.sh"
BK=$(ls "$WORK"/backups/taskflow-*.db | head -1)
sha256sum -c "$BK.sha256" >/dev/null && echo "  checksum: OK"
cp "$BK" "$WORK/restored.db"                       # відновлення = заміна файлу БД
read -r N1 H1 I1 <<<"$(fingerprint "$WORK/restored.db")"
T1=$(date +%s.%N)
echo "  restored: rows=$N1 hash=$H1 integrity=$I1"
ELAPSED=$(python3 -c "print(f'{$T1-$T0:.2f}')")
if [ "$N0" = "$N1" ] && [ "$H0" = "$H1" ] && [ "$I1" = "ok" ]; then
  echo "[$(date -u +%FT%TZ)] RESTORE DRILL: PASS (data restore ${ELAPSED}s; RTO budget 1800s)"
else
  echo "[$(date -u +%FT%TZ)] RESTORE DRILL: FAIL"; exit 1
fi
rm -rf "$WORK"
