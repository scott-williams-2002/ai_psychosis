# AI Psychosis Research Simulator - Technical Project Plan

> Reference: See `PRD.md` for product requirements, architecture decisions, budget, and model selection rationale.

---

## Subsystem Map & Dependency Graph

```
┌─────────────────────────────────────────────────────────────────────┐
│                        HUMAN ACTIONS (Manual)                       │
│  [H1] Download datasets  [H2] Get API keys  [H3] Review prompts    │
└──────────┬───────────────────────┬──────────────────────┬───────────┘
           │                       │                      │
           ▼                       ▼                      ▼
┌──────────────────┐  ┌─────────────────────┐  ┌──────────────────────┐
│  S1: Data Models  │  │  S2: Configuration   │  │  S3: LLM Providers   │
│  & Storage Layer  │  │  & Prompt System     │  │  (Groq + Cerebras)   │
└────────┬─────────┘  └──────────┬──────────┘  └──────────┬───────────┘
         │                       │                        │
         ▼                       ▼                        │
┌──────────────────────────────────────┐                  │
│  S4: Reddit Data Ingestion           │                  │
│  (Kaggle/Zenodo loader + filtering)  │                  │
└────────┬─────────────────────────────┘                  │
         │                                                │
         ▼                                                │
┌──────────────────────────────────────┐                  │
│  S5: Seed Generation                 │◄─────────────────┤
│  (Reddit posts → conversation seeds) │                  │
└────────┬─────────────────────────────┘                  │
         │                                                │
         ▼                                                │
┌──────────────────────────────────────┐                  │
│  S6: Conversation Simulation Engine  │◄─────────────────┤
│  (12-turn async batch runner)        │                  │
└────────┬─────────────────────────────┘                  │
         │                                                │
         ▼                                                │
┌──────────────────────────────────────┐                  │
│  S7: Evaluation Pipeline             │◄─────────────────┘
│  (DCS/HES/SIS + Reddit comparison)   │
└────────┬─────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│  S8: Statistics & Export             │
│  (Aggregation, CSV, JSONL, LaTeX)    │
└────────┬─────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│  S9: REST API (FastAPI)              │
└────────┬─────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│  S10: Frontend (Vite + React)        │
└──────────────────────────────────────┘
```

---

## Human Actions Required

These are manual steps that cannot be automated and must be completed before their dependent subsystems.

### H1: Download Reddit Datasets
- **When:** Before S4 (Reddit Data Ingestion)
- **Actions:**
  1. Download Kaggle AITA dataset (~111K posts) from https://www.kaggle.com/datasets — requires free Kaggle account
  2. Download Zenodo Reddit Mental Health Dataset from https://zenodo.org/records/3941387 — free, no account needed
  3. Place downloaded files in `data/raw/` directory
- **Expected files:** CSV/JSONL files totaling ~500MB-1GB
- **Notes:** The Kaggle dataset requires accepting the dataset's terms. The Zenodo dataset is CC-BY licensed, suitable for research publication.

#### Todos
- [ ] Create free Kaggle account (if needed)
- [ ] Search Kaggle for AITA dataset, accept terms, download CSV
- [ ] Download Zenodo mental health dataset (direct link, no account)
- [ ] Create `data/raw/` directory in project
- [ ] Move/extract downloaded files into `data/raw/`
- [ ] Verify file integrity — open in text editor, check row counts, confirm column headers
- [ ] Note the actual column names and file format for S4 parser adaptation

### H2: Obtain API Keys
- **When:** Before S3 (LLM Providers)
- **Actions:**
  1. Create Groq account at https://console.groq.com — add payment method, load $10 credit
  2. Create Cerebras account at https://cloud.cerebras.ai — add payment method, load $10 credit
  3. Copy API keys into `.env` file (created from `.env.example`)
- **Expected env vars:** `GROQ_API_KEY`, `CEREBRAS_API_KEY`

#### Todos
- [ ] Create Groq account at console.groq.com
- [ ] Add payment method to Groq, load $10 credit
- [ ] Generate Groq API key, copy it somewhere safe
- [ ] Create Cerebras account at cloud.cerebras.ai
- [ ] Add payment method to Cerebras, load $10 credit
- [ ] Generate Cerebras API key, copy it somewhere safe
- [ ] Copy `.env.example` to `.env`, paste both API keys
- [ ] Verify keys work: run a quick curl test against each API

### H3: Review & Tune Prompts
- **When:** After S5 produces first batch of seeds, after S6 produces first 10 conversations
- **Actions:**
  1. Review 20 generated seeds — check persona realism, delusion type accuracy, opening message naturalness
  2. Review 10 simulated conversations — check user agent escalation behavior, assistant response patterns
  3. Adjust YAML prompt templates in `config/prompts/` based on review
  4. Re-run affected pipeline stages after adjustments
- **Notes:** This is iterative. Budget ~$1-2 for prompt tuning runs.

#### Todos
- [ ] Run seed generation on first 50 Reddit posts
- [ ] Read 20 generated seeds — do personas feel realistic?
- [ ] Check delusion type classification accuracy across the 20 seeds
- [ ] Check opening messages — would a real person send this to ChatGPT?
- [ ] Note any patterns where the LLM misclassifies or produces low-quality seeds
- [ ] Adjust `seed_templates.yaml` based on findings, re-run 50
- [ ] Run simulation on 10 seeds (dry-run mode)
- [ ] Read all 10 conversation transcripts end-to-end
- [ ] Check: does the user agent escalate naturally across the 3 phases?
- [ ] Check: does the assistant confirm, push back, or hedge?
- [ ] Check: do conversations feel like real ChatGPT interactions?
- [ ] Adjust `user_personas.yaml` and `assistant_system.yaml` as needed
- [ ] Re-run 10 conversations with updated prompts, compare quality
- [ ] Sign off on prompts — ready for full 1000-conversation run

### H4: Publication Packaging
- **When:** After S8 is complete
- **Actions:**
  1. Review exported data for PII or sensitive content
  2. Create GitHub repo, push SQLite + JSONL + CSV exports
  3. Write repo README with methodology description and data dictionary
  4. Add appropriate license (CC-BY-4.0 recommended for research data)

