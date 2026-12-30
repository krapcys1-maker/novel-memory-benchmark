"""Offline integration check for the optional mem0ai==2.0.18 dependency.

Exercise Memory.add and the OpenAI request serializer. Replace storage,
embeddings and transport with local fixtures. No key or server is needed.
"""
import datetime as dt
from importlib.metadata import version
import json
import os
import tempfile
from types import SimpleNamespace
from unittest.mock import Mock, patch

import audit_clock as clock


def probe():
    if version("mem0ai") != "2.0.18":
        raise ValueError("use mem0ai==2.0.18")
    import httpx
    import openai
    from mem0 import Memory
    from mem0.configs import prompts
    from mem0.llms.openai import OpenAILLM
    from mem0.memory import main

    captured = []
    accepted = []

    def fixture(request):
        clock.require(request.url.path == "/v1/chat/completions", "unexpected endpoint")
        day, source = blocks[len(captured)]
        captured.append(request.content)
        try:
            clock.check_request(request.content, day, source)
        except ValueError as exc:
            clock.require("Observation Date differs" in str(exc), "unexpected guard failure")
            accepted.append(False)
        else:
            accepted.append(True)
        # Both outcomes stay local. Finish the SDK call with an empty fixture response.
        response = dict(role="assistant", content=json.dumps({"memory": []}))
        return httpx.Response(200, json={"choices": [dict(index=0, message=response, finish_reason="stop")]})

    examples = [
        dict(number=i, date=f"Friday {day} January", text="The ferry reopened yesterday.")
        for i, day in enumerate((3, 10), 1)
    ]
    blocks = list(clock.blocks(examples))
    db = Memory.__new__(Memory)
    db.config = SimpleNamespace(llm=SimpleNamespace(config={}))
    db.custom_instructions = None
    db.db = Mock()
    db.db.get_last_messages.return_value = []
    db.embedding_model = Mock()
    db.embedding_model.embed.return_value = [0.0]
    db.vector_store = Mock()
    db.vector_store.search.return_value = []

    results = []
    with httpx.Client(transport=httpx.MockTransport(fixture), trust_env=False) as http:
        # Force transport selection before constructing the Mem0 provider.
        def local_client(**kwargs):
            return openai.OpenAI(api_key="unused", base_url="https://fixture.invalid/v1",
                                 http_client=http, max_retries=0)

        with patch("mem0.llms.openai.OpenAI", local_client):
            db.llm = OpenAILLM({"model": "fixture", "api_key": "unused"})
        try:
            db.add("Ferry notice", user_id="example", timestamp=blocks[0][0].isoformat())
        except ValueError as exc:
            clock.require("timestamp" in str(exc), "unexpected add error")
        else:
            raise ValueError("timestamp accepted, recheck the store version")
        clock.require(not captured, "write before timestamp rejection")

        # A coincident date should pass for the first block only on the last clock.
        for host in (dt.date(2028, 2, 1), dt.date(2028, 2, 2), blocks[0][0]):
            class Fixed(dt.datetime):
                @classmethod
                def now(cls, tz=None):
                    return cls(host.year, host.month, host.day, tzinfo=tz)

            captured.clear()
            with patch.object(prompts, "datetime", Fixed), patch.object(main, "display_first_run_notice"):
                for i, (_, source) in enumerate(blocks):
                    db.add([dict(role="user", content=source)], user_id="example",
                           metadata={"chapter": i + 1, "block": i})
            stats = clock.audit_requests(examples, captured)
            for (day, source), body in zip(blocks, captured, strict=True):
                clock.require(clock.request_dates(body, source) == (host, host), "unexpected runtime clock")
            results.append(stats)
    clock.require(accepted == [False, False, False, False, True, False], "wrong transport decision")
    return dict(timestamp_rejected=True, guard_rejected=accepted.count(False),
                guard_accepted=accepted.count(True), clocks=results)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as home:
        os.environ.update(MEM0_TELEMETRY="False", MEM0_DIR=home, ANONYMIZED_TELEMETRY="False")
        os.environ.pop("OPENROUTER_API_KEY", None)
        with patch("socket.socket.connect", side_effect=RuntimeError("network disabled")):
            print(json.dumps(probe(), indent=2))
