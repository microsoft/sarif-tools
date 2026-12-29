import pytest

from sarif.sarif_file import SarifFile


@pytest.mark.parametrize(
    "file_name, expected_name, expected_extension",
    [
        ("scan.sarif", "scan", "sarif"),
        ("scan.sarif.json", "scan", "sarif.json"),
        ("scan.v1.sarif", "scan.v1", "sarif"),
        ("My.Project.SARIF.JSON", "My.Project", "SARIF.JSON"),
        ("scan", "scan", ""),
    ],
)
def test_split_file_name(file_name, expected_name, expected_extension):
    sarif_file = SarifFile(file_name, {"runs": []}, mtime=1)

    assert sarif_file.get_file_name_without_extension() == expected_name
    assert sarif_file.get_file_name_extension() == expected_extension
