appeer
======

``appeer`` is a command-line tool for collecting publication metadata and
exploring how long peer review takes. It supports current article pages from
ACS Publications, APS Journals, Elsevier ScienceDirect, Nature Portfolio, and
the Royal Society of Chemistry.

The project is experimental and supports current article pages only.

Installation
------------

``appeer`` requires Python 3.13 or newer. We recommend installing it in a
dedicated conda environment. Clone the repository and install it in editable
mode, so that changes to the source code take effect without reinstalling:

.. code:: shell

   conda create -n appeer python=3.13
   conda activate appeer
   git clone https://github.com/rbi-mtm/appeer.git
   cd appeer
   python -m pip install -e .
   appeer init

``appeer init`` asks where to store its data; press Enter to keep the default
directory.

Quick start
-----------

Create a text file containing one article URL or DOI per line:

.. code:: text

   10.1039/D3OB00424D
   https://www.nature.com/articles/s41598-025-92476-w

Then collect, process, and save the publication data:

.. code:: shell

   appeer scrape publications.txt
   appeer parse
   appeer commit

Full example: two Nature articles
---------------------------------

This example goes from article URLs to a JSON file with the metadata of two
*Scientific Reports* articles. Create ``nature.txt`` with one URL or DOI per
line:

.. code:: text

   https://www.nature.com/articles/s41598-025-92476-w
   10.1038/s41598-026-40814-x

Download the article pages, extract their metadata, and save the complete
records to the publications database:

.. code:: shell

   appeer scrape nature.txt
   appeer parse
   appeer commit

``appeer parse`` and ``appeer commit`` without arguments process everything
that has not been parsed or committed yet. Print a summary of the saved
publications:

.. code:: shell

   appeer pub search

.. code:: text

   Search Summary
   ––––––––––––––
   no_of_publications   2
   no_of_publishers     1
   no_of_journals       1
   warning_count        0
   min_received         2024-08-07
   max_received         2025-08-10
   ...

Export every available field to JSON:

.. code:: shell

   appeer pub search --get_title --get_publication_type --get_no_of_authors \
       --get_author_names --get_affiliations --output nature.json

``nature.json`` contains one record per article (abstract shortened here):

.. code:: json

   {
     "doi": "10.1038/s41598-026-40814-x",
     "publisher": "Nature Portfolio",
     "journal": "Scientific Reports",
     "normalized_received": "2025-08-10",
     "normalized_accepted": "2026-02-16",
     "normalized_published": "2026-03-06",
     "received_2_accepted": 190,
     "received_2_published": 208,
     "accepted_2_published": 18,
     "title": "Tolerance of outbreak-associated Candida parapsilosis isolates to antiseptics in a dry surface biofilm model",
     "publication_type": "OriginalPaper",
     "no_of_authors": 5,
     "author_names": [
       "Gabrielle Lameado Pereira",
       "Jenyffie Araujo Belizario",
       "Sérgio Ricardo Ambrósio",
       "Gil Benard",
       "Regina Helena Pires"
     ],
     "affiliations": [
       ["Microbiology Laboratory, University of Franca (Universidade de Franca), Franca, Brazil"],
       ["Microbiology Laboratory, University of Franca (Universidade de Franca), Franca, Brazil"],
       ["Microbiology Laboratory, University of Franca (Universidade de Franca), Franca, Brazil"],
       ["Laboratory of Medical Mycology (LIM-53), Institute of Tropical Medicine and Hospital das Clínicas, Faculty of Medicine, University of São Paulo (Universidade de São Paulo), São Paulo, Brazil"],
       ["Microbiology Laboratory, University of Franca (Universidade de Franca), Franca, Brazil"]
     ],
     "abstract": "This study investigated the susceptibility of Candida parapsilosis clinical isolates, ...",
     "warnings": []
   }

The ``*_2_*`` fields are the number of days between the received, accepted,
and published dates. Abstracts are included by default; pass
``--no_abstract`` to leave them out.

Parsing local files
-------------------

Some publishers block automated downloads. In that case, save the article
pages yourself and parse them directly with ``appeer parse -F``. In the
browser, use *Save Page As* and choose *Webpage, HTML only*, and check that the
saved page is the article itself rather than a security check.

.. code:: shell

   appeer parse -F saved_pages/*.html --job_label my_local_parse
   appeer commit

Files are parsed independently of any scrape job, and the publisher of each
page is detected automatically. Pages that cannot be parsed completely, such as
unsupported layouts or blocked pages, are recorded as failed and are not
committed. To see which files succeeded, run:

.. code:: shell

   appeer pjob -j my_local_parse

``appeer commit -P my_local_parse`` commits only that parse job. The committed
publications can then be searched and exported with ``appeer pub search`` as
shown above.

Search publications
-------------------

Print a summary of all saved publications:

.. code:: shell

   appeer pub search

Filter by date and export the results as JSON:

.. code:: shell

   appeer pub search --min_received 2024 --max_received 2025 \
       --get_title --get_author_names --output publications.json

Dates may be written as ``YYYY``, ``YYYY-MM``, or ``YYYY-MM-DD``. Searches can
also be filtered by publisher, journal, publication type, acceptance date, and
publication date.

Input files
-----------

``appeer scrape`` accepts:

* a text file containing one URL or DOI per line;
* a Publish or Perish JSON export containing article URLs.

Only complete, valid publication records are added to search results. Unusual
or incomplete records remain available for review without affecting summary
statistics.

Help
----

Use ``--help`` to see the available commands and options:

.. code:: shell

   appeer --help
   appeer scrape --help
   appeer pub search --help

If a command says that ``appeer`` has not been initialized, run ``appeer init``.
