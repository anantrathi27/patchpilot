from access import can


def test_inherited_permission():
    assert can("editor", "read")


def test_suspended_editor_cannot_publish():
    assert not can("suspended_editor", "publish")
    assert can("suspended_editor", "write")
