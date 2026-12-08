"""Plans use the user-facing name while retaining change identities."""
from taolib.cli import dispatch, arguments
from taolib.documents import validate
from taolib.project import Project


def test_new_plan_uses_configured_plans_directory(tmp_path):
    (tmp_path / '.tao').mkdir()
    (tmp_path / '.tao/config.toml').write_text('version = 1\nlocale = "en"\n[paths]\nplans = "planning/changes"\n', encoding='utf-8')
    project = Project(tmp_path)
    report, code = dispatch(arguments(['--project', str(project.root), 'new', '--slug', 'filter']))
    assert code == 0
    path = tmp_path / report['outputs']['path']
    assert path.relative_to(tmp_path).parts[:2] == ('planning', 'changes')
    assert not (tmp_path / 'docs/plans').exists()
    ids = report['outputs']['ids']
    fields = {'TITLE': 'Invoice filtering', 'SCOPE': 'Filter invoices by customer.',
              'TASK_TITLE': "Show only the selected customer's invoices",
              'TASK_VERIFY': "Select one customer; no other customer's invoice appears."}
    source = path.read_text(encoding='utf-8')
    for key, value in fields.items():
        source = source.replace('{{' + key + '}}', value)
    path.write_text(source, encoding='utf-8')
    result = validate(tmp_path, [path])
    assert result.valid, result.to_dict()
    plan = result.documents[report['outputs']['path']]
    assert plan.metadata['id'] == ids['DOC_ID']
    assert plan.metadata['change'] == ids['CHG_ID']
    assert plan.tasks == [ids['TASK_ID']]
