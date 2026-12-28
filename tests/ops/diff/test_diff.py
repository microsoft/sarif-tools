import datetime
import json
import os
import tempfile

from sarif.operations import diff_op
from sarif import sarif_file

SARIF_WITH_1_ISSUE = {
    "$schema": "https://schemastore.azurewebsites.net/schemas/json/sarif-2.1.0-rtm.5.json",
    "version": "2.1.0",
    "runs": [
        {
            "tool": {"driver": {"name": "unit test"}},
            "results": [
                {
                    "ruleId": "CA2101",
                    "level": "error",
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {
                                    "uri": "file:///C:/Code/main.c",
                                    "index": 0,
                                },
                                "region": {"startLine": 24, "startColumn": 9},
                            }
                        }
                    ],
                }
            ],
        }
    ],
}

SARIF_WITH_2_ISSUES = {
    "$schema": "https://schemastore.azurewebsites.net/schemas/json/sarif-2.1.0-rtm.5.json",
    "version": "2.1.0",
    "runs": [
        {
            "tool": {"driver": {"name": "unit test"}},
            "results": [
                {
                    "ruleId": "CA2101",
                    "level": "error",
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {
                                    "uri": "file:///C:/Code/main.c",
                                    "index": 0,
                                },
                                "region": {"startLine": 24, "startColumn": 9},
                            }
                        }
                    ],
                },
                {
                    "ruleId": "CA2102",
                    "level": "error",
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {
                                    "uri": "file:///C:/Code/main.c",
                                    "index": 0,
                                },
                                "region": {"startLine": 34, "startColumn": 9},
                            }
                        }
                    ],
                },
            ],
            "columnKind": "utf16CodeUnits",
        }
    ],
}


def test_print_diff():
    mtime = datetime.datetime.now()
    old_sarif = sarif_file.SarifFile(
        "SARIF_WITH_1_ISSUE", SARIF_WITH_1_ISSUE, mtime=mtime
    )
    new_sarif = sarif_file.SarifFile(
        "SARIF_WITH_2_ISSUES", SARIF_WITH_2_ISSUES, mtime=mtime
    )
    with tempfile.TemporaryDirectory() as tmp:
        file_path = os.path.join(tmp, "diff.json")
        result = diff_op.print_diff(
            old_sarif, new_sarif, file_path, check_level="warning"
        )
        with open(file_path, "rb") as f_in:
            diff_dict = json.load(f_in)
        assert result == 1
        assert diff_dict == {
            "all": {"+": 1, "-": 0},
            "error": {
                "+": 1,
                "-": 0,
                "codes": {
                    "CA2102": {
                        "<": 0,
                        ">": 1,
                        "+@": [{"Location": "file:///C:/Code/main.c", "Line": 34}],
                    }
                },
            },
            "warning": {"+": 0, "-": 0, "codes": {}},
            "note": {"+": 0, "-": 0, "codes": {}},
        }
        # If issues have decreased, return value should be 0.
        assert (
            diff_op.print_diff(new_sarif, old_sarif, file_path, check_level="warning")
            == 0
        )


def test_print_diff_with_missing_line(tmp_path):
    def result(line):
        location = {"artifactLocation": {"uri": "src/main.py"}}
        if line is not None:
            location["region"] = {"startLine": line}
        return {
            "ruleId": "D100",
            "message": {"text": "sample"},
            "locations": [{"physicalLocation": location}],
        }

    run = {
        "tool": {"driver": {"name": "unit test"}},
        "results": [result(27), result(None), result(4)],
    }
    new_sarif = sarif_file.SarifFile(
        "new.sarif", {"version": "2.1.0", "runs": [run]}, mtime=datetime.datetime.now()
    )
    output = tmp_path / "diff.json"
    diff_op.print_diff(sarif_file.SarifFileSet(), new_sarif, output)

    diff = json.loads(output.read_text(encoding="utf-8"))
    locations = diff["warning"]["codes"]["D100 sample"]["+@"]
    assert [location["Line"] for location in locations] == [1, 4, 27]
