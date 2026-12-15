import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from agent.tools.issue import factory


@pytest.fixture(params=["get_issues", "search_issues"])
def issue_tool(request):
    with patch("agent.tools.issue.Github") as github:
        client = github.return_value
        issues = [
            SimpleNamespace(
                number=number,
                title=f"Result {number}",
                html_url=f"https://github.com/owner/repo/issues/{number}",
                pull_request=None,
            )
            for number in (42, 43, 44)
        ]
        client.get_repo.return_value.get_issues.return_value = issues
        client.search_issues.return_value = issues
        tool = factory(token=None)[request.param]
        args = {"repo_name": "owner/repo", "max_num": 2}
        if request.param == "search_issues":
            args["keyword"] = "Result"
        yield tool, args


@pytest.mark.parametrize("filter_num", [42, "42"])
def test_excludes_current_issue_before_limiting_results(issue_tool, filter_num):
    tool, args = issue_tool
    results = json.loads(tool.invoke({**args, "filter_num": filter_num}))
    assert [item["issue_name"] for item in results] == [
        "Issue #43 - Result 43",
        "Issue #44 - Result 44",
    ]


@pytest.mark.parametrize("extra", [{}, {"filter_num": ""}, {"filter_num": None}])
def test_without_filter_keeps_first_results(issue_tool, extra):
    tool, args = issue_tool
    results = json.loads(tool.invoke({**args, **extra}))
    assert [item["issue_name"] for item in results] == [
        "Issue #42 - Result 42",
        "Issue #43 - Result 43",
    ]
