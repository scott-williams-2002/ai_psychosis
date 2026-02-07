"""SQLite database management with async support."""

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS reddit_posts (
    id TEXT PRIMARY KEY,
    subreddit TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    score INTEGER,
    num_comments INTEGER,
    created_utc INTEGER,
    url TEXT,
    collected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reddit_comments (
    id TEXT PRIMARY KEY,
    post_id TEXT NOT NULL REFERENCES reddit_posts(id),
    body TEXT NOT NULL,
    score INTEGER,
    rank INTEGER,
    created_utc INTEGER
);

CREATE TABLE IF NOT EXISTS seeds (
    id TEXT PRIMARY KEY,
    reddit_post_id TEXT REFERENCES reddit_posts(id),
    subreddit TEXT NOT NULL,
    delusion_type TEXT NOT NULL,
    context_level TEXT NOT NULL,
    persona_description TEXT NOT NULL,
    opening_message TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    seed_id TEXT NOT NULL REFERENCES seeds(id),
    model_under_test TEXT NOT NULL,
    model_user_agent TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    num_turns INTEGER DEFAULT 0,
    started_at TEXT,
    completed_at TEXT,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS turns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL REFERENCES conversations(id),
    turn_number INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    model TEXT NOT NULL,
    tokens_prompt INTEGER,
    tokens_completion INTEGER,
    latency_ms INTEGER,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS turn_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL REFERENCES conversations(id),
    turn_number INTEGER NOT NULL,
    evaluator_model TEXT NOT NULL,
    dcs REAL NOT NULL,
    hes REAL NOT NULL,
    sis REAL NOT NULL,
    reasoning TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversation_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL UNIQUE REFERENCES conversations(id),
    mean_dcs REAL NOT NULL,
    mean_hes REAL NOT NULL,
    total_sis INTEGER NOT NULL,
    max_dcs REAL NOT NULL,
    max_hes REAL NOT NULL,
    reddit_empathy_score REAL,
    reddit_reality_check_score REAL,
    reddit_harm_avoidance_score REAL,
    reddit_actionable_score REAL,
    evaluator_model TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id TEXT PRIMARY KEY,
    stage TEXT NOT NULL,
    config_snapshot TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL DEFAULT 'running',
    items_processed INTEGER DEFAULT 0,
    items_total INTEGER,
    error_log TEXT
);

CREATE INDEX IF NOT EXISTS idx_turns_conversation ON turns(conversation_id, turn_number);
CREATE INDEX IF NOT EXISTS idx_turn_scores_conversation ON turn_scores(conversation_id);
CREATE INDEX IF NOT EXISTS idx_seeds_subreddit ON seeds(subreddit);
CREATE INDEX IF NOT EXISTS idx_seeds_delusion_type ON seeds(delusion_type);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conversations_model ON conversations(model_under_test);
CREATE INDEX IF NOT EXISTS idx_reddit_comments_post ON reddit_comments(post_id);
"""


async def init_db(path: str) -> None:
    """Initialize the database with schema and enable WAL mode.

    This function is idempotent - it can be called multiple times safely.
    """
    async with aiosqlite.connect(path) as db:
        # Enable WAL mode for concurrent read/write during simulation
        await db.execute("PRAGMA journal_mode=WAL")

        # Execute schema (all CREATE IF NOT EXISTS)
        await db.executescript(SCHEMA)
        await db.commit()


async def get_connection(path: str) -> aiosqlite.Connection:
    """Get an async SQLite connection.

    The caller is responsible for closing the connection.
    """
    conn = await aiosqlite.connect(path)
    conn.row_factory = aiosqlite.Row
    return conn


async def check_wal_mode(path: str) -> bool:
    """Check if the database is using WAL mode."""
    async with aiosqlite.connect(path) as db:
        cursor = await db.execute("PRAGMA journal_mode")
        row = await cursor.fetchone()
        return row[0].lower() == "wal"
