import pytest
from pydantic import ValidationError

# py path for /src added in .toml file. only then was src/finrag/config accessible from this file.
from finrag.config import Settings

DUMMY_DATABASE_URL = "postgresql+psycopg://test:test@localhost:5432/test"


def test_settings(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DUMMY_DATABASE_URL)
    settings = Settings()
    assert settings.chunk_words == 300
    assert settings.chunk_overlap == 50
    # assert settings.chunk_overlap >= 0


# def test_chunk_words_len(chunk_words: int):
#     assert chunk_words == 300


# def test_chunk_overlap_len(chunk_overlap: int):
#     assert chunk_overlap == 50


def test_negative_overlap_rejected(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DUMMY_DATABASE_URL)
    monkeypatch.setenv("CHUNK_OVERLAP", "-1")
    with pytest.raises(ValidationError):
        Settings()
