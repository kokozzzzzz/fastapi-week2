import pytest

from app.tools.registry import (
    TOOL_REGISTRY,
    get_tool_schemas,
    register_tool,
)


def test_registered_tools():

    assert "calculator" in TOOL_REGISTRY

    assert "search_knowledge_base" in TOOL_REGISTRY

    assert "get_current_time" in TOOL_REGISTRY


def test_generate_schemas():

    schemas = get_tool_schemas()

    names = {
        item["function"]["name"]
        for item in schemas
    }

    assert "calculator" in names

    assert "get_current_time" in names


def test_duplicate_tool():

    tool = TOOL_REGISTRY["calculator"]

    with pytest.raises(ValueError):
        register_tool(tool)


def test_allowed_tools():

    schemas = get_tool_schemas({
        "calculator"
    })

    assert len(schemas) == 1

    assert (
        schemas[0]["function"]["name"]
        == "calculator"
    )


def test_empty_permissions():

    schemas = get_tool_schemas(set())

    assert schemas == []