from template import render


def test_basic():
    assert render("Hi {{name}}, you owe {{amount}}", {"name": "Asha", "amount": 50}) == (
        "Hi Asha, you owe 50")


def test_value_that_looks_like_a_placeholder():
    values = {"name": "{{amount}}", "amount": 50}
    assert render("Hi {{name}}", values) == "Hi {{amount}}"
