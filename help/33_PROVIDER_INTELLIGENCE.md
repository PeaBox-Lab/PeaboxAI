# Provider Intelligence (v7.16.0)
Provider Intelligence lives at Apps & Tools → Provider Intelligence. It answers
three questions: what can each model do, is each provider healthy, and which
model should I use?

## Capabilities
"Discover models & cache capabilities" asks the provider for its model list and
records, per model: capabilities (chat, vision, thinking, tools, structured,
embeddings), context window, where that knowledge came from (provider-reported,
catalogue heuristic, or default) and a confidence level. Ollama reports real
capabilities via `/api/show`; cloud models use a documented heuristic catalogue
with token-boundary matching. Heuristics are labelled — never presented as facts.

## Health history
Every health check and every Chat completion/failure appends a row
(provider, status, latency, model). The summaries show success rate, average
latency and consecutive failures per provider in Provider Intelligence, Routing
(Provider Health tab) and Reliability. Health data contains no prompts or keys.

## Auto-routing
Pick required capabilities (e.g. tools + structured) and a minimum context
window, then rank candidates. Hard requirements reject models with reasons;
survivors score on health success (40), latency (20), context headroom (20),
capability surplus (10) and evidence (10). "Use recommended provider in Chat"
records the decision (auditable in the page) and makes Chat default to that
provider next time you open it.

## Tokenizer probe
Shows how PeaBox counts tokens for a model: exact tiktoken counts for
OpenAI/o-series models when tiktoken is installed, otherwise the character
estimate labelled as such. Direct Ollama can also count exactly via
`/api/tokenize` (`count_tokens_exact` in token_adapters.py).
