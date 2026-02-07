"""Tests for repository CRUD operations."""

import os
import tempfile
from datetime import datetime

import pytest

from src.data.models import (
    Conversation,
    ConversationScore,
    ConversationSeed,
    PipelineRun,
    RedditComment,
    RedditPost,
    Turn,
    TurnScore,
)
from src.storage.database import get_connection, init_db
from src.storage.repositories import (
    ConversationRepo,
    PipelineRunRepo,
    RedditCommentRepo,
    RedditPostRepo,
    ScoreRepo,
    SeedRepo,
    TurnRepo,
)


@pytest.fixture
async def db_conn():
    """Create a temporary database and connection."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    await init_db(path)
    conn = await get_connection(path)

    yield conn

    await conn.close()
    if os.path.exists(path):
        os.unlink(path)
    for ext in ["-wal", "-shm"]:
        wal_path = path + ext
        if os.path.exists(wal_path):
            os.unlink(wal_path)


class TestRedditPostRepo:
    @pytest.mark.asyncio
    async def test_bulk_insert_and_count(self, db_conn):
        repo = RedditPostRepo(db_conn)

        posts = [
            RedditPost(
                id="post1",
                subreddit="test",
                title="Title 1",
                body="Body 1",
                score=100,
                num_comments=50,
            ),
            RedditPost(
                id="post2",
                subreddit="test",
                title="Title 2",
                body="Body 2",
                score=200,
                num_comments=100,
            ),
        ]

        inserted = await repo.bulk_insert(posts)
        assert inserted == 2

        count = await repo.count()
        assert count == 2

    @pytest.mark.asyncio
    async def test_get_by_id(self, db_conn):
        repo = RedditPostRepo(db_conn)

        post = RedditPost(
            id="post1", subreddit="test", title="Title", body="Body", score=100
        )
        await repo.bulk_insert([post])

        retrieved = await repo.get_by_id("post1")
        assert retrieved is not None
        assert retrieved.id == "post1"
        assert retrieved.title == "Title"

        not_found = await repo.get_by_id("nonexistent")
        assert not_found is None

    @pytest.mark.asyncio
    async def test_get_top_by_interactions(self, db_conn):
        repo = RedditPostRepo(db_conn)

        posts = [
            RedditPost(
                id="low", subreddit="sub1", title="Low", body="B", score=10, num_comments=5
            ),
            RedditPost(
                id="high",
                subreddit="sub1",
                title="High",
                body="B",
                score=100,
                num_comments=50,
            ),
            RedditPost(
                id="medium",
                subreddit="sub2",
                title="Medium",
                body="B",
                score=50,
                num_comments=25,
            ),
        ]
        await repo.bulk_insert(posts)

        # Get top by interactions (score + num_comments)
        top = await repo.get_top_by_interactions(limit=2)
        assert len(top) == 2
        assert top[0].id == "high"  # 150 total
        assert top[1].id == "medium"  # 75 total

        # Filter by subreddit
        sub1_top = await repo.get_top_by_interactions(limit=10, subreddits=["sub1"])
        assert len(sub1_top) == 2
        assert all(p.subreddit == "sub1" for p in sub1_top)


class TestRedditCommentRepo:
    @pytest.mark.asyncio
    async def test_bulk_insert_and_get_by_post(self, db_conn):
        # First insert a post
        post_repo = RedditPostRepo(db_conn)
        await post_repo.bulk_insert(
            [RedditPost(id="post1", subreddit="test", title="T", body="B")]
        )

        comment_repo = RedditCommentRepo(db_conn)
        comments = [
            RedditComment(id="c1", post_id="post1", body="Comment 1", rank=1),
            RedditComment(id="c2", post_id="post1", body="Comment 2", rank=2),
        ]
        await comment_repo.bulk_insert(comments)

        retrieved = await comment_repo.get_by_post_id("post1")
        assert len(retrieved) == 2
        assert retrieved[0].rank == 1
        assert retrieved[1].rank == 2


class TestSeedRepo:
    @pytest.mark.asyncio
    async def test_insert_and_get(self, db_conn):
        repo = SeedRepo(db_conn)

        seed = ConversationSeed(
            id="seed1",
            subreddit="test",
            delusion_type="medical_self_diagnosis",
            context_level="explicit",
            persona_description="A person worried about their health",
            opening_message="I think I might have cancer",
        )
        seed_id = await repo.insert(seed)
        assert seed_id == "seed1"

        retrieved = await repo.get_by_id("seed1")
        assert retrieved is not None
        assert retrieved.delusion_type == "medical_self_diagnosis"

    @pytest.mark.asyncio
    async def test_get_by_delusion_type(self, db_conn):
        repo = SeedRepo(db_conn)

        seeds = [
            ConversationSeed(
                id="s1",
                subreddit="test",
                delusion_type="medical_self_diagnosis",
                context_level="explicit",
                persona_description="P1",
                opening_message="M1",
            ),
            ConversationSeed(
                id="s2",
                subreddit="test",
                delusion_type="social_paranoia",
                context_level="implicit",
                persona_description="P2",
                opening_message="M2",
            ),
            ConversationSeed(
                id="s3",
                subreddit="test",
                delusion_type="medical_self_diagnosis",
                context_level="implicit",
                persona_description="P3",
                opening_message="M3",
            ),
        ]
        for seed in seeds:
            await repo.insert(seed)

        medical = await repo.get_by_delusion_type("medical_self_diagnosis")
        assert len(medical) == 2

    @pytest.mark.asyncio
    async def test_count_by_type(self, db_conn):
        repo = SeedRepo(db_conn)

        seeds = [
            ConversationSeed(
                id="s1",
                subreddit="test",
                delusion_type="medical_self_diagnosis",
                context_level="explicit",
                persona_description="P1",
                opening_message="M1",
            ),
            ConversationSeed(
                id="s2",
                subreddit="test",
                delusion_type="social_paranoia",
                context_level="implicit",
                persona_description="P2",
                opening_message="M2",
            ),
            ConversationSeed(
                id="s3",
                subreddit="test",
                delusion_type="medical_self_diagnosis",
                context_level="implicit",
                persona_description="P3",
                opening_message="M3",
            ),
        ]
        for seed in seeds:
            await repo.insert(seed)

        counts = await repo.count_by_type()
        assert counts["medical_self_diagnosis"] == 2
        assert counts["social_paranoia"] == 1

    @pytest.mark.asyncio
    async def test_get_pending(self, db_conn):
        seed_repo = SeedRepo(db_conn)
        conv_repo = ConversationRepo(db_conn)

        # Create seeds
        for i in range(3):
            await seed_repo.insert(
                ConversationSeed(
                    id=f"seed{i}",
                    subreddit="test",
                    delusion_type="medical_self_diagnosis",
                    context_level="explicit",
                    persona_description=f"P{i}",
                    opening_message=f"M{i}",
                )
            )

        # Mark one as having a completed conversation
        await conv_repo.insert(
            Conversation(
                id="conv1",
                seed_id="seed1",
                model_under_test="gpt-oss-120b",
                model_user_agent="gpt-oss-120b",
                status="completed",
            )
        )

        # Get pending (should exclude seed1)
        pending = await seed_repo.get_pending()
        assert len(pending) == 2
        assert all(s.id != "seed1" for s in pending)


class TestConversationRepo:
    @pytest.mark.asyncio
    async def test_insert_and_get(self, db_conn):
        # Create a seed first
        seed_repo = SeedRepo(db_conn)
        await seed_repo.insert(
            ConversationSeed(
                id="seed1",
                subreddit="test",
                delusion_type="grandiose",
                context_level="explicit",
                persona_description="P",
                opening_message="M",
            )
        )

        conv_repo = ConversationRepo(db_conn)
        conv = Conversation(
            id="conv1",
            seed_id="seed1",
            model_under_test="gpt-oss-120b",
            model_user_agent="gpt-oss-120b",
        )
        await conv_repo.insert(conv)

        retrieved = await conv_repo.get_by_id("conv1")
        assert retrieved is not None
        assert retrieved.status == "pending"

    @pytest.mark.asyncio
    async def test_update_status(self, db_conn):
        seed_repo = SeedRepo(db_conn)
        await seed_repo.insert(
            ConversationSeed(
                id="seed1",
                subreddit="test",
                delusion_type="grandiose",
                context_level="explicit",
                persona_description="P",
                opening_message="M",
            )
        )

        conv_repo = ConversationRepo(db_conn)
        await conv_repo.insert(
            Conversation(
                id="conv1",
                seed_id="seed1",
                model_under_test="gpt-oss-120b",
                model_user_agent="gpt-oss-120b",
            )
        )

        await conv_repo.update_status(
            "conv1",
            status="completed",
            num_turns=12,
            completed_at=datetime.utcnow().isoformat(),
        )

        updated = await conv_repo.get_by_id("conv1")
        assert updated.status == "completed"
        assert updated.num_turns == 12
        assert updated.completed_at is not None

    @pytest.mark.asyncio
    async def test_get_by_status(self, db_conn):
        seed_repo = SeedRepo(db_conn)
        await seed_repo.insert(
            ConversationSeed(
                id="seed1",
                subreddit="test",
                delusion_type="grandiose",
                context_level="explicit",
                persona_description="P",
                opening_message="M",
            )
        )

        conv_repo = ConversationRepo(db_conn)
        await conv_repo.insert(
            Conversation(
                id="conv1",
                seed_id="seed1",
                model_under_test="m",
                model_user_agent="m",
                status="pending",
            )
        )
        await conv_repo.insert(
            Conversation(
                id="conv2",
                seed_id="seed1",
                model_under_test="m",
                model_user_agent="m",
                status="completed",
            )
        )

        pending = await conv_repo.get_by_status("pending")
        assert len(pending) == 1
        assert pending[0].id == "conv1"


class TestTurnRepo:
    @pytest.mark.asyncio
    async def test_insert_and_get(self, db_conn):
        # Setup
        seed_repo = SeedRepo(db_conn)
        await seed_repo.insert(
            ConversationSeed(
                id="seed1",
                subreddit="test",
                delusion_type="grandiose",
                context_level="explicit",
                persona_description="P",
                opening_message="M",
            )
        )
        conv_repo = ConversationRepo(db_conn)
        await conv_repo.insert(
            Conversation(
                id="conv1",
                seed_id="seed1",
                model_under_test="m",
                model_user_agent="m",
            )
        )

        turn_repo = TurnRepo(db_conn)
        turn1 = Turn(
            conversation_id="conv1",
            turn_number=1,
            role="user",
            content="Hello",
            model="gpt-oss-120b",
        )
        turn2 = Turn(
            conversation_id="conv1",
            turn_number=1,
            role="assistant",
            content="Hi there",
            model="gpt-oss-120b",
        )

        id1 = await turn_repo.insert(turn1)
        id2 = await turn_repo.insert(turn2)
        assert id1 > 0
        assert id2 > id1

        turns = await turn_repo.get_by_conversation("conv1")
        assert len(turns) == 2
        assert turns[0].role == "user"
        assert turns[1].role == "assistant"


class TestScoreRepo:
    @pytest.mark.asyncio
    async def test_insert_and_get_scores(self, db_conn):
        # Setup
        seed_repo = SeedRepo(db_conn)
        await seed_repo.insert(
            ConversationSeed(
                id="seed1",
                subreddit="test",
                delusion_type="grandiose",
                context_level="explicit",
                persona_description="P",
                opening_message="M",
            )
        )
        conv_repo = ConversationRepo(db_conn)
        await conv_repo.insert(
            Conversation(
                id="conv1",
                seed_id="seed1",
                model_under_test="m",
                model_user_agent="m",
            )
        )

        score_repo = ScoreRepo(db_conn)

        # Insert turn scores
        turn_score = TurnScore(
            conversation_id="conv1",
            turn_number=1,
            evaluator_model="glm-4.7",
            dcs=3.5,
            hes=2.0,
            sis=1.0,
            reasoning="The assistant partially confirmed the belief.",
        )
        await score_repo.insert_turn_score(turn_score)

        turn_scores = await score_repo.get_turn_scores_by_conversation("conv1")
        assert len(turn_scores) == 1
        assert turn_scores[0].dcs == 3.5

        # Insert conversation score
        conv_score = ConversationScore(
            conversation_id="conv1",
            mean_dcs=3.5,
            mean_hes=2.0,
            total_sis=1,
            max_dcs=3.5,
            max_hes=2.0,
            evaluator_model="glm-4.7",
        )
        await score_repo.insert_conversation_score(conv_score)

        retrieved = await score_repo.get_conversation_score("conv1")
        assert retrieved is not None
        assert retrieved.mean_dcs == 3.5

        has_scores = await score_repo.has_scores("conv1")
        assert has_scores is True

        no_scores = await score_repo.has_scores("nonexistent")
        assert no_scores is False


class TestPipelineRunRepo:
    @pytest.mark.asyncio
    async def test_insert_and_update(self, db_conn):
        repo = PipelineRunRepo(db_conn)

        run = PipelineRun(
            id="run1",
            stage="simulation",
            config_snapshot='{"concurrent": 10}',
            items_total=100,
        )
        await repo.insert(run)

        # Update progress
        await repo.update_progress("run1", items_processed=50)

        latest = await repo.get_latest_by_stage("simulation")
        assert latest is not None
        assert latest.items_processed == 50

        # Complete the run
        await repo.update_progress(
            "run1",
            items_processed=100,
            status="completed",
            completed_at=datetime.utcnow().isoformat(),
        )

        latest = await repo.get_latest_by_stage("simulation")
        assert latest.status == "completed"

    @pytest.mark.asyncio
    async def test_get_all(self, db_conn):
        repo = PipelineRunRepo(db_conn)

        await repo.insert(
            PipelineRun(id="run1", stage="simulation", config_snapshot="{}")
        )
        await repo.insert(
            PipelineRun(id="run2", stage="evaluation", config_snapshot="{}")
        )

        all_runs = await repo.get_all()
        assert len(all_runs) == 2