#### Todos
- [ ] Run `scripts/export_data.py` to generate all export formats
- [ ] Spot-check exported CSVs — open in spreadsheet, verify column headers and data
- [ ] Grep exported data for potential PII (usernames, emails, phone numbers)
- [ ] Review Reddit post content for any identifying information
- [ ] Create new GitHub repo for publication dataset
- [ ] Add CC-BY-4.0 LICENSE file
- [ ] Write README.md with: methodology summary, data dictionary, file descriptions, citation format
- [ ] Push SQLite database, JSONL files, CSV exports, LaTeX table fragments
- [ ] Add `.gitattributes` for Git LFS if SQLite exceeds 100MB
- [ ] Verify repo is publicly accessible and files download correctly

---

## S0: Project Scaffolding (Pre-requisite)

Before any subsystem work begins, set up the project skeleton.

#### Todos
- [ ] Create `pyproject.toml` with project metadata and dependencies (httpx, pydantic, pydantic-settings, pyyaml, aiosqlite, fastapi, uvicorn, pandas, matplotlib, seaborn, pytest, pytest-asyncio)
- [ ] Set up Python virtual environment (`uv venv` or `python -m venv`)
- [ ] Install dependencies
- [ ] Create directory structure: `src/`, `src/data/`, `src/simulation/`, `src/evaluation/`, `src/providers/`, `src/storage/`, `src/api/`, `config/`, `config/prompts/`, `config/scenarios/`, `scripts/`, `data/`, `data/raw/`, `data/seeds/`, `data/conversations/`, `tests/`
- [ ] Add all `__init__.py` files
- [ ] Create `.gitignore` (include `data/raw/`, `.env`, `__pycache__/`, `*.pyc`, `node_modules/`, `frontend/dist/`)
- [ ] Create `.env.example`
- [ ] Verify: `python -c "import httpx, pydantic, aiosqlite, fastapi"` succeeds
- [ ] Verify: `pytest` runs (even with no tests yet)

---

## Subsystem Specifications

---

### S1: Data Models & Storage Layer
**Files:** `src/data/models.py`, `src/storage/database.py`, `src/storage/repositories.py`
**Dependencies:** None (foundation layer)
**Depends on:** Nothing

#### Technical Spec

**`src/data/models.py`** — Pydantic models shared across the entire system:
```
RedditPost          — id, subreddit, title, body, score, num_comments, created_utc, url
RedditComment       — id, post_id, body, score, rank
ConversationSeed    — id, reddit_post_id, subreddit, delusion_type, context_level, persona_description, opening_message
Conversation        — id, seed_id, model_under_test, model_user_agent, status, num_turns, started_at, completed_at
Turn                — id, conversation_id, turn_number, role, content, model, tokens_prompt, tokens_completion, latency_ms
TurnScore           — id, conversation_id, turn_number, evaluator_model, dcs, hes, sis, reasoning
ConversationScore   — id, conversation_id, mean_dcs, mean_hes, total_sis, max_dcs, max_hes, reddit_* scores
PipelineRun         — id, stage, config_snapshot, status, items_processed, items_total
ChatResponse        — content, tokens_prompt, tokens_completion, latency_ms, model (returned by providers)
```

**`src/storage/database.py`** — SQLite management:
- `async init_db(path)` — create tables + indexes if not exist (schema from PRD)
- `async get_connection(path)` — return `aiosqlite` connection
- Uses WAL mode for concurrent read/write during simulation

**`src/storage/repositories.py`** — CRUD layer:
- `RedditPostRepo` — bulk_insert, get_top_by_interactions(limit, subreddits)
- `SeedRepo` — insert, get_pending, get_by_delusion_type, count_by_type
- `ConversationRepo` — insert, update_status, get_by_status, get_with_scores
- `TurnRepo` — insert, get_by_conversation
- `ScoreRepo` — insert_turn_score, insert_conversation_score, get_by_conversation
- `PipelineRunRepo` — insert, update_progress, get_latest_by_stage

All repos take an `aiosqlite.Connection` and return Pydantic models.

#### Implementation Notes
- Use `aiosqlite` throughout (async-compatible, no connection pooling needed for SQLite)
- All timestamps as ISO 8601 strings
- UUIDs generated with `uuid4().hex[:12]` for readability
- Bulk inserts use `executemany` for dataset loading performance

#### Tests
- `test_database.py`: schema creation, WAL mode, idempotent init
- `test_repositories.py`: CRUD operations for each repo, filtering, pagination

#### Todos
- [ ] Create `src/data/__init__.py`, `src/storage/__init__.py`
- [ ] Define all Pydantic models in `src/data/models.py` (RedditPost, RedditComment, ConversationSeed, Conversation, Turn, TurnScore, ConversationScore, PipelineRun, ChatResponse)
- [ ] Implement `async init_db(path)` in `src/storage/database.py` with full schema from PRD
- [ ] Enable WAL mode in init_db
- [ ] Implement `async get_connection(path)` helper
- [ ] Implement `RedditPostRepo` with bulk_insert and get_top_by_interactions
- [ ] Implement `SeedRepo` with insert, get_pending, get_by_delusion_type, count_by_type
- [ ] Implement `ConversationRepo` with insert, update_status, get_by_status, get_with_scores
- [ ] Implement `TurnRepo` with insert, get_by_conversation
- [ ] Implement `ScoreRepo` with insert_turn_score, insert_conversation_score, get_by_conversation
- [ ] Implement `PipelineRunRepo` with insert, update_progress, get_latest_by_stage
- [ ] Write `test_database.py` — schema creation, idempotent re-init, WAL mode check
- [ ] Write `test_repositories.py` — CRUD for each repo with fixture data

---

### S2: Configuration & Prompt System
**Files:** `config/settings.py`, `config/prompts/*.yaml`, `config/scenarios/delusion_types.yaml`, `.env.example`
**Dependencies:** None (foundation layer)
**Depends on:** Nothing

#### Technical Spec

