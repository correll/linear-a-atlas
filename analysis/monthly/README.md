# The monthly search

`.github/workflows/monthly-update.yml` runs on the 3rd of each month, and by hand from the Actions tab (a trial run unless "publish" is ticked).

1. **Search** (`scan.py`). Claude looks for Linear A texts and peer-reviewed identifications of words published since the last search, and 90 days further back.
   Each find is read a second time in a new session that does not know the first reading. This job has the Claude token. It cannot run commands or write to the repository.
2. **Check** (`update.py`). A find is taken in only if its DOI is registered under the title that was reported (or it stands in a digital edition named in `EDITIONS`),
   it is peer-reviewed, and both readings agree. The rest is put into a GitHub issue for a person to look at. This job never sees the Claude token.
3. **Recompute.** The evidence pipeline (`analysis/add_artifact.py`) runs without and with the new texts, in a scratch copy. An identification is tried on its own and not kept.
4. **Publish.** Something is news if a word, through a clue gained or lost, passes 80% in either direction, gets another most probable class or shifts by 0.05 or more,
   or if the wording of a result changes. The rule was fixed before the first run.

| File | What it holds |
|---|---|
| `data/news.json` | the news items, newest first |
| `data/new_finds.json` | the texts taken in; they count in every later month |
| `data/watch.json` | date of the last search, publications seen (the site lists the peer-reviewed ones), identifications tried, finds already reported in an issue |

The search does not change `objects.json`, `lexicon.json`, `evidence.json` or the findings. Moving a text from `new_finds.json` into the corpus is left to the maintainer.
To take back an entry, delete it from these files.

**Set up.** One repository secret, `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` (made with `claude setup-token`). The repository variable `ATLAS_MODEL` chooses another model.

**Test.** `python analysis/monthly/test_update.py` checks the rules; with `--full` it runs the real pipeline on a made-up tablet.
