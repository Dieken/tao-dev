import json

from test_cli import run
from test_documents import DOC, REQ, UC, spec
from test_glossary import glossary

RULE = 'TAO-TERM-001'


def block(preferred, avoided, scope=None):
    scope_line = f':scope: {scope}\n' if scope else ''
    return (f'```{{term}} {preferred}\n:avoid: {json.dumps(avoided, ensure_ascii=False)}\n'
            f'{scope_line}\nAn example mentions {avoided[0]}.\n```\n')


def test_opt_in_matches_document_language_and_reports_body_locations(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    chinese = spec().replace('保留已有文件。', '保留已有文件。\n运行时不要写回制品。')
    chinese = chinese.replace('比较导出前后的内容。', '比较制品内容。')
    chinese += '\n附英文原文 payload blob。\n\n> 制品\n\n`制品`\n\n```text\n制品\n```\n'
    chinese += '\n[制品](https://example.com)\n'
    english = spec().replace('locale: zh-Hans', 'locale: en')
    for old in (DOC, REQ, UC):
        english = english.replace(old, old[:-1] + '3')
    english = english.replace('保留已有文件。', 'Save the Payload Blob. Keep the payload blobs list and 制品.')
    (docs / 'chinese.md').write_text(chinese, encoding='utf-8')
    (docs / 'english.md').write_text(english, encoding='utf-8')
    (docs / 'zh.md').write_text(glossary(block('产物', ['制品'])).replace(DOC, DOC[:-1] + '4')
                                       .replace('locale: en', 'locale: zh-Hans'), encoding='utf-8')
    (docs / 'en.md').write_text(glossary(block('payload', ['payload blob'])).replace(DOC, DOC[:-1] + '5'),
                                encoding='utf-8')

    default = run(tmp_path, 'verify')
    assert default.returncode == 0, default.stderr
    assert not [d for d in json.loads(default.stdout)['diagnostics'] if d['rule_id'] == RULE]

    checked = run(tmp_path, 'verify', '--check-terms')
    assert checked.returncode == 0, checked.stderr
    report = json.loads(checked.stdout)
    assert report['outputs']['documents']['terminology_checked'] is True
    found = [d for d in report['diagnostics'] if d['rule_id'] == RULE]
    assert {(d['path'], d['line'], d['message_locale'], d['related_locations'][0]['path']) for d in found} == {
        ('docs/chinese.md', chinese.splitlines().index('运行时不要写回制品。') + 1, 'zh-Hans', 'docs/zh.md'),
        ('docs/chinese.md', chinese.splitlines().index('比较制品内容。') + 1, 'zh-Hans', 'docs/zh.md'),
        ('docs/english.md', english.splitlines().index('Save the Payload Blob. Keep the payload blobs list and 制品.') + 1,
         'en', 'docs/en.md'),
    }
    assert len(found) == 3
    assert all(d['severity'] == 'warning' for d in found)

    sarif = run(tmp_path, 'verify', '--check-terms', '--format', 'sarif', '--diagnostic-locale', 'en')
    assert sarif.returncode == 0, sarif.stderr
    items = [item for item in json.loads(sarif.stdout)['runs'][0]['results'] if item['ruleId'] == RULE]
    assert len(items) == 3
    assert {item['level'] for item in items} == {'warning'}
    assert {item['properties']['message_locale'] for item in items} == {'en'}
    assert all(item['relatedLocations'] for item in items)


def test_ambiguous_or_scoped_words_are_not_suggested(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    source = spec().replace('locale: zh-Hans', 'locale: en').replace(
        '保留已有文件。', 'Account identity, conflicting word, scoped phrase.')
    (docs / 'spec.md').write_text(source, encoding='utf-8')
    terms = ''.join([
        block('identifier', ['identity'], 'document IDs'),
        block('first choice', ['conflicting word']),
        block('second choice', ['conflicting word']),
        block('outside scope', ['scoped phrase']),
        block('inside scope', ['scoped phrase'], 'internal UI'),
    ])
    (docs / 'terms.md').write_text(glossary(terms).replace(DOC, DOC[:-1] + '4'), encoding='utf-8')
    checked = run(tmp_path, 'verify', '--check-terms')
    assert checked.returncode == 0, checked.stderr
    assert not [d for d in json.loads(checked.stdout)['diagnostics'] if d['rule_id'] == RULE]


def test_optional_terms_preserve_invalid_document_diagnostics(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    (docs / 'spec.md').write_text(spec().replace('locale: zh-Hans', 'locale:'), encoding='utf-8')
    result = run(tmp_path, 'verify', '--check-terms')
    assert result.returncode == 1, result.stderr
    report = json.loads(result.stdout)
    assert report['status'] == 'failed'
    assert any('locale' in d['message'] and d['severity'] == 'error' for d in report['diagnostics'])


def test_preferred_phrases_protect_only_their_own_occurrences(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    prose = [
        '请保存构建制品清单和项目任务列表。',
        '请保存构建制品清单和制品。',
        '请列出任务。',
        'Read the final review report and open the draft summary.',
        'Read the final review report before requesting a review.',
        'Review the summary.',
    ]
    source = spec().replace('保留已有文件。', '\n'.join(prose))
    terms = (block('构建制品清单', ['制品']) + block('项目任务', ['任务'])
             + block('任务列表', ['列表']) + block('final review report', ['review'])
             + block('draft summary', ['summary']))
    (docs / 'spec.md').write_text(source, encoding='utf-8')
    (docs / 'terms.md').write_text(glossary(terms).replace(DOC, DOC[:-1] + '4')
                                  .replace('locale: en', 'locale: zh-Hans'), encoding='utf-8')
    checked = run(tmp_path, 'verify', '--check-terms')
    assert checked.returncode == 0, checked.stderr
    lines = [d['line'] for d in json.loads(checked.stdout)['diagnostics'] if d['rule_id'] == RULE]
    assert sorted(lines) == sorted(source.splitlines().index(prose[i]) + 1 for i in (1, 2, 4, 5, 5))


def test_latin_word_boundaries_distinguish_inflection_from_adjacent_han(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    prose = [
        'Keep the résumés, prérésumé and drafts.',
        '请提交RÉSUMÉ和附件。',
        '每个draft均需审阅。',
        '请勿改动draft_id或mydraft。',
    ]
    source = spec().replace('保留已有文件。', '\n'.join(prose))
    terms = block('简历', ['résumé']) + block('草稿', ['draft'])
    (docs / 'spec.md').write_text(source, encoding='utf-8')
    (docs / 'terms.md').write_text(glossary(terms).replace(DOC, DOC[:-1] + '4')
                                  .replace('locale: en', 'locale: zh-Hans'), encoding='utf-8')
    checked = run(tmp_path, 'verify', '--check-terms')
    assert checked.returncode == 0, checked.stderr
    lines = [d['line'] for d in json.loads(checked.stdout)['diagnostics'] if d['rule_id'] == RULE]
    assert sorted(lines) == [source.splitlines().index(prose[i]) + 1 for i in (1, 2)]