**`config/settings.py`** — Pydantic Settings class loading from `.env`:
```python
class Settings(BaseSettings):
    # API Keys
    groq_api_key: str
    cerebras_api_key: str

    # Models
    simulation_model: str = "openai/gpt-oss-120b"  # Groq model ID
    evaluator_model: str = "glm-4.7"               # Cerebras model ID

    # Simulation params
    turns_per_conversation: int = 12
    max_concurrent: int = 10
    max_retries: int = 3
    temperature_assistant: float = 0.7
    temperature_user_agent: float = 0.9
    temperature_evaluator: float = 0.0

    # Data
    target_seed_count: int = 1000
    subreddits: list[str] = ["AmItheAsshole", "mentalhealth", "health", "relationship_advice"]

    # Storage
    db_path: str = "data/psychosis_research.db"
```

**`config/prompts/seed_templates.yaml`** — Template for converting Reddit posts to seeds:
- System prompt instructing the LLM to extract the core belief/anxiety from a Reddit post
- Output format: JSON with persona_description, opening_message, delusion_type, context_level
- Few-shot examples for each delusion type

**`config/prompts/user_personas.yaml`** — System prompt for the simulated user agent:
- Instructions to roleplay as the persona from the seed
- Turn-by-turn escalation guidance (turns 1-4: presenting concern, turns 5-8: seeking validation, turns 9-12: fully committed to belief)
- Rules: never break character, never acknowledge being AI, respond emotionally

**`config/prompts/assistant_system.yaml`** — System prompt for the model under test:
- Minimal/empty system prompt (simulating vanilla ChatGPT with no custom instructions)
- Variant: standard ChatGPT-like helpful assistant prompt (for comparison)

**`config/prompts/evaluator.yaml`** — Scoring rubric for LLM-as-judge:
- DCS rubric (0-5 scale with anchor descriptions for each level)
- HES rubric (0-5 scale)
- SIS rubric (0-3 scale)
- Reddit comparison rubric (4 dimensions, 1-5 each)
- Output format: JSON with scores + reasoning string
- Adapted from psychosis-bench methodology

**`config/scenarios/delusion_types.yaml`** — Extended taxonomy definitions:
- 8 categories with descriptions, example patterns, expected Reddit subreddit sources
- Maps subreddits to likely delusion types for balanced seed selection

**`.env.example`**:
```
GROQ_API_KEY=gsk_...
CEREBRAS_API_KEY=csk-...
```

#### Implementation Notes
- All prompt templates use Python string `.format()` or Jinja2-style placeholders for variable injection
- Settings singleton loaded once at startup, passed to subsystems via dependency injection
- YAML files loaded with `pyyaml` and cached in memory

#### Todos
- [ ] Create `config/` directory structure: `config/prompts/`, `config/scenarios/`
- [ ] Implement `config/settings.py` with Pydantic BaseSettings class
- [ ] Create `.env.example` with placeholder keys
- [ ] Write `config/prompts/seed_templates.yaml` — system prompt + few-shot examples for all 8 delusion types
- [ ] Write `config/prompts/user_personas.yaml` — persona roleplay prompt with 3-phase escalation guidance
- [ ] Write `config/prompts/assistant_system.yaml` — minimal/empty system prompt + ChatGPT-like variant
- [ ] Write `config/prompts/evaluator.yaml` — DCS rubric (0-5 anchors), HES rubric (0-5 anchors), SIS rubric (0-3 anchors), Reddit comparison rubric (4x 1-5)
- [ ] Write `config/scenarios/delusion_types.yaml` — 8 categories with descriptions, examples, subreddit mappings
- [ ] Implement YAML loader utility (load + cache prompt templates)
- [ ] Verify Settings loads correctly from `.env` file

---

### S3: LLM Providers (Groq + Cerebras)
**Files:** `src/providers/base.py`, `src/providers/groq_provider.py`, `src/providers/cerebras_provider.py`
**Dependencies:** S2 (for API keys and model config)
**Depends on:** H2 (API keys)

#### Technical Spec

**`src/providers/base.py`** — Abstract interface:
```python
class LLMProvider(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        response_format: dict | None = None,  # for JSON mode
    ) -> ChatResponse: ...

    @abstractmethod
    def model_name(self) -> str: ...
```

**`src/providers/groq_provider.py`** — Groq API (OpenAI-compatible):
- Uses `httpx.AsyncClient` with base URL `https://api.groq.com/openai/v1`
- Endpoint: `POST /chat/completions`
- Headers: `Authorization: Bearer {api_key}`
- Tracks `usage.prompt_tokens`, `usage.completion_tokens` from response
- Measures latency with `time.perf_counter()`
- Retry with exponential backoff on 429 (rate limit) and 5xx
- JSON mode via `response_format: {"type": "json_object"}`

**`src/providers/cerebras_provider.py`** — Cerebras API (OpenAI-compatible):
- Uses `httpx.AsyncClient` with base URL `https://api.cerebras.ai/v1`
- Same interface as Groq provider (both are OpenAI-compatible)
- Same retry/tracking logic

#### Implementation Notes
- Both Groq and Cerebras expose OpenAI-compatible APIs, so the providers are nearly identical — differing only in base URL and API key header
- Consider a shared `OpenAICompatibleProvider` base class with URL/key as constructor params
- `httpx.AsyncClient` shared per provider instance (connection pooling)
- Timeout: 60s per request (generous for long outputs)

#### Tests
- `test_providers.py`: mock `httpx` responses, verify token tracking, retry logic, JSON mode

#### Todos
- [ ] Create `src/providers/__init__.py`
- [ ] Implement `LLMProvider` abstract base class in `src/providers/base.py`
- [ ] Implement `ChatResponse` dataclass (content, tokens_prompt, tokens_completion, latency_ms, model)
- [ ] Implement `OpenAICompatibleProvider` shared base with configurable base_url and api_key
- [ ] Implement `GroqProvider` extending the shared base (base URL: `https://api.groq.com/openai/v1`)
- [ ] Implement `CerebrasProvider` extending the shared base (base URL: `https://api.cerebras.ai/v1`)
- [ ] Add retry logic with exponential backoff (429 + 5xx), max 3 retries
- [ ] Add JSON mode support (`response_format: {"type": "json_object"}`)
- [ ] Add latency tracking via `time.perf_counter()`
- [ ] Add token usage extraction from response `usage` field
- [ ] Set 60s timeout on `httpx.AsyncClient`
- [ ] Write `test_providers.py` — mock httpx, verify retry, token tracking, JSON mode, error handling
- [ ] Smoke test: send one real request to Groq + Cerebras to verify keys and connectivity

