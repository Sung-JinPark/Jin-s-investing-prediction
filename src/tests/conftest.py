import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # src/ 를 import 경로에


@pytest.fixture(autouse=True)
def _isolated_research_batch_journal(tmp_path, monkeypatch):
    """배치 저널 기본값은 기계 단위 경로(~/.ai_fc/)다 — 테스트가 실제 저널을 읽거나
    정산 행을 덧붙이지 않도록 모든 테스트에서 임시 경로로 돌린다."""
    from ai_fc import config
    monkeypatch.setattr(config, "RESEARCH_BATCH_JOURNAL",
                        tmp_path / "research_batches.jsonl")
