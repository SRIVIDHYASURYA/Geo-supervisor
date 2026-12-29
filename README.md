# Geopolitical Supervisor Agent

A tool-calling pipeline that routes news headlines through a supervisor
decision layer into one of four actions:

| Tool | Purpose |
|---|---|
| `discard(headline)` | Mark irrelevant news, log to audit trail |
| `update_kb(headline, context)` | Store tactical news in a knowledge base (ChromaDB, with JSON fallback) |
| `brief_interrogate(headline, context)` | Generate a strategic brief, extract sources, score relevance |
| `simulate(headline, context)` | Simulate forward cascading strategic/economic implications |

## Structure

```
geo-supervisor/
├── tools/
│   ├── discard.py
│   ├── update_kb.py
│   ├── brief_interrogate.py
│   ├── simulate.py
│   └── llm_client.py        # shared Groq LLM helper w/ heuristic fallback
├── supervisor_agent.py      # routes raw headlines -> decisions
├── llm_router.py            # LLM picks the tool via Groq tool calling
├── evaluate.py              # compares LLM and keyword routing
├── interpret_output.py      # dispatches decisions -> tool calls -> audit log
├── headlines.json           # sample input
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Optional (enables real LLM-generated briefs/simulations instead of the
heuristic fallback):

```bash
export GROQ_API_KEY=your_key_here
```

Without a key, routing uses keyword rules, `brief_interrogate` and `simulate`
fall back to a deterministic keyword-based generator, and `update_kb` falls back
to a local `kb_store.json` file if ChromaDB isn't available — so the pipeline
runs out of the box.

## Run

```bash
python supervisor_agent.py     # headlines.json -> supervisor_decisions.json
python interpret_output.py     # supervisor_decisions.json -> execution_results.json
```

Check `execution_results.json` for the full audit trail.

## Routing

`llm_router.py` asks an LLM (`openai/gpt-oss-120b` on Groq) to pick one of the
four tools using tool calling. If the call fails, the keyword rules in
`decide()` (in `supervisor_agent.py`) are used instead. Each decision records
which one was used in `routed_by`.

Run `python evaluate.py` to compare LLM and keyword routing on a small
labelled set.

## Notes

- `update_kb` uses `chromadb.PersistentClient` (persisted to `./chroma_db/`)
  when available, storing headline+context as an embedded, semantically
  queryable document. Falls back to `kb_store.json` otherwise.
- `brief_interrogate` and `simulate` call Groq's API when `GROQ_API_KEY` is
  set, using a fixed system prompt ("You are a geopolitical analyst
  specializing in India's supply chain vulnerabilities...") and expect a pure
  JSON response, parsed against the schema. On any failure they fall back to
  a heuristic generator so the pipeline never breaks.
