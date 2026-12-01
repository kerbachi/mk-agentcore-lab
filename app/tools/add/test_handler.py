from handler import handler


def test_adds_integers():
    assert handler({"a": 17, "b": 25}, None) == {"result": 42}


def test_adds_floats_and_negatives():
    assert handler({"a": 3.5, "b": -1.25}, None) == {"result": 2.25}


def test_missing_argument():
    assert "error" in handler({"a": 1}, None)


def test_non_numeric_argument():
    assert "error" in handler({"a": "1", "b": 2}, None)


def test_bool_rejected():
    assert "error" in handler({"a": True, "b": 2}, None)