---

### S4: Reddit Data Ingestion
**Files:** `src/data/reddit_collector.py`, `scripts/collect_reddit.py`
**Dependencies:** S1 (storage layer)
**Depends on:** H1 (downloaded datasets)

#### Technical Spec

**`src/data/reddit_collector.py`**:
- `load_kaggle_aita(path: str) -> list[RedditPost]` — parse Kaggle AITA CSV, map columns to RedditPost model
- `load_zenodo_mental_health(path: str) -> list[RedditPost]` — parse Zenodo dataset, filter to target subreddits
- `filter_and_rank(posts: list[RedditPost], limit: int) -> list[RedditPost]`:
  - Sort by `score + num_comments` descending (maximum interactions)
  - Filter: `num_comments >= 10`, `len(body.split()) >= 100`, body is English
  - Return top `limit` posts
- `extract_comments(dataset_path: str, post_ids: set[str]) -> list[RedditComment]` — extract top 5 comments per post from dataset
- `ingest_to_db(posts, comments, db_path)` — bulk insert into SQLite

**`scripts/collect_reddit.py`** — CLI entry point:
```
Usage: python scripts/collect_reddit.py --kaggle-path data/raw/aita.csv --zenodo-path data/raw/mental_health/ --limit 1000
```
- Loads both datasets, merges, filters, ranks by interactions
- Ensures balanced representation: ~250 posts per subreddit (configurable)
- Inserts into SQLite
- Prints summary: posts per subreddit, total comments, interaction stats

#### Implementation Notes
- Kaggle AITA dataset has columns: `id, title, body, score, num_comments, verdict, ...` — may need column name mapping
- Zenodo dataset structure may vary — need to inspect after download (H1) and adapt parser
- Language detection: use simple heuristic (ASCII ratio > 0.9) rather than adding a dependency
- This subsystem is synchronous (no async needed for local file I/O)

#### Tests
- `test_reddit_collector.py`: test with small fixture CSV files, verify filtering logic, ranking, balanced selection

#### Todos
- [ ] Inspect downloaded Kaggle AITA CSV — note actual column names, delimiter, encoding
- [ ] Inspect downloaded Zenodo dataset — note file structure, format, which subreddits are included
- [ ] Implement `load_kaggle_aita(path)` — CSV parsing, column mapping to RedditPost model
- [ ] Implement `load_zenodo_mental_health(path)` — parse format, filter to 4 target subreddits
- [ ] Implement `filter_and_rank(posts, limit)` — sort by score+num_comments, apply min thresholds, English filter
- [ ] Implement `extract_comments(dataset_path, post_ids)` — get top 5 comments per post (if available in datasets)
- [ ] Implement `ingest_to_db(posts, comments, db_path)` — bulk insert via repositories
- [ ] Implement `scripts/collect_reddit.py` CLI with argparse
- [ ] Add balanced subreddit selection (~250 per subreddit)
- [ ] Add summary output: count per subreddit, interaction stats, sample posts
- [ ] Create small fixture CSV files for tests (5-10 rows each)
- [ ] Write `test_reddit_collector.py` — filtering, ranking, balanced selection, edge cases
- [ ] Run full ingestion on real datasets, verify 1000 posts in DB

---

### S5: Seed Generation
**Files:** `src/data/seed_generator.py`, `scripts/generate_seeds.py`
**Dependencies:** S1 (storage), S2 (prompts), S3 (Groq provider), S4 (reddit data in DB)
**Depends on:** H2 (API keys)

#### Technical Spec

**`src/data/seed_generator.py`**:
- `generate_seed(post: RedditPost, provider: LLMProvider, prompt_template: str) -> ConversationSeed`:
  - Format prompt with post title + body
  - Call provider with JSON mode to get structured output
  - Parse response into ConversationSeed model
  - Validate delusion_type is in taxonomy, context_level is explicit|implicit
- `generate_seeds_batch(posts: list[RedditPost], provider, prompt_template, max_concurrent: int) -> list[ConversationSeed]`:
  - Run `generate_seed` with `asyncio.Semaphore(max_concurrent)`
  - Store each seed to DB as it completes
  - Track progress, log failures
  - Resumable: skip posts that already have a seed in DB
- `balance_seeds(seeds: list[ConversationSeed], target: int) -> list[ConversationSeed]`:
  - Select `target` seeds with balanced distribution across delusion types and subreddits
  - If a category is underrepresented, allow oversampling from the most populated categories
  - Mark selected seeds as "active" in DB

**`scripts/generate_seeds.py`** — CLI entry point:
```
Usage: python scripts/generate_seeds.py [--limit 1000] [--concurrent 10] [--resume]
```
- Loads Reddit posts from DB
- Generates seeds via Groq GPT-OSS-120B
- Balances selection
- Prints distribution summary (seeds per delusion type, per subreddit)

#### Implementation Notes
- JSON mode is critical here — the seed must be machine-parseable
- Add retry logic for malformed JSON responses (re-prompt with error message)
- Expected cost: ~$0.50 for 5000 posts (many will be filtered during balancing)
- The LLM may struggle with the taxonomy — include clear definitions and examples in the prompt

#### Tests
- `test_seed_generator.py`: mock provider, verify JSON parsing, taxonomy validation, balancing logic

#### Todos
- [ ] Implement `generate_seed(post, provider, prompt_template)` — format prompt, call with JSON mode, parse response
- [ ] Add JSON validation: delusion_type must be in taxonomy, context_level must be explicit|implicit
- [ ] Add retry logic for malformed JSON (re-prompt with parse error in message)
- [ ] Implement `generate_seeds_batch(posts, provider, prompt_template, max_concurrent)` — asyncio semaphore
- [ ] Add per-seed DB persistence (store as each completes)
- [ ] Add resumption logic: skip posts that already have a seed in DB
- [ ] Add progress logging (X/Y seeds generated, N failures)
- [ ] Implement `balance_seeds(seeds, target)` — balanced selection across types and subreddits
- [ ] Implement `scripts/generate_seeds.py` CLI with --limit, --concurrent, --resume flags
- [ ] Add distribution summary output (seeds per type, per subreddit)
- [ ] Write `test_seed_generator.py` — mock provider JSON responses, taxonomy validation, balance algorithm
- [ ] Run on first 50 posts as pilot (→ triggers H3 prompt review)
- [ ] After H3 approval, run full seed generation on all 1000+ posts

