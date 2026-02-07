"""Tests for database initialization and management."""

import os
import tempfile

import pytest

from src.storage.database import check_wal_mode, get_connection, init_db


@pytest.fixture
def temp_db_path():
    """Create a temporary database path."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.unlink(path)
    # Also clean up WAL and SHM files
    for ext in ["-wal", "-shm"]:
        wal_path = path + ext
        if os.path.exists(wal_path):
            os.unlink(wal_path)


@pytest.mark.asyncio
async def test_init_db_creates_tables(temp_db_path):
    """Test that init_db creates all expected tables."""
    await init_db(temp_db_path)

    conn = await get_connection(temp_db_path)
    try:
        cursor = await conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        tables = [row[0] for row in await cursor.fetchall()]
    finally:
        await conn.close()

    expected_tables = [
        "conversation_scores",
        "conversations",
        "pipeline_runs",
        "reddit_comments",
        "reddit_posts",
        "seeds",
        "turn_scores",
        "turns",
    ]
    assert tables == expected_tables


@pytest.mark.asyncio
async def test_init_db_creates_indexes(temp_db_path):
    """Test that init_db creates all expected indexes."""
    await init_db(temp_db_path)

    conn = await get_connection(temp_db_path)
    try:
        cursor = await conn.execute(
            "SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        indexes = [row[0] for row in await cursor.fetchall()]
    finally:
        await conn.close()

    expected_indexes = [
        "idx_conversations_model",
        "idx_conversations_status",
        "idx_reddit_comments_post",
        "idx_seeds_delusion_type",
        "idx_seeds_subreddit",
        "idx_turn_scores_conversation",
        "idx_turns_conversation",
    ]
    assert indexes == expected_indexes


@pytest.mark.asyncio
async def test_init_db_is_idempotent(temp_db_path):
    """Test that init_db can be called multiple times safely."""
    await init_db(temp_db_path)
    await init_db(temp_db_path)  # Should not raise

    # Verify tables still exist
    conn = await get_connection(temp_db_path)
    try:
        cursor = await conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        count = (await cursor.fetchone())[0]
    finally:
        await conn.close()

    assert count == 8  # All 8 tables


@pytest.mark.asyncio
async def test_wal_mode_enabled(temp_db_path):
    """Test that WAL mode is enabled after init_db."""
    await init_db(temp_db_path)

    is_wal = await check_wal_mode(temp_db_path)
    assert is_wal is True


@pytest.mark.asyncio
async def test_get_connection_sets_row_factory(temp_db_path):
    """Test that get_connection sets row_factory for dict-like access."""
    await init_db(temp_db_path)

    conn = await get_connection(temp_db_path)
    try:
        # Insert a test row
        await conn.execute(
            """
            INSERT INTO reddit_posts (id, subreddit, title, body, collected_at)
            VALUES ('test1', 'test', 'Test Title', 'Test Body', '2024-01-01')
            """
        )
        await conn.commit()

        cursor = await conn.execute("SELECT * FROM reddit_posts WHERE id = 'test1'")
        row = await cursor.fetchone()

        # row_factory should allow dict-like access
        assert row["id"] == "test1"
        assert row["subreddit"] == "test"
        assert row["title"] == "Test Title"
    finally:
        await conn.close()
