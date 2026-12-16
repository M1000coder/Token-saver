# Techniques
| Lever | Use | Risk |
|---|---|---|
| Stable prefix + prompt cache | Repeated system/tools/examples/docs | Timestamp/ID/order change kills hit; write premium needs reuse |
| Context compression | Logs, old turns, RAG chunks | Lossy; keep originals retrievable; never blind-compress code/schema/legal/numbers |
| History summary + sliding window | Long chats | Summary drift; keep decisions/constraints verbatim |
| Retrieval top-k + dedupe/rerank | Docs/repos | Missing chunk; cite and allow fetch-more |
| Model routing | Easy vs hard tasks | Misroute -> retry; verify rubric, escalate |
| Structured short output | Extraction/classification/reports | Too terse loses nuance; schema by task |
| Batch API | Non-urgent bulk | Latency; provider terms/pricing verify |
| Exact/semantic cache | Repeated questions | Semantic false positive; threshold + scope + expiry |
| Tool schema pruning | Agents | Missing tool; load on demand |
| Tool-output compression | Coding agents | Hide error detail; fold repeats, keep first/last/errors |
| Reasoning effort control | Simple tasks | Under-think hard tasks; route first |
| Local deterministic code | Counting, formatting, parsing | Do not spend model tokens on computation code can do |
