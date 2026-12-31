def test_pytest_option_selects_the_requested_empresa(empresa_id, pytestconfig):
    requested_id = pytestconfig.getoption("--empresa-id")

    if requested_id is None:
        assert empresa_id == 1
    else:
        assert str(empresa_id) == requested_id
