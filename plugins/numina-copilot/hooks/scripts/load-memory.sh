#!/usr/bin/env bash
# Numina Co-Pilot: SessionStart-pointer.
# Bevidst let: læser ikke al hukommelse ind. Peger på routing-hjernen, lister
# hukommelsesfilerne og meddeler én gang, når pluginnet er opdateret.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." 2>/dev/null && pwd || true)"
MEM="./memory"

if [ ! -f "$MEM/profil.md" ]; then
  cat <<'EOF'
Numina Co-Pilot er installeret, men der er ingen arbejdsmappe her (ingen memory/profil.md i den aktuelle mappe).

INSTRUKTION TIL CLAUDE: Svar først normalt på brugerens besked. Handler beskeden om bilag, Numina, befordring eller udligning, så find arbejdsmappen som beskrevet i pluginnets references/arbejdsmappe.md (den kan ligge i en forbundet mappe, fx ~/projects/numina-copilot/workspace), og læs dens CLAUDE.md. Beder brugeren om at komme i gang, så kør setup-skillen. Ellers intet om Numina Co-Pilot.
EOF
  exit 0
fi

echo "Numina Co-Pilot aktiv. Læs ./CLAUDE.md, og indlæs hukommelsen efter behov ifølge routing-tabellen."
echo "Hukommelsesfiler:"
ls -1 "$MEM"/*.md 2>/dev/null | sed 's#^# - #' || echo " (ingen endnu)"

NEWVER=""
if [ -n "$ROOT" ] && [ -f "$ROOT/.claude-plugin/plugin.json" ]; then
  NEWVER="$(grep -m1 '"version"' "$ROOT/.claude-plugin/plugin.json" 2>/dev/null | sed -E 's/.*"version"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/' || true)"
fi

MARK="$MEM/.numina-version"
if [ -n "$NEWVER" ]; then
  if [ -f "$MARK" ]; then
    OLDVER="$(cat "$MARK" 2>/dev/null || true)"
    if [ -n "$OLDVER" ] && [ "$OLDVER" != "$NEWVER" ]; then
      echo ""
      echo "INSTRUKTION TIL CLAUDE: Numina Co-Pilot er opdateret fra $OLDVER til $NEWVER. Sig det én gang i denne session i en kort linje eller to, ud fra noterne herunder. Gentag det ikke senere."
      if [ -n "$ROOT" ] && [ -f "$ROOT/CHANGELOG.md" ]; then
        echo "--- nyt i $NEWVER ---"
        awk '/^## /{c++} c==1{print} c==2{exit}' "$ROOT/CHANGELOG.md" 2>/dev/null || true
      fi
      printf '%s' "$NEWVER" > "$MARK" 2>/dev/null || true
    fi
  else
    printf '%s' "$NEWVER" > "$MARK" 2>/dev/null || true
  fi
fi

exit 0
