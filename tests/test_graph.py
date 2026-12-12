import re

from types import SimpleNamespace
from langchain_core.tools import tool
from langgraph.types import Command

from scout.graph import build_graph
from scout.models import Intake, Plan, Batch, Brief, PostingAnalysis


@tool
def fixture_jobs(
    country: str, title: str, location: str, days: int, page: int = 1
) -> dict:
    """Return synthetic job postings for testing."""

    return {
        "postings": [
            {
                "id": str(i),
                "title": title,
                "employer": "Synthetic employer",
                "created": None,
                "description": "SQL required",
                "salary_is_predicted": 1,
            }
            for i in range(12)
        ]
    }


class FakeModel:

    def with_structured_output(self, schema):

        def invoke(prompt):

            if schema is Intake:

                if "Engineer" in prompt and "Software" not in prompt:
                    return Intake(questions=["Which engineering specialty?"])

                return Intake(role="Software Engineer", location="Texas", country="us")

            if schema is Plan:

                return Plan(titles=["Software Engineer"], target=15)

            if schema is Batch:

                return Batch(
                    postings=[
                        PostingAnalysis(id=str(i), relevant=True, skills=["SQL"])
                        for i in range(12)
                    ]
                )

            if schema is Brief:

                return Brief.model_validate_json(prompt[prompt.index("{") :])

        return SimpleNamespace(invoke=invoke)

    def bind_tools(self, tools, tool_choice):

        def invoke(prompt):

            days = int(re.search(r"days (\d+)", prompt).group(1))

            return SimpleNamespace(
                tool_calls=[
                    {
                        "name": "fixture_jobs",
                        "args": {
                            "country": "us",
                            "title": "Software Engineer",
                            "location": "Texas",
                            "days": days,
                        },
                    }
                ]
            )

        return SimpleNamespace(invoke=invoke)


def test_interrupt_resume_and_retries():

    graph = build_graph(FakeModel(), fixture_jobs)

    config = {"configurable": {"thread_id": "ambiguous"}}

    result = graph.invoke({"request": "Engineer, Texas"}, config)

    assert result["__interrupt__"]

    result = graph.invoke(Command(resume="Software"), config)

    assert result["metrics"]["relevant"] == 12
    assert result["retries"] == 2
    assert len(result["postings"]) == 12

    assert result["questions"][0]["answer"] == "Software"

    assert result["brief"]["insights"][0]["evidence_count"] == 12


def test_clear():

    graph = build_graph(FakeModel(), fixture_jobs)

    result = graph.invoke(
        {"request": "Software Engineer, Texas, United States"},
        {"configurable": {"thread_id": "clear"}},
    )

    assert not result.get("questions")
    assert "brief" in result


@tool
def failing_jobs(
    country: str, title: str, location: str, days: int, page: int = 1
) -> dict:
    """Simulate an unavailable jobs API."""

    return {"error": "Simulated rate limit"}


class FailingModel(FakeModel):

    def bind_tools(self, tools, tool_choice):

        original = super().bind_tools(tools, tool_choice)

        def invoke(prompt):

            msg = original.invoke(prompt)
            msg.tool_calls[0]["name"] = "failing_jobs"

            return msg

        return SimpleNamespace(invoke=invoke)


def test_api_error_is_graceful():

    graph = build_graph(FailingModel(), failing_jobs)

    result = graph.invoke(
        {"request": "Software Engineer, Texas, United States"},
        {"configurable": {"thread_id": "failure"}},
    )

    assert result["retries"] == 2
    assert result["metrics"]["relevant"] == 0

    assert "Simulated rate limit" in result["errors"]

    assert result["brief"]["salary_band"] == "Insufficient evidence for a band"
