from access import can


def test_deny_is_inherited():
    assert not can("suspended_trainee", "publish")
    assert can("suspended_trainee", "comment")


def test_ancestor_deny_beats_child_allow():
    roles = {
        "base": {"parent": None, "allow": set(), "deny": {"delete"}},
        "admin": {"parent": "base", "allow": {"delete"}, "deny": set()},
    }
    assert not can("admin", "delete", roles)


def test_unknown_role():
    assert not can("ghost", "read")
