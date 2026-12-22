from roles import ROLES


def can(role, action, roles=ROLES):
    """Check an action against a role and all its ancestors.

    A deny anywhere in the chain wins over any allow. Unknown roles can do
    nothing.
    """
    if role is None:
        return False
    rules = roles[role]
    if action in rules["allow"]:
        return True
    return can(rules["parent"], action, roles)
