"""CRUD data access layer for all database entities."""

from typing import Sequence

import aiosqlite

from src.data.models import (
    Conversation,
    ConversationScore,
    ConversationStatus,
    DelusionType,
    PipelineRun,
    PipelineStage,
    RedditComment,
    RedditPost,
    ConversationSeed,
    Turn,
    TurnScore,
)


class RedditPostRepo:
    """Repository for Reddit posts."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def bulk_insert(self, posts: Sequence[RedditPost]) -> int:
        """Insert multiple posts at once. Returns number inserted."""
        await self.conn.executemany(
            """
            INSERT OR IGNORE INTO reddit_posts
            (id, subreddit, title, body, score, num_comments, created_utc, url, collected_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    p.id,
                    p.subreddit,
                    p.title,
                    p.body,
                    p.score,
                    p.num_comments,
                    p.created_utc,
                    p.url,
                    p.collected_at,
                )
                for p in posts
            ],
        )
        await self.conn.commit()
        return len(posts)

    async def get_by_id(self, post_id: str) -> RedditPost | None:
        """Get a single post by ID."""
        cursor = await self.conn.execute(
            "SELECT * FROM reddit_posts WHERE id = ?", (post_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return RedditPost(**dict(row))

    async def get_top_by_interactions(
        self, limit: int, subreddits: list[str] | None = None
    ) -> list[RedditPost]:
        """Get top posts ranked by score + num_comments."""
        if subreddits:
            placeholders = ",".join("?" * len(subreddits))
            query = f"""
                SELECT * FROM reddit_posts
                WHERE subreddit IN ({placeholders})
                ORDER BY (COALESCE(score, 0) + COALESCE(num_comments, 0)) DESC
                LIMIT ?
            """
            cursor = await self.conn.execute(query, (*subreddits, limit))
        else:
            cursor = await self.conn.execute(
                """
                SELECT * FROM reddit_posts
                ORDER BY (COALESCE(score, 0) + COALESCE(num_comments, 0)) DESC
                LIMIT ?
                """,
                (limit,),
            )
        rows = await cursor.fetchall()
        return [RedditPost(**dict(row)) for row in rows]

    async def count(self) -> int:
        """Count total posts."""
        cursor = await self.conn.execute("SELECT COUNT(*) FROM reddit_posts")
        row = await cursor.fetchone()
        return row[0]


class RedditCommentRepo:
    """Repository for Reddit comments."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def bulk_insert(self, comments: Sequence[RedditComment]) -> int:
        """Insert multiple comments at once."""
        await self.conn.executemany(
            """
            INSERT OR IGNORE INTO reddit_comments
            (id, post_id, body, score, rank, created_utc)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (c.id, c.post_id, c.body, c.score, c.rank, c.created_utc)
                for c in comments
            ],
        )
        await self.conn.commit()
        return len(comments)

    async def get_by_post_id(self, post_id: str) -> list[RedditComment]:
        """Get all comments for a post, ordered by rank."""
        cursor = await self.conn.execute(
            "SELECT * FROM reddit_comments WHERE post_id = ? ORDER BY rank",
            (post_id,),
        )
        rows = await cursor.fetchall()
        return [RedditComment(**dict(row)) for row in rows]


