"""Actual offline initialize, parse, commit, and query workflow."""

import json
import threading
from pathlib import Path

import pytest
from click.testing import CliRunner

from appeer.cli import appeer_cli
from appeer.db.jobs_db import JobsDB
from appeer.db.pub_db import PubDB
from appeer.parse.parse_job import ParseJob


FIXTURES = Path(__file__).parent / 'fixtures'


def appeer_logger_threads():
    return [
        thread for thread in threading.enumerate()
        if thread.name.startswith('appeer-log-')
    ]


def test_cli_pipeline_commits_only_complete_successful_parses(tmp_path):
    broken = tmp_path / 'broken.html'
    broken.write_text(
        (FIXTURES / 'nature_current_article.html').read_text(encoding='utf-8')
        .replace('10.1038/s41598-025-92476-w', 'invalid DOI'),
        encoding='utf-8',
    )

    runner = CliRunner()
    initialized = runner.invoke(appeer_cli, ['init'], input='\n')
    assert initialized.exit_code == 0, initialized.output

    parsed = runner.invoke(appeer_cli, [
        'parse', '-F',
        str(FIXTURES / 'nature_current_article.html'), str(broken),
        '--job_label', 'pipeline_parse',
    ])
    assert parsed.exit_code == 0, parsed.output
    assert 'SQLite objects created in a thread' not in parsed.output
    assert not appeer_logger_threads()

    with JobsDB() as jobs:
        actions = jobs.parses.get_actions_by_label('pipeline_parse')
        assert [action.success for action in actions] == ['T', 'F']
        assert actions[0].abstract.startswith('Catheter-related infections')
        assert actions[1].title.startswith('Chlorhexidine solutions')
        assert 'doi' in json.loads(actions[1].invalid_fields)
        assert actions[1].raw_sha256

    committed = runner.invoke(appeer_cli, [
        'commit', '-P', 'pipeline_parse',
        '--job_label', 'pipeline_commit',
    ])
    assert committed.exit_code == 0, committed.output
    assert not appeer_logger_threads()

    with PubDB(read_only=True) as publications:
        rows = publications.pub.entries
        assert len(rows) == 1
        assert rows[0].doi == '10.1038/s41598-025-92476-w'
        assert rows[0].raw_sha256
        assert rows[0].parser == 'Parser_NAT_ANY_txt'
        assert rows[0].abstract.endswith(
            '\n\nPROSPERO registration number: CRD42024507163.')

    output = tmp_path / 'publications.json'
    searched = runner.invoke(appeer_cli, [
        'pub', 'search', '--get_title', '--get_author_names',
        '--output', str(output),
    ])
    assert searched.exit_code == 0, searched.output
    payload = json.loads(output.read_text(encoding='utf-8'))
    assert len(payload) == 1
    assert payload[0]['doi'] == '10.1038/s41598-025-92476-w'
    assert payload[0]['abstract'] == rows[0].abstract
    assert payload[0]['author_names'] == [
        'Aiping Deng', 'Fangli Xiong', 'Qiuping Ren']

    without_abstract = tmp_path / 'without-abstract.json'
    searched = runner.invoke(appeer_cli, [
        'pub', 'search', '--no_abstract', '--output', str(without_abstract),
    ])
    assert searched.exit_code == 0, searched.output
    trimmed = json.loads(without_abstract.read_text(encoding='utf-8'))
    assert trimmed[0]['abstract'] is None


def test_parse_preparation_failure_stops_logger(monkeypatch):
    runner = CliRunner()
    initialized = runner.invoke(appeer_cli, ['init'], input='\n')
    assert initialized.exit_code == 0, initialized.output

    with ParseJob() as job:
        job.new_job(label='logger_failure', mode='F')

        def fail_preparation(data_source):
            del data_source
            raise RuntimeError('simulated preparation failure')

        monkeypatch.setattr(job, '_prepare_parsing', fail_preparation)
        with pytest.raises(RuntimeError, match='simulated preparation failure'):
            job.add_publications(data_source=[])

    assert not appeer_logger_threads()
