# LegacyLens 🔍

> A GenAI-powered assistant for understanding and modernizing legacy COBOL code.

LegacyLens takes legacy COBOL source and uses an LLM - grounded in a small knowledge base of COBOL patterns to do three things:

1. **Explain** the code in plain English for developers who have never seen COBOL
2. **Review** it for modernization risks (decimal precision, REDEFINES, PERFORM THRU, EBCDIC sort order, etc.)
3. **Translate** it to idiomatic Python, with explicit "Translation Notes" flagging any uncertainty

The tool runs on Groq's free tier, uses ChromaDB for local vector storage, and wraps everything in a Streamlit UI.

---

## Why I built this

I'm early in my GenAI journey, and I wanted a project where I would learn the full stack - LLM APIs, prompt engineering, RAG, vector databases, and responsible AI.

Legacy modernization is one of the most valuable enterprise use cases for GenAI in 2026. Companies running decades-old COBOL systems (banks, telcom, insurance) are trying to modernize, but the engineers who understand COBOL are retiring and younger engineers don't know it. That gap is exactly what a tool like this is meant to bridge.

**Here's the twist: I don't know COBOL either.** That's the whole point. I wanted to see how well a GenAI tool could help an engineer onboard to a legacy codebase they've never seen before because that is the real modernization problem the industry faces. I am my own first user.

---

## The most interesting thing I learned

**LLMs have no concept of "I don't know."**

When I first prompted Llama 3.3 to translate a COBOL billing program, it produced confident, syntactically valid Python that silently changed the business logic — the original used `PIC 9(5)V99` for money (fixed-point decimal), and the generated Python used `float`. For a single transaction, the rounding error is invisible. Across millions of transactions, it would cost real money.

The model wasn't "wrong." It was doing exactly what LLMs are trained to do: produce fluent, plausible text. Fluent and plausible ≠ correct.

This taught me that responsible GenAI engineering is mostly about **managing what the model doesn't know**. In LegacyLens I addressed this three ways:

1. **Grounding the prompt with a knowledge base** of COBOL modernization risks — so the model has real domain context to reason with
2. **Explicitly instructing the model to flag uncertainty** in a "Translation Notes" section at the end of every translation
3. **Setting temperature to 0.1** for all code-generation calls — deterministic output is safer than creative output when the stakes are business logic correctness

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      Streamlit UI (app.py)                   │
│         [ Explain ]  [ Review ]  [ Modernize ]               │
└────────────────────────────┬─────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                 LegacyAnalyzer (analyzer.py)                 │
│    Three features, each with its own carefully designed     │
│    system prompt. Injects RAG context into every call.      │
└───────────┬──────────────────────────────────┬───────────────┘
            │                                  │
            ▼                                  ▼
