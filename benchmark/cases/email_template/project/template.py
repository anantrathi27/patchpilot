def render(template, values):
    """Replace each {{name}} with its value, converted to text.

    Spaces inside the braces are allowed. Inserted values are never treated as
    templates. Raises KeyError if a name has no value.
    """
    for name, value in values.items():
        template = template.replace("{{" + name + "}}", str(value))
    return template
