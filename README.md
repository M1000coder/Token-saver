# Token Saver

**One prompt. Any AI. Far fewer tokens — free, local-first context optimizer for Claude, ChatGPT, Gemini, Muse and more. Compression, cache-friendly prompts, model routing, budgets and measured savings. MIT.**

![Token Saver: a large context compressed with cache prefix, model routing and a before/after gauge](assets/hero.svg)

**Problem:** Repeated instructions, bloated history and oversized models burn tokens, quota and time.
**Result:** Compression, cache-friendly prefixes, difficulty routing and budgets cut what you send — with measured before/after savings.
**Try it:** `python3 tools/token_saver.py estimate "your long prompt"` — free and local, no account.

Token Saver helps you stop paying — in money, quota or waiting time — for repeated instructions, bloated history, giant logs, irrelevant retrieved chunks and overpowered models on easy tasks. It never circumvents quotas or provider rules: it simply sends less, reuses stable prefixes, routes by difficulty, and proves savings with measurements.

## 3 clicks
1. Download this repo.
2. Give `skill/SKILL.md` or `prompts/TAC_PROMPT.txt` to your AI, or run the local tool.
3. Paste your task/context and ask: "Optimize this for minimum tokens without losing quality."

## Local tool (no install, Python 3)
```bash
python3 tools/token_saver.py estimate "your long prompt"
python3 tools/token_saver.py compress --file context.txt --ratio 0.5 --query "your question"
python3 tools/token_saver.py route "classify this ticket sentiment"
python3 tools/token_saver.py budget "debug this race condition" --max-tokens 8000
python3 tools/token_saver.py cache --system "stable rules" --examples "stable examples" --dynamic "user question"
```

## The masterclass stack
- **Stable prefix first** for prompt caching: system + tools + examples byte-identical; dynamic data last; no timestamps/IDs/random order in the prefix.
- **Compress what tolerates loss**: logs, old history, retrieved passages. Never compress exact code, schemas, numbers, legal text or the latest instruction blindly.
- **Retrieve less, better**: top-k relevant chunks, deduplicate, rerank, cite sources; do not paste whole repos/docs.
- **Route by difficulty**: small model for classify/extract/format; frontier only for hard reasoning; delegate subtasks down.
- **Short structured output**: schema/JSON/bullets, max tokens, stop conditions, rubric pass = stop.
- **Batch non-urgent work** where provider offers it; cache exact repeats locally; semantic cache only with false-positive guard.
- **Tool discipline**: load only needed tool schemas; compress tool outputs; summarize observations; avoid agent loops without budget.
- **Measure**: before/after tokens, cache hit rate, quality rubric, retries. Savings without quality check are fake.

## Docs
- `docs/TECHNIQUES.md` — every technique, when to use, risks.
- `docs/INSTALL_BY_AI.md` — Claude, ChatGPT, Gemini, Muse, Copilot, Cursor, Ollama, API.
- `docs/MEASURE.md` — prove savings with/without.
- `docs/SOURCES.md` — research and licences.

## Honest limits
Token estimates are approximate; provider tokenizers differ. Compression is lossy unless originals stay retrievable. Caching discounts depend on provider/model/TTL and change over time — verify official pricing the day you use it. This does not train a model, add quota, or bypass limits.