┌───────────────────────┐          ┌──────────────────────────┐
│   RAG (rag.py)        │          │  LLM Client              │
│                       │          │  (llm_client.py)         │
│ • ChromaDB vector DB  │          │                          │
│ • local embeddings    │          │ • Groq API               │
│ • top-k retrieval     │          │ • Multi-model routing:   │
│                       │          │   - Llama 70B (smart)    │
│ Grounded in:          │          │   - Llama 8B  (fast)     │
│ knowledge_base/*.md   │          │ • temperature = 0.1–0.2  │
└───────────────────────┘          └──────────────────────────┘
```

### Key engineering decisions

| Decision | Why |
|---|---|
| **RAG instead of fine-tuning** | Fine-tuning is an optimization, not a starting point. RAG + prompt engineering handled 90% of cases. Fine-tuning would need curated training data I don't have and could make the model *more* confidently wrong. |
| **Multi-model routing (70B + 8B)** | Real production apps route by task complexity. I use Llama 70B for reasoning-heavy work (explain/review/modernize) and Llama 8B for lightweight tasks. This is the same pattern as GPT-4 + GPT-4-mini in paid production systems, practiced for free. |
| **Groq as the provider** | OpenAI-compatible API (portable to paid providers with a one-line change), free tier with no credit card, and the fastest Llama hosting available. The JD mentions Llama explicitly as a target foundation model. |
| **ChromaDB with local embeddings** | Free, runs locally, no external vector DB service needed. The embedding model (`all-MiniLM-L6-v2`) runs on CPU. |
| **Temperature 0.1–0.2** | Code translation needs reproducibility and conservative output. Creative code translation is broken code translation. |
| **No Streamlit widgets for API key input** | Keys live in `.env`, never in the UI. Small thing, but it matters — exposing an API key field in a UI is how secrets get leaked. |

---

## What I would build next (v2)

This is v1 — deliberately scoped to be shippable in a weekend. If I had more time, here is my prioritized list:

1. **Execution-based evaluation.** Right now I eyeball the translations. For v2 I would build a harness that runs the original COBOL (via GnuCOBOL) on test inputs, runs the generated Python on the same inputs, and compares outputs. That is the only evaluation that really matters for code translation.
2. **A fine-tuning experiment** on a small COBOL → Python dataset using LoRA on Llama 3.1 8B. See `notebooks/fine_tuning_notes.md` for how I'd approach it. I deliberately did not fine-tune v1 because the base model handles most cases and fine-tuning without good eval data would be theater.
3. **Streaming responses** so long translations feel responsive in the UI.
4. **A confidence score** on every translation, surfaced in the UI, based on asking the model to self-assess each line.
5. **Support for more legacy languages** — old Java, Perl, PL/I.

---

## How to run it

### Prerequisites

- Python 3.10 or higher
- A free Groq API key from [console.groq.com](https://console.groq.com) (no credit card)

### Setup (Windows PowerShell)

```powershell
# Clone the repo
git clone https://github.com/<your-username>/legacylens.git
cd legacylens

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Set up your API key
copy .env.example .env
# Then open .env in your editor and paste your Groq key
```

### Setup (Mac/Linux)

```bash
git clone https://github.com/<your-username>/legacylens.git
cd legacylens

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env and paste your Groq key
```

### Run it

```bash
streamlit run app.py
```

Your browser will open at `http://localhost:8501`. Pick a sample COBOL file from the dropdown, click one of the three action buttons, and watch the model work.

### First-run note

The first time you launch the app, it will:
1. Download the local embedding model (`all-MiniLM-L6-v2`, ~90 MB) — this is a one-time download
2. Build the vector index from the `knowledge_base/` markdown files

This takes about 30 seconds. Subsequent runs are instant.

---

## Project layout

```
legacylens/
├── app.py                          # Streamlit UI entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Template for GROQ_API_KEY
├── .gitignore
│
├── src/
│   ├── config.py                   # Model names, paths, settings
│   ├── llm_client.py               # Groq client with model routing
│   ├── rag.py                      # ChromaDB setup, ingestion, retrieval
│   └── analyzer.py                 # The three features: explain/review/modernize
│
├── knowledge_base/                 # RAG corpus — markdown files
│   ├── 01_cobol_basics.md
│   ├── 02_modernization_risks.md
│   └── 03_cobol_python_mapping.md
│
├── sample_code/                    # COBOL samples for the demo
│   ├── billcalc.cob                # Telecom billing calculator
│   └── latefee.cob                 # Simpler late-fee calculator
│
└── notebooks/
    └── fine_tuning_notes.md        # How I'd approach fine-tuning for v2
```

---

## Responsible AI notes

LLM-generated code translations can silently change business logic. LegacyLens is a **starting point for a human reviewer**, not a replacement for one. Every translation includes a "Translation Notes" section flagging assumptions and risks.

Specific things to check on every translation:

- **Decimal precision**: COBOL `PIC 9(n)V99` should map to Python `Decimal`, never `float`
- **Control flow**: `PERFORM THRU` and `GO TO` can fall through in ways Python functions don't
- **REDEFINES**: same memory, two interpretations — no direct Python equivalent
- **EBCDIC sort order**: differs from ASCII, can silently change sort-dependent logic
- **Implicit initialization**: COBOL initializes WORKING-STORAGE; Python doesn't

These are documented in detail in `knowledge_base/02_modernization_risks.md`, which is also what the RAG layer retrieves when generating translations.

---

## Tech stack

- **Python 3.10+**
- **[Groq](https://groq.com)** — LLM inference (free tier, OpenAI-compatible API)
- **[Llama 3.3 70B](https://llama.meta.com)** — primary reasoning model
- **[Llama 3.1 8B](https://llama.meta.com)** — fast model for lightweight tasks
- **[ChromaDB](https://www.trychroma.com/)** — local vector database
- **[sentence-transformers](https://www.sbert.net/)** — local embeddings (`all-MiniLM-L6-v2`)
- **[Streamlit](https://streamlit.io)** — UI
- **[python-dotenv](https://github.com/theskumar/python-dotenv)** — environment variables

Total cost to run: **$0.00**. Everything uses free tiers or runs locally.

---

