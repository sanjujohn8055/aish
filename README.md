# aish

An AI shell: say what you want in plain English, it suggests the command, checks it against safety rules, and runs it only after you confirm. It runs on a local model through Ollama, so nothing leaves your machine.

```
aish> show the 5 biggest files in this folder
  → du -ah . | sort -rh | head -5
  Run it? [y]es / [n]o / [e]dit: y
```

## Run it

Needs Python 3.10+ and [Ollama](https://ollama.com) with a model pulled (`ollama pull llama3.2`).

```
python -m aish
```

Options (environment variables): `AISH_MODEL` (default `llama3.2`), `OLLAMA_URL` (default `http://localhost:11434`).

## Safety

The model can be wrong, so every command is checked before it runs:
- **Blocked:** wiping disks or drives, fork bombs, shutdown, piping a script from the internet straight into a shell
- **Warning:** deleting files, sudo, force-pushing or hard-resetting git, killing processes
- Nothing runs without your `y`

## Tests

```
pip install pytest
python -m pytest
```

## Progress

See [PLAN.md](PLAN.md).
