"""Daily limits on paid AI calls: per visitor (browser id and address) and for the whole app."""
from app.core.limits import DailyLimits


def test_per_visitor_limit_counts_browser_and_address(tmp_path):
    lim = DailyLimits(tmp_path / "u.db")
    for _ in range(3):
        assert lim.take("ai", ["user:a", "ip:1.2.3.4"], per_visitor=3, total=100)
    assert not lim.take("ai", ["user:a", "ip:1.2.3.4"], per_visitor=3, total=100)
    # a cleared browser (new id) from the same address is still over the limit
    assert not lim.take("ai", ["user:b", "ip:1.2.3.4"], per_visitor=3, total=100)
    # someone else is unaffected
    assert lim.take("ai", ["user:c", "ip:5.6.7.8"], per_visitor=3, total=100)


def test_app_wide_cap_and_separate_kinds(tmp_path):
    lim = DailyLimits(tmp_path / "u.db")
    assert lim.take("ai", ["user:a"], per_visitor=10, total=2)
    assert lim.take("ai", ["user:b"], per_visitor=10, total=2)
    assert not lim.take("ai", ["user:c"], per_visitor=10, total=2)      # whole app capped for the day
    assert lim.take("stt", ["user:c"], per_visitor=10, total=2)         # speech has its own budget
    assert lim.used("ai") == 2


def test_counts_survive_a_restart(tmp_path):
    DailyLimits(tmp_path / "u.db").take("ai", ["user:a"], per_visitor=1, total=10)
    assert not DailyLimits(tmp_path / "u.db").take("ai", ["user:a"], per_visitor=1, total=10)


def test_over_the_limit_velan_keeps_helping_offline_and_says_so_once(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    import app.main as main

    calls = []

    class FakeAI:
        name, model = "sarvam", "sarvam-105b-conversations"

        def respond(self, s, text):
            calls.append(text)
            return "AI reply"

    monkeypatch.setattr(main, "claude_agent", FakeAI())
    monkeypatch.setattr(main, "limits", DailyLimits(tmp_path / "u.db"))
    monkeypatch.setattr(main.config, "AI_TURNS_PER_VISITOR", 2)
    c = TestClient(main.app)
    sid = c.post("/api/session", json={"lang": "en", "user_id": "visitor-1"}).json()["session_id"]
    say = lambda text: c.post("/api/chat", json={"session_id": sid, "text": text}).json()
    assert say("hello")["agent"] == "sarvam" and say("hello again")["agent"] == "sarvam"
    third = say("My PM-KISAN money has not come")
    note = main.LIMIT_NOTE["en"]
    assert third["agent"] == "offline" and "155261" in third["reply"] and note in third["reply"]
    fourth = say("I want drip irrigation")
    assert fourth["agent"] == "offline" and note not in fourth["reply"]        # said once, not every turn
    assert len(calls) == 2                                                      # the paid service was called twice only


def test_offline_only_app_never_counts(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    import app.main as main

    lim = DailyLimits(tmp_path / "u.db")
    monkeypatch.setattr(main, "claude_agent", None)
    monkeypatch.setattr(main, "limits", lim)
    c = TestClient(main.app)
    sid = c.post("/api/session", json={"lang": "en"}).json()["session_id"]
    c.post("/api/chat", json={"session_id": sid, "text": "hello"})
    assert lim.used("ai") == 0
