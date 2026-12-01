from app.tools.calculator import calculator


def test_calculator():

    assert calculator("1+2") == "3"

    assert calculator("2*3+4") == "10"

    assert calculator("(1250+350)*0.85") == "1360.0"

    assert calculator("10/2") == "5.0"

    assert calculator("-1-5") == "-6"


def test_calculator_invalid():

    assert calculator("1/0").startswith("计算失败")

    assert calculator("__import__('os')").startswith("计算失败")