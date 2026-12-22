import re


def render(template, values):
    """Replace each {{name}} with its value, converted to text.

    Spaces inside the braces are allowed. Inserted values are never treated as
    templates. Raises KeyError if a name has no value.
    """
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda match: str(values[match[1]]), template)
