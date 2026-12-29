from sarif.sarif_file import SarifFile, SarifFileSet


def test_has_blame_info_in_a_directory():
    data = {"runs": [{"results": [{"properties": {"blame": {"author": "a"}}}]}]}
    directory = SarifFileSet()
    directory.add_file(SarifFile("a.sarif", data, mtime=1))
    file_set = SarifFileSet()
    file_set.add_dir(directory)

    assert file_set.has_blame_info()
