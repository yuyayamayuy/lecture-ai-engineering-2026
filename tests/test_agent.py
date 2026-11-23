"""エージェントの配線テスト。

TestModel は実際のLLMを呼ばない偽モデルで、登録されたツールを全部呼んでから
ダミーの回答を返す。APIキーも利用枠も使わずに、
「ツールが登録され、呼ばれ、結果がモデルに戻るか」を確かめられる。
"""

import json

from pydantic_ai import DeferredToolRequests
from pydantic_ai.messages import ToolCallPart, ToolReturnPart
from pydantic_ai.models.test import TestModel

from app.agent import agent

BASE_TOOLS = {"search_materials"}


def _parts(result, kind):
    return [p for m in result.all_messages() for p in m.parts if isinstance(p, kind)]


def test_base_tools_are_registered_and_called(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [])
    model = TestModel()
    with agent.override(model=model):
        result = agent.run_sync("LoRAとは？")

    offered = {t.name for t in model.last_model_request_parameters.function_tools}
    assert BASE_TOOLS <= offered  # 演習でツールを足しても壊れないよう「含む」で判定

    called = {p.tool_name for p in _parts(result, ToolCallPart)}
    assert BASE_TOOLS <= called
    # 承認が必要なツール（requires_approval=True）は、実行されずに承認待ちになるので戻り値が無い
    waiting = len(result.output.approvals) if isinstance(result.output, DeferredToolRequests) else 0
    assert len(_parts(result, ToolReturnPart)) + waiting == len(_parts(result, ToolCallPart))
    assert result.output


def test_material_result_reaches_the_model(monkeypatch):
    hit = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "元の重みは固定"}
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [hit])
    model = TestModel(call_tools=["search_materials"])
    with agent.override(model=model):
        result = agent.run_sync("RAGとは？")
    returns = _parts(result, ToolReturnPart)
<<<<<<< HEAD
    assert returns and returns[0].tool_name == "search_materials"
    assert json.loads(returns[0].content)["results"] == [hit]
=======
    assert returns and returns[0].tool_name == "search_glossary"


def test_learning_log_tool_waits_for_approval(tmp_path, monkeypatch):
    from app import tools

    monkeypatch.setattr(tools, "LEARNING_LOG_PATH", tmp_path / "learning_log.md")
    model = TestModel(call_tools=["save_learning_log"])
    with agent.override(model=model):
        result = agent.run_sync("今日の学習を記録して")

    assert isinstance(result.output, DeferredToolRequests)
    assert [call.tool_name for call in result.output.approvals] == ["save_learning_log"]
    assert not tools.LEARNING_LOG_PATH.exists()


def test_approved_learning_log_tool_saves_and_resumes(tmp_path, monkeypatch):
    from app import tools

    log_path = tmp_path / "learning_log.md"
    monkeypatch.setattr(tools, "LEARNING_LOG_PATH", log_path)
    model = TestModel(call_tools=["save_learning_log"])
    with agent.override(model=model):
        pending = agent.run_sync("今日の学習を記録して")
        assert isinstance(pending.output, DeferredToolRequests)
        call = pending.output.approvals[0]
        result = agent.run_sync(
            None,
            message_history=pending.all_messages(),
            deferred_tool_results=pending.output.build_results(
                approvals={call.tool_call_id: True}
            ),
        )

    assert log_path.exists()
    assert isinstance(result.output, str)


def test_denied_learning_log_tool_does_not_save(tmp_path, monkeypatch):
    from app import tools

    log_path = tmp_path / "learning_log.md"
    monkeypatch.setattr(tools, "LEARNING_LOG_PATH", log_path)
    model = TestModel(call_tools=["save_learning_log"])
    with agent.override(model=model):
        pending = agent.run_sync("今日の学習を記録して")
        assert isinstance(pending.output, DeferredToolRequests)
        call = pending.output.approvals[0]
        result = agent.run_sync(
            None,
            message_history=pending.all_messages(),
            deferred_tool_results=pending.output.build_results(
                approvals={call.tool_call_id: False}
            ),
        )

    assert not log_path.exists()
    assert isinstance(result.output, str)
>>>>>>> 391f3265896ca6a496b7320045daa64f91f25be4
