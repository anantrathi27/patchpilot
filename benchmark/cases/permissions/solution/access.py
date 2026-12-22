from roles import ROLES


def can(role, action, roles=ROLES):
    """Check an action against a role and all its ancestors.

    A deny anywhere in the chain wins over any allow. Unknown roles can do
    nothing.
    """
    allowed = False
    while role is not None:
        rules = roles.get(role)
        if rules is None:
            return False
        if action in rules["deny"]:
            return False
        allowed = allowed or action in rules["allow"]
        role = rules["parent"]
    return allowed
