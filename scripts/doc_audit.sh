#!/usr/bin/env bash
# ЛР10, Завдання 1, крок 3: Documentation Decay Audit за історією Git.
# Для кожного артефакта знань: дата останнього коміту, вік у днях, кількість комітів.
# Далі — Code-Doc Change Ratio: скільки комітів коду зроблено після останнього оновлення документа.
set -uo pipefail
TODAY=$(date +%s)
DOCS="${DOCS:-README.md Dockerfile docker-compose.yml .github/workflows/ci.yml src/taskflow/notifier.py docs/architecture/sdd.md docs/architecture/isd.md docs/architecture/maintenance.md docs/architecture/handover.md}"

printf '%-34s | %-10s | %7s | %7s | %s\n' "Документ" "Last upd." "Вік,дн" "Комітів" "Статус"
printf -- '-%.0s' {1..80}; echo
for f in $DOCS; do
  if [ ! -e "$f" ]; then printf '%-34s | %-10s | %7s | %7s | %s\n' "$f" "—" "—" "—" "ВІДСУТНІЙ"; continue; fi
  last=$(git log -1 --format=%cs -- "$f")          # = git log -1 --format=%cs -- <файл>
  n=$(git log --oneline -- "$f" | wc -l)
  age=$(( (TODAY - $(date -d "$last" +%s)) / 86400 ))
  st="OK"; [ "$age" -gt 90 ] && st="ПІДОЗРІЛИЙ (>90)"; [ "$age" -gt 180 ] && st="ЗАСТАРІЛИЙ (>180)"
  printf '%-34s | %-10s | %7s | %7s | %s\n' "$f" "$last" "$age" "$n" "$st"
done

echo
echo "Code-Doc Change Ratio (code = усі коміти компонента; since = коміти коду ПІСЛЯ останнього оновлення документа):"
ratio() {  # $1 = компонент коду, $2 = документ, що має його описувати
  local code_total doc_total doc_last since flag
  code_total=$(git log --oneline -- "$1" | wc -l)   # = git log --oneline -- src/<компонент> | wc -l
  doc_total=$(git log --oneline -- "$2" 2>/dev/null | wc -l)
  doc_last=$(git log -1 --format=%H -- "$2" 2>/dev/null)
  if [ -n "$doc_last" ]; then since=$(git log --oneline "$doc_last"..HEAD -- "$1" | wc -l); else since=$code_total; fi
  flag="OK"
  [ "$since" -gt 0 ] && flag="ДРЕЙФ"
  [ -z "$doc_last" ] && flag="ДОКУМЕНТ ВІДСУТНІЙ"
  [ "$since" -gt 20 ] && flag="СТРУКТУРНИЙ ДРЕЙФ (>20)"
  printf '  %-26s -> %-20s code=%-2s doc=%-2s since=%-2s %s\n' "$1" "$2" "$code_total" "$doc_total" "$since" "$flag"
}
ratio src/taskflow                README.md
ratio src/taskflow                docs/architecture/sdd.md
ratio src/taskflow/notifier.py    docs/architecture/sdd.md
ratio Dockerfile                  docs/architecture/isd.md
ratio docker-compose.yml          docs/architecture/isd.md
ratio .github/workflows/ci.yml    docs/architecture/isd.md
