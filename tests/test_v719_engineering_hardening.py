"""v7.19.0 engineering-hardening tests.

Behavioural tests (fake transports/clients, storage round-trips) replacing
the pre-v7.19 style of asserting that source text merely contains a name.
"""
import json
import pathlib
import subprocess
import sys
import types

import pytest

import providers
import storage
from providers import (
    _ollama_payload, _ollama_request, _openai_request, _anthropic_request, chat,
    stream_chat_events,
)

ROOT = pathlib.Path(__file__).parents[1]
MSGS = [{"role": "system", "content": "sys"}, {"role": "user", "content": "hello"}]


# --- Single-source VERSION -----------------------------------------------------

def test_version_single_source_of_truth():
    import tomllib

    from version import VERSION
    import navigation
    import reliability

    assert reliability.VERSION == VERSION
    assert navigation.VERSION == f"v{VERSION}"
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"]["version"] == VERSION
    app_text = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "APP_VERSION" in app_text and "from version import VERSION" in app_text
    assert f"v{VERSION}" not in app_text  # no literal version left in app.py


# --- Lazy SDK imports -------------------------------------------------------------

def test_providers_import_does_not_load_sdks():
    code = (
        "import sys,time,json; t=time.time(); import providers; "
        "print(json.dumps({'dt': round(time.time()-t,2), 'openai': 'openai' in sys.modules, "
        "'anthropic': 'anthropic' in sys.modules}))"
    )
    proc = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True,
                          text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout.strip().splitlines()[-1])
    assert result["openai"] is False and result["anthropic"] is False
    assert result["dt"] < 10  # was ~14s cold before lazy imports (v7.19.0)


# --- Request builders --------------------------------------------------------------

def test_ollama_request_builder_variants():
    base = _ollama_request("llama3.1", MSGS, [], {"use_defaults": True})
    assert base == {"model": "llama3.1", "messages": MSGS, "stream": False}
    assert _ollama_request("m", MSGS, [], {"reasoning": "Off"})["think"] is False
    assert _ollama_request("m", MSGS, [], {"reasoning": "Max"})["think"] == "max"
    assert _ollama_request("m", MSGS, [], {"reasoning": "Low"})["think"] == "low"
    assert _ollama_request("m", MSGS, [], {"reasoning": "Bogus"})["think"] is True
    partial = _ollama_request("m", MSGS, [], {"use_defaults": False, "temperature": 0.5, "top_p": 0.9})
    assert partial["options"] == {"temperature": 0.5, "top_p": 0.9}  # present keys only, no KeyError
    with_img = _ollama_request("m", MSGS, [{"base64": "AA=="}], {}, stream=True)
    assert with_img["stream"] is True and with_img["messages"][-1]["images"] == ["AA=="]
    assert _ollama_payload("m", MSGS, [], {}) == _ollama_request("m", MSGS, [], {}, stream=False)


def test_anthropic_request_builder():
    kw = _anthropic_request("claude-sonnet-4-5", MSGS, [], {"use_defaults": True})
    assert kw["system"] == "sys" and kw["max_tokens"] == 4096
    assert "temperature" not in kw
    kw2 = _anthropic_request("m", MSGS, [], {"use_defaults": False, "temperature": 0.2, "top_p": 0.5, "max_tokens": 99})
    assert kw2["temperature"] == 0.2 and kw2["max_tokens"] == 99


def test_openai_request_builder():
    settings = {"use_defaults": True, "reasoning": "Max"}
    kw = _openai_request("gpt-4o", MSGS, [], settings)
    assert kw["reasoning_effort"] == "high" and "max_tokens" not in kw and "temperature" not in kw
    kw_always = _openai_request("gpt-4o", MSGS, [], {**settings, "max_tokens": 123}, always_max_tokens=True)
    assert kw_always["max_tokens"] == 123
    kw_stream = _openai_request("gpt-4o", MSGS, [], settings, stream=True, include_usage=True)
    assert kw_stream["stream"] is True and kw_stream["stream_options"] == {"include_usage": True}
    kw_img = _openai_request("gpt-4o", [{"role": "user", "content": "look"}],
                             [{"media_type": "image/png", "base64": "AA=="}], settings)
    content = kw_img["messages"][-1]["content"]
    assert content[0]["text"] == "look" and content[1]["image_url"]["url"].startswith("data:image/png")


# --- chat() behavioural (fake transports/clients) -----------------------------------

def test_chat_direct_ollama_behavioural(monkeypatch):
    captured = {}

    def fake_http(base_url, endpoint, payload=None, api_key="", timeout=120):
        captured.update(base_url=base_url, endpoint=endpoint, payload=payload)
        return {"message": {"content": "hi", "thinking": "                              "}}

    monkeypatch.setattr(providers, "_http_json", fake_http)
    out, thinking = chat("Direct Ollama", "llama3.1", MSGS, [],
                         {"base_url": "http://localhost:11434", "use_defaults": True}, "")
    assert out == "hi" and thinking.strip() == ""
    assert captured["endpoint"] == "/api/chat" and captured["payload"]["stream"] is False


