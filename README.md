# name-finder

AI-powered domain name finder. Describe your idea, get a list of available domain names.

## How it works

1. **Proposer** — Claude (Anthropic) or Gemini generates creative, brandable domain names from your idea
2. **Verifier** — WHOIS lookup checks availability across multiple TLDs
3. **Display** — Shows results in a sorted table with registration links

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Create a `.env` file with your API key(s):

```
ANTHROPIC_API_KEY=sk-ant-...
# or
GEMINI_API_KEY=...
```

## Usage

```bash
# Basic usage (auto-detects provider from API keys)
name-finder "a marketplace for vintage furniture"

# Custom TLDs and count
name-finder "AI code review tool" --tlds com,io,ai,dev --count 30

# Force a specific provider
name-finder "pet sitting app" --provider gemini
```

## Options

| Flag | Default | Description |
|---|---|---|
| `--tlds` | `com,io,co,app,dev` | Comma-separated TLDs to check |
| `--count` | `20` | Number of name suggestions to generate |
| `--provider` | auto-detect | Force `anthropic` or `gemini` |