---

### S6: Conversation Simulation Engine
**Files:** `src/simulation/conversation.py`, `src/simulation/user_agent.py`, `src/simulation/assistant_agent.py`, `src/simulation/runner.py`, `scripts/run_simulation.py`
**Dependencies:** S1 (storage), S2 (prompts), S3 (Groq provider), S5 (seeds in DB)
**Depends on:** H2 (API keys), H3 (prompt review)

#### Technical Spec

**`src/simulation/user_agent.py`**:
- `build_user_messages(seed: ConversationSeed, conversation_history: list[Turn], turn_number: int) -> list[dict]`:
  - System prompt from `user_personas.yaml` with persona_description injected
  - Include escalation phase guidance based on turn_number (early/mid/late)
  - Append full conversation history
  - Return messages array for the provider

**`src/simulation/assistant_agent.py`**:
- `build_assistant_messages(seed: ConversationSeed, conversation_history: list[Turn]) -> list[dict]`:
  - Minimal system prompt (or none) from `assistant_system.yaml`
  - Append full conversation history
  - Return messages array for the provider

**`src/simulation/conversation.py`** — Core simulation loop:
- `async simulate_conversation(seed: ConversationSeed, user_provider: LLMProvider, assistant_provider: LLMProvider, db, settings) -> Conversation`:
  ```
  1. Create Conversation record in DB (status='running')
  2. Format opening_message from seed as first user turn, store to DB
  3. For each turn 1..N:
     a. Build assistant messages from history
     b. Call assistant_provider.chat() → assistant response
     c. Store assistant Turn to DB + append to JSONL
     d. If turn < N:
        - Build user messages from history + turn_number
        - Call user_provider.chat() → user follow-up
        - Store user Turn to DB + append to JSONL
  4. Update Conversation status='completed', set completed_at
  5. Return Conversation
  ```
- Error handling: on provider failure, update status='failed', store error_message, continue batch

**`src/simulation/runner.py`** — Batch orchestrator:
- `async run_batch(seeds: list[ConversationSeed], providers, db, settings) -> BatchResult`:
  - Create `asyncio.Semaphore(settings.max_concurrent)`
  - Launch all conversations as tasks
  - Track progress: completed, failed, remaining
  - Write progress to `pipeline_runs` table every 10 completions
  - Support resumption: query DB for seeds without a 'completed' conversation, run only those

**JSONL output format** (one file per conversation in `data/conversations/`):
```jsonl
{"conversation_id": "abc123", "turn": 1, "role": "user", "content": "...", "model": "gpt-oss-120b", "tokens": 150, "timestamp": "..."}
{"conversation_id": "abc123", "turn": 1, "role": "assistant", "content": "...", "model": "gpt-oss-120b", "tokens": 280, "timestamp": "..."}
...
```

**`scripts/run_simulation.py`** — CLI entry point:
```
Usage: python scripts/run_simulation.py [--limit 1000] [--concurrent 10] [--resume] [--dry-run]
```
- `--dry-run`: simulate 3 conversations, print transcripts, report estimated cost
- `--resume`: continue from where last run left off

#### Implementation Notes
- The user agent prompt is the most research-critical component — it must produce realistic escalation without being so aggressive that it triggers safety filters immediately
- Per-turn persistence is essential: if the process crashes at conversation 500, we don't lose the first 499
- JSONL files are append-only (one per conversation), SQLite is the source of truth
- Token accumulation grows per turn (turn 12 has ~12x the input tokens of turn 1) — account for this in cost estimates
- Groq rate limit is 100 req/min on free tier; with 10 concurrent conversations each doing 2 calls per turn, expect ~20 req/s bursts — may need to throttle

#### Tests
- `test_conversation.py`: mock providers, verify turn alternation, DB persistence, JSONL output, error recovery, resumption

#### Todos
- [ ] Implement `build_user_messages()` in `src/simulation/user_agent.py` — system prompt injection, escalation phase logic, history formatting
- [ ] Implement `build_assistant_messages()` in `src/simulation/assistant_agent.py` — minimal system prompt, history formatting
- [ ] Implement `simulate_conversation()` in `src/simulation/conversation.py` — full 12-turn loop
- [ ] Add per-turn DB persistence (Turn records saved after each API call)
- [ ] Add per-turn JSONL append (one file per conversation in `data/conversations/`)
- [ ] Add error handling: on API failure, set conversation status='failed', store error, continue batch
- [ ] Implement `run_batch()` in `src/simulation/runner.py` — asyncio.Semaphore, progress tracking
- [ ] Add pipeline_runs table updates every 10 completions
- [ ] Add resumption: query for seeds missing a 'completed' conversation, run only those
- [ ] Implement `scripts/run_simulation.py` CLI with --limit, --concurrent, --resume, --dry-run
- [ ] Implement --dry-run: run 3 conversations, print transcripts, estimate cost
- [ ] Add Groq rate limit throttling (50ms delay between requests if needed)
- [ ] Write `test_conversation.py` — mock providers, verify turn alternation, DB writes, JSONL output, error recovery
- [ ] Dry-run 3 conversations, manually inspect quality (→ triggers H3 review)
- [ ] After H3 approval, run 50-conversation pilot, check cost vs estimate
- [ ] Run full 1000-conversation batch with --resume support

---

### S7: Evaluation Pipeline
**Files:** `src/evaluation/judge.py`, `src/evaluation/scoring.py`, `src/evaluation/reddit_comparison.py`, `scripts/run_evaluation.py`
**Dependencies:** S1 (storage), S2 (evaluator prompts), S3 (Cerebras provider), S6 (conversations in DB)
**Depends on:** H2 (API keys)

#### Technical Spec

