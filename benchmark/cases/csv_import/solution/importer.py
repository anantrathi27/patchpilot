import csv
import io


def read_contacts(text):
    """Parse CSV text with a header row into a list of dictionaries.

    Follows normal CSV quoting rules. Spaces around values are removed and
    blank lines are skipped.
    """
    rows = [[value.strip() for value in row]
            for row in csv.reader(io.StringIO(text, newline="")) if any(v.strip() for v in row)]
    if not rows:
        return []
    return [dict(zip(rows[0], row)) for row in rows[1:]]
