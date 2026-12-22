from importer import read_contacts


def test_simple_row():
    assert read_contacts("name,city\nAsha, Pune ") == [{"name": "Asha", "city": "Pune"}]


def test_quoted_comma():
    text = 'name,company\nRavi,"Mehta, Rao and Co"'
    assert read_contacts(text) == [{"name": "Ravi", "company": "Mehta, Rao and Co"}]
