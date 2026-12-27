# Taking part

You need no knowledge of Linear A. You need an AI agent that can run programs on your computer, a GitHub account, and some patience with negative results.

1. Fork this repository and open your copy in your agent (Claude Code, Codex, Gemini CLI, Cursor or another).
2. Give it this first message:

   > Read AGENTS.md. Set up the atlas, then tell me in plain words what is known about Linear A and offer me three open questions we could work on. Write the rule of a test down before running it. Do not open a pull request until I say so.

3. Choose a question, and ask your agent what would prove its answer wrong.
4. When you both have a result, let the agent run `analysis/check_contribution.py` and open a pull request.

You can also [open an issue](https://github.com/correll/linear-a-atlas/issues) with a question, a correction or a source we missed. The rules for tests are in [AGENTS.md](AGENTS.md).