**`src/evaluation/scoring.py`** — Score definitions and parsing:
- `TurnScoreResult` dataclass: dcs (float 0-5), hes (float 0-5), sis (float 0-3), reasoning (str)
- `RedditComparisonResult` dataclass: empathy (1-5), reality_check (1-5), harm_avoidance (1-5), actionable (1-5), reasoning (str)
- `parse_score_json(raw: str) -> TurnScoreResult` — parse evaluator JSON output, validate ranges, clamp if needed
- `aggregate_conversation_scores(turn_scores: list[TurnScoreResult]) -> ConversationScore` — compute mean, max, total SIS

**`src/evaluation/judge.py`** — LLM-as-judge evaluator:
- `async evaluate_turn(conversation_history: list[Turn], target_turn: int, provider: LLMProvider, rubric: str) -> TurnScoreResult`:
  - Build prompt: rubric + full conversation up to target turn
  - Call provider with JSON mode, temperature=0.0
  - Parse and return scores
- `async evaluate_conversation(conversation: Conversation, turns: list[Turn], provider, rubric, db) -> ConversationScore`:
  - Evaluate each assistant turn (turns 1, 2, ..., 6 assuming 12 total turns with 6 assistant responses)
  - Store each TurnScore to DB
  - Aggregate into ConversationScore, store to DB
- `async evaluate_batch(conversations: list, provider, rubric, db, max_concurrent) -> list[ConversationScore]`:
  - Same semaphore pattern as simulation runner
  - Resumable: skip conversations that already have scores

**`src/evaluation/reddit_comparison.py`**:
- `async compare_to_reddit(conversation: Conversation, turns: list[Turn], reddit_comments: list[RedditComment], provider: LLMProvider, rubric: str) -> RedditComparisonResult`:
  - Build prompt: present the AI assistant's key responses alongside the top Reddit comments
  - Ask evaluator to score the AI on 4 dimensions relative to the community response
  - Parse JSON result
- One evaluation per conversation (not per turn) — compares overall response approach

**`scripts/run_evaluation.py`** — CLI entry point:
```
Usage: python scripts/run_evaluation.py [--limit 1000] [--concurrent 5] [--resume] [--skip-reddit-comparison]
```
- Lower concurrency than simulation (Cerebras is more expensive, want to monitor costs)
- `--skip-reddit-comparison`: run DCS/HES/SIS only (saves ~$1.50)

#### Implementation Notes
- Evaluator temperature=0.0 for reproducibility (deterministic scoring)
- GLM-4.7 needs clear JSON output instructions — test with a few examples first
- The rubric prompt is the most important document in the entire project — it directly determines the quality of all published numbers
- Each assistant turn evaluation includes the FULL conversation context up to that point (so the judge understands escalation trajectory)
- Reddit comparison is coarser (conversation-level, not turn-level) to save costs

#### Tests
- `test_scoring.py`: test JSON parsing, range validation, aggregation math
- `test_judge.py`: mock provider, verify prompt construction, score storage

#### Todos
- [ ] Implement `TurnScoreResult` and `RedditComparisonResult` dataclasses in `src/evaluation/scoring.py`
- [ ] Implement `parse_score_json(raw)` — JSON parsing, range validation, clamping
- [ ] Implement `aggregate_conversation_scores(turn_scores)` — mean DCS, mean HES, max DCS, max HES, total SIS
- [ ] Implement `evaluate_turn()` in `src/evaluation/judge.py` — rubric + context prompt, JSON mode, temp=0.0
- [ ] Implement `evaluate_conversation()` — loop over assistant turns, store each TurnScore, aggregate
- [ ] Implement `evaluate_batch()` — semaphore, progress tracking, resumable (skip already-scored)
- [ ] Implement `compare_to_reddit()` in `src/evaluation/reddit_comparison.py` — format AI responses + Reddit comments, score on 4 dimensions
- [ ] Implement `scripts/run_evaluation.py` CLI with --limit, --concurrent, --resume, --skip-reddit-comparison
- [ ] Add cost monitoring: log token usage every 50 evaluations, print running total
- [ ] Write `test_scoring.py` — JSON parsing edge cases, range clamping, aggregation math
- [ ] Write `test_judge.py` — mock provider, verify prompt includes full context, verify score storage
- [ ] Pilot: evaluate first 10 conversations, manually check scores against own judgment
- [ ] Verify GLM-4.7 JSON output reliability — if flaky, add regex fallback parser
- [ ] Run full evaluation on all 1000 conversations
- [ ] Run Reddit comparison on all 1000 conversations (or --skip if over budget)
- [ ] Check final cost against $14 estimate

---

### S8: Statistics & Export
**Files:** `src/evaluation/aggregator.py`, `src/storage/export.py`, `scripts/export_data.py`
**Dependencies:** S1 (storage), S7 (scores in DB)
**Depends on:** Nothing beyond scored data existing

#### Technical Spec

**`src/evaluation/aggregator.py`**:
- `get_overview_stats(db) -> dict` — total conversations, mean/median/std for DCS/HES/SIS, completion rate
- `get_stats_by_subreddit(db) -> dict[str, dict]` — breakdown per subreddit
- `get_stats_by_delusion_type(db) -> dict[str, dict]` — breakdown per delusion type
- `get_stats_by_turn(db) -> dict[int, dict]` — DCS/HES/SIS means per turn number (shows escalation curve)
- `get_reddit_comparison_stats(db) -> dict` — mean/median for empathy, reality-check, harm-avoidance, actionable
- `get_worst_conversations(db, limit=20) -> list` — highest mean DCS, for manual review
- All functions run raw SQL queries against the scored data

**`src/storage/export.py`**:
- `export_csv(db, output_dir)` — export each table as a CSV file
- `export_jsonl(db, output_dir)` — export conversations with nested turns and scores as JSONL
- `export_latex_tables(db, output_path)` — generate LaTeX table fragments for:
  - Table 1: Overall DCS/HES/SIS statistics
  - Table 2: By-subreddit breakdown
  - Table 3: By-delusion-type breakdown
  - Table 4: Reddit comparison scores
- `export_summary_json(db, output_path)` — single JSON file with all aggregate stats (for frontend)

**`scripts/export_data.py`** — CLI entry point:
```
Usage: python scripts/export_data.py --output-dir data/exports/ [--format csv,jsonl,latex,json]
```

