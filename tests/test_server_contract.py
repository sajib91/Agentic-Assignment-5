"""Source-level contract checks that do not require the MCP SDK to import."""
import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
TREE = ast.parse((ROOT / "server.py").read_text(encoding="utf-8"))


def _registered_tool_functions():
    registered = {}
    for node in TREE.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            if (
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and isinstance(decorator.func.value, ast.Name)
                and decorator.func.value.id == "mcp"
                and decorator.func.attr == "tool"
            ):
                registered[node.name] = node
    return registered


def test_read_only_client_exposes_only_search_and_exact_lookup():
    tools = _registered_tool_functions()
    assert set(tools) == {"search_notices", "get_notice_by_id"}


def test_legacy_search_parameters_remain_and_role_is_not_model_selectable():
    search = _registered_tool_functions()["search_notices"]
    names = [arg.arg for arg in search.args.args]
    assert names[:2] == ["query", "max_results"]
    assert "user_role" not in names
