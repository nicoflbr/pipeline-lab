#!/usr/bin/env bash
# Baut den Stand vor deiner Änderung auf, damit plan einen echten Unterschied sieht.
# Push auf main: Stand vor dem GANZEN Push (VORHER kommt aus dem Workflow), sonst Vergleich mit main.
set -euo pipefail
if [ "${GITHUB_EVENT_NAME:-}" = push ]; then basis=${VORHER:?fehlt}; else basis=origin/main; fi
if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
  echo "Historie fehlt: bei actions/checkout fetch-depth: 0 setzen." >&2
  exit 1
fi
# Lauter Nullen heißt: allererster Push. Alles andere muss es geben, sonst wäre der Vergleich wertlos.
if [ -n "${basis//0/}" ] && ! git cat-file -e "$basis^{commit}" 2>/dev/null; then
  echo "Commit $basis fehlt (Force-Push?). Abbruch." >&2
  exit 1
fi
if ! git cat-file -e "$basis:infra/main.tf" 2>/dev/null; then
  echo "Kein früherer Stand, alles ist neu."
  exit 0
fi
ordner=$(mktemp -d)
git archive "$basis" infra | tar -x -C "$ordner"
(cd "$ordner/infra" && tofu init && tofu apply -auto-approve) > /dev/null
cp "$ordner/infra/terraform.tfstate" infra/
