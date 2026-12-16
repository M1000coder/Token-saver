# Sources and licences (checked 2026-12-16)
Ideas rewritten; no third-party code/text copied.
- Awesome LLM Token Optimization (GitHub): caching, batch, routing, compression, context management.
- Microsoft LLMLingua (MIT): prompt compression research, up to 20x in benchmarks, task-dependent.
- Anthropic/OpenAI prompt caching docs: exact stable prefix, dynamic last, monitor cached tokens; discounts/TTL/minimums vary by model — verify official pricing.
- RouteLLM/FrugalGPT research: route easy tasks to cheaper models, escalate on failure.
- Headroom/leanctx/SlimPrompt class tools: tool-output/log compression, keep originals retrievable.
This repo: MIT, stdlib only, offline by default.