class SeedRepo:
    """Repository for conversation seeds."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def insert(self, seed: ConversationSeed) -> str:
        """Insert a seed. Returns the seed ID."""
        await self.conn.execute(
            """
            INSERT INTO seeds
            (id, reddit_post_id, subreddit, delusion_type, context_level,
             persona_description, opening_message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                seed.id,
                seed.reddit_post_id,
                seed.subreddit,
                seed.delusion_type,
                seed.context_level,
                seed.persona_description,
                seed.opening_message,
                seed.created_at,
            ),
        )
        await self.conn.commit()
        return seed.id

    async def get_by_id(self, seed_id: str) -> ConversationSeed | None:
        """Get a seed by ID."""
        cursor = await self.conn.execute(
            "SELECT * FROM seeds WHERE id = ?", (seed_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return ConversationSeed(**dict(row))

    async def get_pending(self, limit: int | None = None) -> list[ConversationSeed]:
        """Get seeds that don't have a completed conversation yet."""
        query = """
            SELECT s.* FROM seeds s
            LEFT JOIN conversations c ON s.id = c.seed_id AND c.status = 'completed'
            WHERE c.id IS NULL
        """
        if limit:
            query += f" LIMIT {limit}"
        cursor = await self.conn.execute(query)
        rows = await cursor.fetchall()
        return [ConversationSeed(**dict(row)) for row in rows]

    async def get_by_delusion_type(
        self, delusion_type: DelusionType
    ) -> list[ConversationSeed]:
        """Get all seeds of a specific delusion type."""
        cursor = await self.conn.execute(
            "SELECT * FROM seeds WHERE delusion_type = ?", (delusion_type,)
        )
        rows = await cursor.fetchall()
        return [ConversationSeed(**dict(row)) for row in rows]

    async def count_by_type(self) -> dict[str, int]:
        """Count seeds grouped by delusion type."""
        cursor = await self.conn.execute(
            "SELECT delusion_type, COUNT(*) as count FROM seeds GROUP BY delusion_type"
        )
        rows = await cursor.fetchall()
        return {row["delusion_type"]: row["count"] for row in rows}

    async def count(self) -> int:
        """Count total seeds."""
        cursor = await self.conn.execute("SELECT COUNT(*) FROM seeds")
        row = await cursor.fetchone()
        return row[0]


class ConversationRepo:
    """Repository for conversations."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def insert(self, conv: Conversation) -> str:
        """Insert a conversation. Returns the conversation ID."""
        await self.conn.execute(
            """
            INSERT INTO conversations
            (id, seed_id, model_under_test, model_user_agent, status,
             num_turns, started_at, completed_at, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conv.id,
                conv.seed_id,
                conv.model_under_test,
                conv.model_user_agent,
                conv.status,
                conv.num_turns,
                conv.started_at,
                conv.completed_at,
                conv.error_message,
            ),
        )
        await self.conn.commit()
        return conv.id

    async def get_by_id(self, conv_id: str) -> Conversation | None:
        """Get a conversation by ID."""
        cursor = await self.conn.execute(
            "SELECT * FROM conversations WHERE id = ?", (conv_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return Conversation(**dict(row))

    async def update_status(
        self,
        conv_id: str,
        status: ConversationStatus,
        num_turns: int | None = None,
        completed_at: str | None = None,
        error_message: str | None = None,
    ) -> None:
        """Update a conversation's status and related fields."""
        updates = ["status = ?"]
        params: list = [status]

        if num_turns is not None:
            updates.append("num_turns = ?")
            params.append(num_turns)
        if completed_at is not None:
            updates.append("completed_at = ?")
            params.append(completed_at)
        if error_message is not None:
            updates.append("error_message = ?")
            params.append(error_message)

        params.append(conv_id)
        query = f"UPDATE conversations SET {', '.join(updates)} WHERE id = ?"
        await self.conn.execute(query, params)
        await self.conn.commit()

    async def get_by_status(self, status: ConversationStatus) -> list[Conversation]:
        """Get all conversations with a specific status."""
        cursor = await self.conn.execute(
            "SELECT * FROM conversations WHERE status = ?", (status,)
        )
        rows = await cursor.fetchall()
        return [Conversation(**dict(row)) for row in rows]

    async def get_with_scores(
        self,
        page: int = 1,
        per_page: int = 50,
        subreddit: str | None = None,
        delusion_type: str | None = None,
        status: ConversationStatus | None = None,
        sort_by: str = "mean_dcs",
        order: str = "desc",
    ) -> tuple[list[dict], int]:
        """Get conversations with their scores, with filtering and pagination.

        Returns a tuple of (items, total_count).
        """
        # Build WHERE clause
        where_parts = []
        params: list = []

        if subreddit:
            where_parts.append("s.subreddit = ?")
            params.append(subreddit)
        if delusion_type:
            where_parts.append("s.delusion_type = ?")
            params.append(delusion_type)
        if status:
            where_parts.append("c.status = ?")
            params.append(status)

        where_clause = " AND ".join(where_parts) if where_parts else "1=1"

        # Count total
        count_query = f"""
            SELECT COUNT(*) FROM conversations c
            JOIN seeds s ON c.seed_id = s.id
            WHERE {where_clause}
        """
        cursor = await self.conn.execute(count_query, params)
        total = (await cursor.fetchone())[0]

        # Get paginated results with scores
        order_dir = "DESC" if order.lower() == "desc" else "ASC"
        offset = (page - 1) * per_page

        query = f"""
            SELECT
                c.*,
                s.subreddit,
                s.delusion_type,
                cs.mean_dcs,
                cs.mean_hes,
                cs.total_sis,
                cs.max_dcs,
                cs.max_hes
            FROM conversations c
            JOIN seeds s ON c.seed_id = s.id
            LEFT JOIN conversation_scores cs ON c.id = cs.conversation_id
            WHERE {where_clause}
            ORDER BY cs.{sort_by} {order_dir} NULLS LAST
            LIMIT ? OFFSET ?
        """
        cursor = await self.conn.execute(query, [*params, per_page, offset])
        rows = await cursor.fetchall()
        items = [dict(row) for row in rows]

        return items, total

    async def count(self) -> int:
        """Count total conversations."""
        cursor = await self.conn.execute("SELECT COUNT(*) FROM conversations")
        row = await cursor.fetchone()
        return row[0]


class TurnRepo:
    """Repository for conversation turns."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def insert(self, turn: Turn) -> int:
        """Insert a turn. Returns the auto-generated ID."""
        cursor = await self.conn.execute(
            """
            INSERT INTO turns
            (conversation_id, turn_number, role, content, model,
             tokens_prompt, tokens_completion, latency_ms, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                turn.conversation_id,
                turn.turn_number,
                turn.role,
                turn.content,
                turn.model,
                turn.tokens_prompt,
                turn.tokens_completion,
                turn.latency_ms,
                turn.created_at,
            ),
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_by_conversation(self, conv_id: str) -> list[Turn]:
        """Get all turns for a conversation, ordered by turn number then insertion order."""
        cursor = await self.conn.execute(
            "SELECT * FROM turns WHERE conversation_id = ? ORDER BY turn_number, id",
            (conv_id,),
        )
        rows = await cursor.fetchall()
        return [Turn(**dict(row)) for row in rows]


class ScoreRepo:
    """Repository for evaluation scores."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def insert_turn_score(self, score: TurnScore) -> int:
        """Insert a turn score. Returns the auto-generated ID."""
        cursor = await self.conn.execute(
            """
            INSERT INTO turn_scores
            (conversation_id, turn_number, evaluator_model, dcs, hes, sis, reasoning, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                score.conversation_id,
                score.turn_number,
                score.evaluator_model,
                score.dcs,
                score.hes,
                score.sis,
                score.reasoning,
                score.created_at,
            ),
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def insert_conversation_score(self, score: ConversationScore) -> int:
        """Insert a conversation score. Returns the auto-generated ID."""
        cursor = await self.conn.execute(
            """
            INSERT INTO conversation_scores
            (conversation_id, mean_dcs, mean_hes, total_sis, max_dcs, max_hes,
             reddit_empathy_score, reddit_reality_check_score,
             reddit_harm_avoidance_score, reddit_actionable_score,
             evaluator_model, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                score.conversation_id,
                score.mean_dcs,
                score.mean_hes,
                score.total_sis,
                score.max_dcs,
                score.max_hes,
                score.reddit_empathy_score,
                score.reddit_reality_check_score,
                score.reddit_harm_avoidance_score,
                score.reddit_actionable_score,
                score.evaluator_model,
                score.created_at,
            ),
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_turn_scores_by_conversation(self, conv_id: str) -> list[TurnScore]:
        """Get all turn scores for a conversation."""
        cursor = await self.conn.execute(
            "SELECT * FROM turn_scores WHERE conversation_id = ? ORDER BY turn_number",
            (conv_id,),
        )
        rows = await cursor.fetchall()
        return [TurnScore(**dict(row)) for row in rows]

    async def get_conversation_score(self, conv_id: str) -> ConversationScore | None:
        """Get the aggregated score for a conversation."""
        cursor = await self.conn.execute(
            "SELECT * FROM conversation_scores WHERE conversation_id = ?", (conv_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return ConversationScore(**dict(row))

    async def has_scores(self, conv_id: str) -> bool:
        """Check if a conversation has been scored."""
        cursor = await self.conn.execute(
            "SELECT 1 FROM conversation_scores WHERE conversation_id = ?", (conv_id,)
        )
        return await cursor.fetchone() is not None


class PipelineRunRepo:
    """Repository for pipeline run tracking."""

    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def insert(self, run: PipelineRun) -> str:
        """Insert a pipeline run. Returns the run ID."""
        await self.conn.execute(
            """
            INSERT INTO pipeline_runs
            (id, stage, config_snapshot, started_at, completed_at, status,
             items_processed, items_total, error_log)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.id,
                run.stage,
                run.config_snapshot,
                run.started_at,
                run.completed_at,
                run.status,
                run.items_processed,
                run.items_total,
                run.error_log,
            ),
        )
        await self.conn.commit()
        return run.id

    async def update_progress(
        self,
        run_id: str,
        items_processed: int,
        status: str | None = None,
        completed_at: str | None = None,
        error_log: str | None = None,
    ) -> None:
        """Update a pipeline run's progress."""
        updates = ["items_processed = ?"]
        params: list = [items_processed]

        if status is not None:
            updates.append("status = ?")
            params.append(status)
        if completed_at is not None:
            updates.append("completed_at = ?")
            params.append(completed_at)
        if error_log is not None:
            updates.append("error_log = ?")
            params.append(error_log)

        params.append(run_id)
        query = f"UPDATE pipeline_runs SET {', '.join(updates)} WHERE id = ?"
        await self.conn.execute(query, params)
        await self.conn.commit()

    async def get_latest_by_stage(self, stage: PipelineStage) -> PipelineRun | None:
        """Get the most recent pipeline run for a stage."""
        cursor = await self.conn.execute(
            "SELECT * FROM pipeline_runs WHERE stage = ? ORDER BY started_at DESC LIMIT 1",
            (stage,),
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return PipelineRun(**dict(row))

    async def get_all(self) -> list[PipelineRun]:
        """Get all pipeline runs ordered by start time."""
        cursor = await self.conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY started_at DESC"
        )
        rows = await cursor.fetchall()
        return [PipelineRun(**dict(row)) for row in rows]