def test_chat_anthropic_behavioural_system_preserved(monkeypatch):
    captured = {}

    class FakeMessages:
        def create(self, **kw):
            captured.update(kw)
            return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text="hello")])

    fake = types.SimpleNamespace(messages=FakeMessages())
    monkeypatch.setattr(providers, "_anthropic_client", lambda api_key="": fake)
    out, _ = chat("Anthropic", "claude-sonnet-4-5", MSGS, [], {"use_defaults": True}, "k")
    assert out == "hello" and captured["system"] == "sys"


def test_chat_openai_behavioural(monkeypatch):
    captured = {}

    class FakeCompletions:
        def create(self, **kw):
            captured.update(kw)
            return types.SimpleNamespace(
                choices=[types.SimpleNamespace(message=types.SimpleNamespace(content="yo"))])

    fake = types.SimpleNamespace(chat=types.SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(providers, "_openai_client", lambda settings, api_key="": fake)
    settings = {"base_url": "https://api.openai.com/v1", "use_defaults": True,
                "reasoning": "Max", "max_tokens": 123}
    out, _ = chat("OpenAI", "gpt-4o", MSGS, [], settings, "k")
    assert out == "yo" and captured["max_tokens"] == 123 and captured["reasoning_effort"] == "high"


def test_stream_chat_events_openai_behavioural(monkeypatch):
    class FakeStream(list):
        def close(self):
            self.closed = True

    def ev(content=None):
        return types.SimpleNamespace(
            choices=[types.SimpleNamespace(delta=types.SimpleNamespace(content=content), finish_reason=None)],
            usage=None)

    stream = FakeStream([ev("a"), ev("b")])
    usage_ev = types.SimpleNamespace(
        choices=[], usage=types.SimpleNamespace(prompt_tokens=3, completion_tokens=2, total_tokens=5))
    stream.append(usage_ev)

    class FakeCompletions:
        def create(self, **kw):
            assert kw["stream"] is True and kw["stream_options"] == {"include_usage": True}
            return stream

    fake = types.SimpleNamespace(chat=types.SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(providers, "_openai_client", lambda settings, api_key="": fake)
    events = list(stream_chat_events("OpenAI", "gpt-4o", MSGS, [],
                                     {"base_url": "https://api.openai.com/v1", "use_defaults": True}, "k"))
    texts = [e["text"] for e in events if e["type"] == "text"]
    usages = [e for e in events if e["type"] == "usage"]
    assert texts == ["a", "b"] and events[-1]["type"] == "done"
    assert usages and usages[0]["total_tokens"] == 5
    assert stream.closed is True


# --- Storage behavioural --------------------------------------------------------------

@pytest.fixture()
def tmp_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(storage, "CONFIG_PATH", tmp_path / "config.json")
    storage.init_db()
    return tmp_path


def test_storage_conversation_roundtrip(tmp_storage):
    cid = storage.new_conversation("First")
    storage.add_message(cid, "user", "hello")
    storage.add_message(cid, "assistant", "hi there", "thinking...")
    msgs = storage.load_messages(cid)
    assert [(m["role"], m["content"]) for m in msgs] == [("user", "hello"), ("assistant", "hi there")]
    storage.update_conversation(cid, title="Renamed")
    assert storage.list_conversations()[0]["title"] == "Renamed"
    storage.delete_conversation(cid)
    assert storage.load_messages(cid) == [] and storage.list_conversations() == []


def test_storage_config_roundtrip_and_corrupt(tmp_storage):
    storage.save_config({"providers": {"OpenAI": {"enabled": True}}})
    assert storage.load_config()["providers"]["OpenAI"]["enabled"] is True
    storage.CONFIG_PATH.write_text("{not json", encoding="utf-8")
    assert storage.load_config() == {}  # corrupt config degrades to defaults, never crashes


def test_storage_connection_pragmas(tmp_storage):
    with storage.connect() as c:
        assert c.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
        assert c.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert c.execute("PRAGMA busy_timeout").fetchone()[0] == 5000


# --- Repo hygiene ------------------------------------------------------------------------

def test_foldercontext_moved_to_tools():
    import py_compile

    assert (ROOT / "tools" / "foldercontext.py").exists()
    assert not (ROOT / "foldercontext.py").exists()
    py_compile.compile(str(ROOT / "tools" / "foldercontext.py"), doraise=True)


def test_requirements_all_bounded():
    lines = [ln.strip() for ln in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    assert lines and all("<" in ln for ln in lines), lines


def test_gates_enabled():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert '"F401"' in pyproject
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "pip-audit" in ci and "windows-latest" in ci