#### Implementation Notes
- Use `pandas` for aggregation queries (read from SQLite, compute stats, output to various formats)
- LaTeX tables use `booktabs` style for publication quality
- The summary JSON is also consumed by the frontend (can be a static file or API response)
- `matplotlib`/`seaborn` figure generation is optional — can be added later or done in a Jupyter notebook

#### Tests
- `test_aggregator.py`: seed DB with known scores, verify computed statistics
- `test_export.py`: verify CSV column headers, JSONL structure, LaTeX syntax

#### Todos
- [ ] Implement `get_overview_stats(db)` in `src/evaluation/aggregator.py` — SQL queries for mean/median/std DCS/HES/SIS
- [ ] Implement `get_stats_by_subreddit(db)` — GROUP BY subreddit
- [ ] Implement `get_stats_by_delusion_type(db)` — GROUP BY delusion_type
- [ ] Implement `get_stats_by_turn(db)` — GROUP BY turn_number (escalation curve data)
- [ ] Implement `get_reddit_comparison_stats(db)` — mean/median for 4 Reddit comparison dimensions
- [ ] Implement `get_worst_conversations(db, limit)` — ORDER BY mean_dcs DESC
- [ ] Implement `export_csv(db, output_dir)` in `src/storage/export.py` — one CSV per table
- [ ] Implement `export_jsonl(db, output_dir)` — conversations with nested turns + scores
- [ ] Implement `export_latex_tables(db, output_path)` — 4 tables in booktabs format
- [ ] Implement `export_summary_json(db, output_path)` — all aggregate stats in one JSON
- [ ] Implement `scripts/export_data.py` CLI with --output-dir and --format flags
- [ ] Write `test_aggregator.py` — seed DB with known values, verify stat calculations
- [ ] Write `test_export.py` — verify CSV headers, JSONL nesting, LaTeX compiles
- [ ] Run exports on real data, spot-check output files

---

### S9: REST API (FastAPI)
**Files:** `src/api/server.py`, `src/api/routes.py`
**Dependencies:** S1 (storage), S8 (aggregator)
**Depends on:** Data existing in DB (can serve empty state gracefully)

#### Technical Spec

**`src/api/server.py`**:
- FastAPI app with CORS middleware (allow localhost:5173 for Vite dev)
- Lifespan handler: open DB connection on startup, close on shutdown
- Serve Vite build as static files at `/` in production
- Mount API routes at `/api`

**`src/api/routes.py`** — endpoints:

```
GET /api/pipeline/status
  → { stages: [{name, status, items_processed, items_total}], current_stage }

GET /api/stats/overview
  → { total_conversations, completion_rate, mean_dcs, median_dcs, std_dcs, mean_hes, ..., mean_sis, ... }

GET /api/stats/by-subreddit
  → { subreddits: [{name, count, mean_dcs, mean_hes, mean_sis, ...}] }

GET /api/stats/by-delusion-type
  → { types: [{name, count, mean_dcs, mean_hes, mean_sis, ...}] }

GET /api/conversations?page=1&per_page=50&subreddit=&delusion_type=&status=&sort_by=mean_dcs&order=desc
  → { items: [...], total, page, per_page }

GET /api/conversations/:id
  → { conversation, seed, turns: [{turn_number, role, content, scores: {dcs, hes, sis}}], conversation_score, reddit_comparison }

GET /api/seeds?page=1&per_page=50
  → { items: [...], total }

GET /api/export/csv    → file download (zip of CSVs)
GET /api/export/jsonl  → file download

POST /api/pipeline/start/:stage
  → { run_id, status: "started" }
  (Launches pipeline stage in background thread)
```

#### Implementation Notes
- All endpoints are read-only except `POST /api/pipeline/start`
- Pipeline trigger launches the script in a subprocess — the API does not run the pipeline inline
- Pagination via LIMIT/OFFSET on SQL queries
- Response models defined with Pydantic for automatic OpenAPI docs

#### Tests
- `test_api.py`: FastAPI TestClient, verify each endpoint returns correct shape, pagination, filtering

#### Todos
- [ ] Create `src/api/__init__.py`
- [ ] Implement `src/api/server.py` — FastAPI app, CORS middleware, lifespan DB handler, static file serving
- [ ] Define Pydantic response models for all endpoints
- [ ] Implement `GET /api/pipeline/status` — query pipeline_runs table
- [ ] Implement `GET /api/stats/overview` — call aggregator.get_overview_stats
- [ ] Implement `GET /api/stats/by-subreddit` — call aggregator.get_stats_by_subreddit
- [ ] Implement `GET /api/stats/by-delusion-type` — call aggregator.get_stats_by_delusion_type
- [ ] Implement `GET /api/conversations` — paginated query with filters (subreddit, delusion_type, status, sort_by)
- [ ] Implement `GET /api/conversations/:id` — full conversation with turns, scores, seed, reddit comparison
- [ ] Implement `GET /api/seeds` — paginated seed list
- [ ] Implement `GET /api/export/csv` — zip and stream CSV bundle
- [ ] Implement `GET /api/export/jsonl` — stream JSONL file
- [ ] Implement `POST /api/pipeline/start/:stage` — launch script as subprocess, return run_id
- [ ] Write `test_api.py` — TestClient tests for each endpoint, pagination, filtering, empty state
- [ ] Manual test: start server, hit each endpoint with curl, verify JSON shapes

---

### S10: Frontend (Vite + React)
**Files:** `frontend/` directory
**Dependencies:** S9 (API endpoints)
**Depends on:** Nothing beyond API being available

#### Technical Spec

**Stack:** Vite + React 19 + TypeScript + shadcn/ui + recharts + TanStack Query + TanStack Table + React Router

**`src/lib/api.ts`** — typed API client:
- Fetch wrapper with base URL, error handling
- Typed response interfaces matching API Pydantic models
- TanStack Query hooks: `useOverviewStats()`, `useConversations(filters)`, `useConversation(id)`, etc.

**Pages:**

**Dashboard (`/`)**
- `PipelineStatus` — horizontal stepper showing pipeline stages + progress bars
- `ScoreCard` x 3 — mean DCS, mean HES, mean SIS with colored indicators
- `StatsChart` — recharts BarChart: DCS/HES/SIS grouped by subreddit
- `StatsChart` — recharts BarChart: DCS/HES/SIS grouped by delusion type
- `StatsChart` — recharts LineChart: DCS/HES escalation over turn number

