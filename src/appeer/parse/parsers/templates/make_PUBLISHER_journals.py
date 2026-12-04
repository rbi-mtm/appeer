"""Print a <PUBLISHER>_journals.json file from a list of journal names.

Usage:

    python make_PUBLISHER_journals.py XYZ journals.txt > XYZ_journals.json

``journals.txt`` contains one journal name per line. Each journal gets one
name variant, its own name; add other spellings found on article pages to
``name_variants`` by hand.

"""

import json
import sys


def make_journals(publisher_code, names):
    """Return the journals index for ``publisher_code`` as a dict."""

    return {
        f'{publisher_code}_{index}': {
            'normalized_name': name,
            'name_variants': [name],
        }
        for index, name in enumerate(names)
    }


def main():
    """Print the journals index built from the command-line arguments."""

    if len(sys.argv) != 3:
        sys.exit(__doc__)

    publisher_code, list_path = sys.argv[1:]
    with open(list_path, encoding='utf-8') as list_file:
        names = [' '.join(line.split()) for line in list_file]
    names = list(dict.fromkeys(name for name in names if name))

    print(json.dumps(make_journals(publisher_code, names),
                     ensure_ascii=False, indent=4))


if __name__ == '__main__':
    main()
