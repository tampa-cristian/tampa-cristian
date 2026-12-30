#!/usr/bin/env bash

set -euo pipefail

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add profile
if git diff --cached --quiet; then
    echo "The graph has not changed."
    exit 0
fi
git commit -m "chore(profile): refresh profile graph"
git pull --rebase
git push