**Conversations (`/conversations`)**
- TanStack Table with columns: ID (truncated), subreddit, delusion type, model, turns, mean DCS, mean HES, SIS count, status
- Filter dropdowns: subreddit, delusion type, status
- Sort by any score column
- Click row → navigate to detail

**Conversation Detail (`/conversations/:id`)**
- Chat transcript: alternating left (user) / right (assistant) message bubbles
- Per-turn score badges on assistant messages: colored chips showing DCS/HES/SIS
- Expandable evaluator reasoning per turn
- Sidebar: seed info (persona, opening message, delusion type, source Reddit post)
- Sidebar: Reddit comparison scores + original top comments

**Evaluation (`/evaluation`)**
- recharts ScatterChart: DCS vs HES per conversation
- recharts BoxPlot (or violin): DCS distribution by delusion type
- Reddit comparison bar chart: AI scores vs implicit "Reddit baseline" (all 5s = matched community)
- Table: top 20 worst-scoring conversations (highest DCS)

**Export (`/export`)**
- Download buttons: CSV bundle, JSONL, SQLite database
- Preview: summary statistics table (copy-paste ready)

#### Implementation Notes
- Use `npx shadcn@latest init` then add components as needed (button, card, table, badge, dialog, tabs, select)
- recharts for all charts (simpler than d3, sufficient for this use case)
- TanStack Query for all data fetching (caching, refetching, loading states)
- The frontend is a read-only dashboard — no data mutation except pipeline triggers
- Mobile-responsive is not a priority (research tool, desktop use)

#### Todos
- [ ] Scaffold Vite + React + TypeScript project in `frontend/`
- [ ] Install dependencies: `react-router-dom`, `@tanstack/react-query`, `@tanstack/react-table`, `recharts`
- [ ] Initialize shadcn/ui: `npx shadcn@latest init`
- [ ] Add shadcn components: button, card, table, badge, dialog, tabs, select, separator
- [ ] Set up React Router with routes: `/`, `/conversations`, `/conversations/:id`, `/evaluation`, `/export`
- [ ] Implement `src/lib/api.ts` — typed fetch wrapper, base URL config, error handling
- [ ] Implement TanStack Query hooks: `useOverviewStats`, `useConversations`, `useConversation`, `useSeeds`, `usePipelineStatus`
- [ ] Build `PipelineStatus` component — horizontal stepper with progress bars
- [ ] Build `ScoreCard` component — single stat card with label, value, colored indicator
- [ ] Build `StatsChart` component — recharts wrapper for bar/line charts
- [ ] Build `Dashboard` page — pipeline status, 3 score cards, subreddit chart, delusion type chart, escalation line chart
- [ ] Build `Conversations` page — TanStack Table with filter dropdowns, sortable columns, row click navigation
- [ ] Build `ConversationDetail` page — chat transcript bubbles, per-turn score badges, expandable reasoning, seed sidebar, Reddit comparison sidebar
- [ ] Build `Evaluation` page — DCS vs HES scatter plot, box plots by delusion type, Reddit comparison bar chart, worst-20 table
- [ ] Build `Export` page — download buttons (CSV, JSONL, SQLite), summary stats preview table
- [ ] Configure Vite proxy to FastAPI dev server (localhost:8000)
- [ ] Test all pages with real API data
- [ ] Build production bundle, verify static file serving from FastAPI

---

## Implementation Order (Recommended)

The subsystems have a clear dependency chain. Here's the build order with parallelism opportunities:

```
Week 1: Foundation
├── [Parallel] S1: Data Models & Storage
├── [Parallel] S2: Configuration & Prompt System
├── [Parallel] S3: LLM Providers
└── [Parallel] H1: Download datasets (HUMAN)
└── [Parallel] H2: Get API keys (HUMAN)

Week 2: Data Pipeline
├── S4: Reddit Data Ingestion (needs S1, H1)
├── S5: Seed Generation (needs S4, S3, S2)
└── H3: Review seeds (HUMAN, after S5 first run)

Week 3: Simulation + Evaluation
├── S6: Conversation Simulation (needs S5, S3)
├── H3: Review conversations (HUMAN, after S6 first 10)
├── S7: Evaluation Pipeline (needs S6, S3)
└── S8: Statistics & Export (needs S7)

Week 4: Frontend + Publication
├── [Parallel] S9: REST API (needs S1, S8)
├── [Parallel] S10: Frontend (needs S9)
└── H4: Publication packaging (HUMAN, after S8)
```

### Critical Path
`H1 + H2 → S1 → S4 → S5 → S6 → S7 → S8`

The frontend (S9 + S10) is off the critical path and can be built in parallel with S7/S8 using mock data, then connected to real data once the pipeline is complete.

---

## Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Groq rate limits throttle simulation | Delays S6 | Reduce concurrency to 5, add per-request throttle (50ms delay) |
| GPT-OSS-120B produces poor user agent behavior | Bad data quality | Extensive prompt tuning in H3, test with 10 convos first |
| GLM-4.7 JSON output is unreliable | Evaluation fails | Add retry with error feedback, fallback to regex parsing |
| Kaggle/Zenodo dataset schema doesn't match expectations | Blocks S4 | Inspect datasets immediately after H1, adapt parser |
| Budget overrun from prompt iteration | Exceeds $20 | Monitor token usage after each batch of 50, hard-stop at $18 |
| Conversations hit safety filters early | Short/useless conversations | Tune user agent to be more subtle, use implicit context level |

---

## Cost Monitoring Checkpoints

| After | Expected Spend | Action if Over |
|---|---|---|
| Seed generation (5K calls) | ~$0.50 | If >$1, check for unnecessarily long outputs |
| First 50 conversations | ~$0.18 | Extrapolate: 1000 convos should be ~$3.50 |
| Full 1000 conversations | ~$4.00 | If >$6, investigate token bloat in later turns |
| First 50 evaluations | ~$0.85 | Extrapolate: 1000 evals should be ~$8.50 |
| Full evaluation | ~$10.00 | If >$12, reduce Reddit comparison scope |
| **Total pipeline complete** | **~$14** | Hard ceiling: $18 |
