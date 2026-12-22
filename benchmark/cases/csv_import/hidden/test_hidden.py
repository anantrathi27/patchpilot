from importer import read_contacts


def test_escaped_quotes():
    text = 'name,note\nRavi,"said ""hi"", twice"'
    assert read_contacts(text) == [{"name": "Ravi", "note": 'said "hi", twice'}]


def test_newline_inside_quotes():
    text = 'name,address\nRavi,"Line 1\nLine 2"'
    assert read_contacts(text) == [{"name": "Ravi", "address": "Line 1\nLine 2"}]


def test_blank_lines_and_empty_text():
    assert read_contacts("name\nA\n\nB\n") == [{"name": "A"}, {"name": "B"}]
    assert read_contacts("") == []
