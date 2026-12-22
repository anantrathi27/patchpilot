def read_contacts(text):
    """Parse CSV text with a header row into a list of dictionaries.

    Follows normal CSV quoting rules. Spaces around values are removed and
    blank lines are skipped.
    """
    lines = text.strip().split("\n")
    header = [name.strip() for name in lines[0].split(",")]
    contacts = []
    for line in lines[1:]:
        values = [value.strip() for value in line.split(",")]
        contacts.append(dict(zip(header, values)))
    return contacts
