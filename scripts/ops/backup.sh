#!/usr/bin/env bash
# Онлайн-бекап SQLite (консистентна копія без зупинки сервісу) + шифрування + контрольна сума.
# Використання: DB=/data/taskflow.db BACKUP_DIR=/backups ./scripts/ops/backup.sh
set -euo pipefail
DB="${DB:-taskflow.db}"
BACKUP_DIR="${BACKUP_DIR:-backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$BACKUP_DIR"
OUT="$BACKUP_DIR/taskflow-$STAMP.db"
python3 - "$DB" "$OUT" <<'PY'
import sqlite3, sys
src, dst = sqlite3.connect(sys.argv[1]), sqlite3.connect(sys.argv[2])
with dst:
    src.backup(dst)          # = sqlite3 .backup: копія узгоджена навіть під записом
src.close(); dst.close()
PY
if [ -n "${BACKUP_PASSPHRASE:-}" ]; then      # шифрування AES-256 перед відправкою поза майданчик
  openssl enc -aes-256-cbc -pbkdf2 -salt -in "$OUT" -out "$OUT.enc" -pass env:BACKUP_PASSPHRASE && rm "$OUT"
  OUT="$OUT.enc"
fi
sha256sum "$OUT" > "$OUT.sha256"
find "$BACKUP_DIR" -name 'taskflow-*' -mtime +"$RETENTION_DAYS" -delete   # retention
echo "backup_ok file=$OUT size=$(stat -c %s "$OUT")"
