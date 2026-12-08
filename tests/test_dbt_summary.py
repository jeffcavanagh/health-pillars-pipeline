import json
import runpy
import sys
from pathlib import Path

import dbt_summary
import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def make_result(unique_id, status, **extra):
    return {"unique_id": unique_id, "status": status, **extra}


SAMPLE = {
    "elapsed_time": 12.4,
    "results": [
        make_result("model.proj.stg_a", "success"),
        make_result("model.proj.stg_b", "error", message="Database Error\nboom"),
        make_result("model.proj.fct_c", "skipped"),
        make_result("seed.proj.lookup", "success"),
        make_result("test.proj.unique_stg_a_id.abc123", "pass"),
        make_result("test.proj.not_null_stg_a_id.def456", "warn", failures=2),
        make_result("test.proj.value_between_x.ghi789", "fail", failures=5),
    ],
}


def test_short_name_extracts_node_name():
    assert dbt_summary.short_name("test.proj.my_test.abc123") == "my_test"
    assert dbt_summary.short_name("odd") == "odd"


@pytest.mark.parametrize(
    "node,expected",
    [
        ({"status": "fail", "failures": 5}, "5 failing rows"),
        ({"status": "error", "message": "Boom\nmore detail"}, "Boom"),
        ({"status": "error", "message": None}, "error"),
        ({"status": "error", "message": "   "}, "error"),
    ],
)
def test_describe_gives_one_line_reason(node, expected):
    assert dbt_summary.describe(node) == expected


def test_summarize_counts_by_type_and_collects_failures():
    counts, problems = dbt_summary.summarize(SAMPLE)

    assert counts["model"] == {"success": 1, "error": 1, "skipped": 1}
    assert counts["test"]["warn"] == 1
    assert [p["status"] for p in problems] == ["error", "fail"]


def test_markdown_table_rows_and_order():
    lines = dbt_summary.to_markdown(SAMPLE).splitlines()

    models = "| models | 3 | 1 | 1 | 0 | 1 |"
    seeds = "| seeds | 1 | 1 | 0 | 0 | 0 |"
    tests = "| tests | 3 | 1 | 1 | 1 | 0 |"
    assert lines.index(models) < lines.index(seeds) < lines.index(tests)
    assert "Total time: 12s" in lines


def test_markdown_lists_failures_with_reasons():
    markdown = dbt_summary.to_markdown(SAMPLE)

    assert "**Failures**" in markdown
    assert "- `stg_b`: Database Error" in markdown
    assert "- `value_between_x`: 5 failing rows" in markdown


def test_markdown_has_no_failures_section_when_everything_passes():
    run_results = {"results": [make_result("model.proj.a", "success")]}

    markdown = dbt_summary.to_markdown(run_results)

    assert "Failures" not in markdown
    assert "Total time: 0s" in markdown


def test_unknown_resource_types_sort_after_known_ones():
    run_results = {
        "results": [
            make_result("analysis.proj.x", "success"),
            make_result("model.proj.a", "success"),
        ]
    }

    lines = dbt_summary.to_markdown(run_results).splitlines()

    assert lines.index("| models | 1 | 1 | 0 | 0 | 0 |") < lines.index(
        "| analysiss | 1 | 1 | 0 | 0 | 0 |"
    )


def test_main_prints_summary_for_given_file(tmp_path, capsys):
    path = tmp_path / "run_results.json"
    path.write_text(json.dumps(SAMPLE))

    dbt_summary.main(str(path))

    assert "### dbt build results" in capsys.readouterr().out


def test_main_defaults_to_dbt_target_folder(tmp_path, capsys):
    target = tmp_path / "dbt" / "target"
    target.mkdir(parents=True)
    (target / "run_results.json").write_text(json.dumps(SAMPLE))

    dbt_summary.main()

    assert "### dbt build results" in capsys.readouterr().out


def test_script_runs_main_when_executed(tmp_path, capsys, monkeypatch):
    path = tmp_path / "run_results.json"
    path.write_text(json.dumps(SAMPLE))
    monkeypatch.setattr(sys, "argv", ["dbt_summary.py", str(path)])

    runpy.run_path(str(SCRIPTS_DIR / "dbt_summary.py"), run_name="__main__")

    assert "### dbt build results" in capsys.readouterr().out
