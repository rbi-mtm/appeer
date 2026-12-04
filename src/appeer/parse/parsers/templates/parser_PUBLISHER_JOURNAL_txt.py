"""Template for a strict publisher parser.

To implement a parser for a new publisher (see also "Adding a new publisher"
in the README):

    (1) Copy this module to parsers/<PUBLISHER>/parser_<PUBLISHER>_ANY_txt.py
        and replace PUBLISHER and JOURNAL in the class name and in the
        ``publisher_code``/``journal_code`` arguments. The module and class
        names must match, otherwise the parser refuses to load.

    (2) Implement ``check_publisher_journal`` so that it accepts only article
        pages of this publisher.

    (3) Implement every cached property. Return ``None`` whenever a value
        cannot be found; never guess. Missing or invalid required fields make
        the parse fail, so incomplete records are never committed.

    (4) Optionally implement ``abstract``. Without it, the base class returns
        ``None`` and parses succeed with a ``missing_abstract`` warning.

``normalized_publisher`` and ``normalized_journal`` are provided by the base
class from parsers/publishers_index.json and
parsers/<PUBLISHER>/<PUBLISHER>_journals.json.

Helpers for meta tags, JSON-LD, authors, dates and abstracts are found in
appeer.parse.parsers.structured. For a complete example, see
parsers/NAT/parser_NAT_ANY_txt.py.

"""

import functools

from appeer.parse.metadata import (  # pylint: disable=unused-import
    normalize_doi,
    normalize_whitespace,
)
from appeer.parse.parsers.parser import Parser
from appeer.parse.parsers import soup_utils
from appeer.parse.parsers.structured import (  # pylint: disable=unused-import
    block_text,
    citation_authors,
    first_meta,
    history_date,
    normalize_date,
)


class Parser_PUBLISHER_JOURNAL_txt(Parser,
        publisher_code='PUBLISHER', journal_code='JOURNAL', data_type='txt'):
    """Parse complete metadata from PUBLISHER article pages."""

    @staticmethod
    def check_publisher_journal(input_data, parser='html.parser'):
        """Return ``(True, None)`` only for PUBLISHER article pages.

        Check something specific to the publisher's article pages, e.g.:

            first_meta(soup, 'citation_publisher') == 'PUBLISHER name'
            and bool(first_meta(soup, 'citation_title'))
            and bool(first_meta(soup, 'citation_journal_title'))

        """

        soup, exception = soup_utils.convert_2_soup(input_data, parser=parser)
        if exception:
            return False, exception
        is_publisher_page = False  # Replace with a check of ``soup``
        return is_publisher_page, None

    @functools.cached_property
    def doi(self):
        """Return the DOI, e.g. from the ``citation_doi`` meta tag.

        Reject DOIs whose prefix does not belong to the publisher.
        """

        return None

    @functools.cached_property
    def publisher(self):
        """Return the publisher name exactly as stated on the page."""

        return None

    @functools.cached_property
    def journal(self):
        """Return the journal name exactly as stated on the page."""

        return None

    @functools.cached_property
    def title(self):
        """Return the article title."""

        return None

    @functools.cached_property
    def publication_type(self):
        """Return the publication type, e.g. "Article"."""

        return None

    @functools.cached_property
    def author_names(self):
        """Return the author names as a list of str, in byline order."""

        return None

    @functools.cached_property
    def no_of_authors(self):
        """Return the number of authors."""

        return len(self.author_names) if self.author_names else None

    @functools.cached_property
    def affiliations(self):
        """Return one nonempty list of affiliations per author."""

        return None

    @functools.cached_property
    def received(self):
        """Return the received date as written on the page."""

        return None

    @functools.cached_property
    def accepted(self):
        """Return the accepted date as written on the page."""

        return None

    @functools.cached_property
    def published(self):
        """Return the first online publication date as written on the page."""

        return None

    @functools.cached_property
    def normalized_received(self):
        """Return the received date in YYYY-MM-DD format."""

        return normalize_date(self.received)

    @functools.cached_property
    def normalized_accepted(self):
        """Return the accepted date in YYYY-MM-DD format."""

        return normalize_date(self.accepted)

    @functools.cached_property
    def normalized_published(self):
        """Return the published date in YYYY-MM-DD format."""

        return normalize_date(self.published)

    @functools.cached_property
    def abstract(self):
        """Return the abstract as plain text (optional).

        Find the element that contains only the abstract, e.g.:

            return block_text(self._input_data.find(id='abstract'))

        Do not fall back to summary meta tags, which may be truncated.
        """

        return None
