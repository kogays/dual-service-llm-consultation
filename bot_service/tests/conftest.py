import pytest
import fakeredis.aioredis

from app.bot import handlers


@pytest.fixture
async def fake_redis():
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    yield redis
    await redis.flushall()


@pytest.fixture
def patch_redis(monkeypatch, fake_redis):
    monkeypatch.setattr(
        handlers,
        "get_redis",
        lambda: fake_redis,
    )