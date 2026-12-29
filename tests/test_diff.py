from sarif.operations import diff_op
from sarif.sarif_file import SarifFile, SarifFileSet


def _file_set(*messages):
    results = [{"ruleId": "E1", "message": {"text": m}} for m in messages]
    run = {"tool": {"driver": {"name": "tool"}}, "results": results}
    file_set = SarifFileSet()
    file_set.add_file(SarifFile("a.sarif", {"runs": [run]}, mtime=1))
    return file_set


def test_diff_when_common_description_changes():
    diff = diff_op._calc_diff(
        _file_set("Unused variable x"),
        _file_set("Unused variable x", "Unused variable y"),
    )

    assert diff["all"] == {"+": 0, "-": 0}
    (code_info,) = diff["warning"]["codes"].values()
    assert (code_info["<"], code_info[">"]) == (1, 2)
