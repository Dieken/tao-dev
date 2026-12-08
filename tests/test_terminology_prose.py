from taolib.documents import validate
from test_documents import DOC, spec
from test_glossary import glossary
from test_terminology import RULE, block


def check_lines(tmp_path, prose, expected):
    source = spec().replace('locale: zh-Hans', 'locale: en').replace('保留已有文件。', prose)
    spec_path = tmp_path / 'spec.md'
    spec_path.write_text(source, encoding='utf-8')
    terms = glossary(block('current name', ['cat', 'payload blob', 'legacy']))
    terms_path = tmp_path / 'terms.md'
    terms_path.write_text(terms.replace(DOC, DOC[:-1] + '4'), encoding='utf-8')
    result = validate(tmp_path, [spec_path, terms_path], check_terms=True)
    assert not [d for d in result.diagnostics if d.severity == 'error']
    lines = sorted(d.line for d in result.diagnostics if d.rule_id == RULE and d.path == 'spec.md')
    assert lines == [source.splitlines().index(text) + 1 for text in expected]


def test_continuous_emphasis_and_excluded_boundaries(tmp_path):
    prose = '''These **cat**s are fine.
This payload **blob** is not.
An *unusual* **cat**.
A payload `code`blob and a payload [label](https://example.com)blob.
A payload ![legacy](https://example.com/image)blob.
A payload <br>blob is not a phrase.
Found legacy<br>text.
Left<br/>legacy follows.
Read <code class="sample">legacy</code> or <q>nested <code>legacy</code> legacy</q>.
Read <q>legacy</q> then legacy.
'''
    check_lines(tmp_path, prose, ['This payload **blob** is not.', 'An *unusual* **cat**.',
                                  'Found legacy<br>text.', 'Left<br/>legacy follows.',
                                  'Read <q>legacy</q> then legacy.'])


def test_target_syntax_is_not_prose(tmp_path):
    prose = r'''(legacy)=
### Heading

(legacy)=
Actual legacy wording.
\(legacy)=
'''
    check_lines(tmp_path, prose, ['Actual legacy wording.', r'\(legacy)='])


def test_multiline_exclusions_preserve_later_source_locations(tmp_path):
    prose = '''Before `hidden
legacy` then legacy.
After ``hidden ` legacy
and more`` cat.
A [hidden
legacy](https://example.com
"title") then payload **blob**.
An ![alt
legacy](https://example.com/image) then cat.
Finally legacy again.'''
    check_lines(tmp_path, prose, ['legacy` then legacy.', 'and more`` cat.',
                                  '"title") then payload **blob**.',
                                  'legacy](https://example.com/image) then cat.', 'Finally legacy again.'])
