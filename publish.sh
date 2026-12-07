#!/bin/sh
# Create github.com/correll/linear-a-atlas, push, and turn on GitHub Pages.
# Needs the GitHub CLI (https://cli.github.com), logged in as correll: gh auth login
set -e
cd "$(dirname "$0")"
gh repo create correll/linear-a-atlas --public --source=. --remote=origin --push \
  --description "Every Linear A inscription, linked to findspot, seal, scribe and images, with tested findings"
gh api -X POST repos/correll/linear-a-atlas/pages -f "source[branch]=main" -f "source[path]=/" >/dev/null
echo "Pushed. The site will be at https://correll.github.io/linear-a-atlas/ in a minute or two."
