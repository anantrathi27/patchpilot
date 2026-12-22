"""Each role has a parent and the rules set directly on it."""

ROLES = {
    "viewer": {"parent": None, "allow": {"read"}, "deny": set()},
    "editor": {"parent": "viewer", "allow": {"write", "publish"}, "deny": set()},
    "suspended_editor": {"parent": "editor", "allow": set(), "deny": {"publish"}},
    "suspended_trainee": {"parent": "suspended_editor", "allow": {"comment"}, "deny": set()},
}
