import pytest

from sarif.sarif_file import SarifRun


@pytest.mark.parametrize(
    "artifact_location, expected_path",
    [
        ({"index": 0}, "src/main.py"),
        ({"index": 1}, "src/lib.py"),
        ({"index": 0, "uri": "inline.py"}, "inline.py"),
        ({"index": -1}, "-"),
        ({"index": 2}, "-"),
    ],
)
def test_record_artifact_location(artifact_location, expected_path):
    physical_location = {
        "artifactLocation": artifact_location,
        "region": {"startLine": 27},
    }
    result = {
        "ruleId": "D100",
        "message": {"text": "sample"},
        "locations": [{"physicalLocation": physical_location}],
    }
    run = {
        "tool": {"driver": {"name": "test"}},
        "artifacts": [
            {"location": {"uri": "src/main.py"}},
            {"location": {"uri": "src/lib.py"}},
        ],
        "results": [result],
    }

    record = SarifRun(None, 0, run).get_records()[0]
    assert record["Location"] == expected_path
    assert record["Line"] == 27
