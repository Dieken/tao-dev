"""Materialize one behavior case without launching a client or model."""
import argparse
import json
from pathlib import Path


CASES = Path(__file__).resolve().with_name('cases.json')
CHECKOUT = CASES.parents[3]


def main():
    cases = json.loads(CASES.read_text(encoding='utf-8'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=tuple(cases))
    parser.add_argument('project', type=Path, help='new test project directory')
    args = parser.parse_args()
    project = args.project.resolve()
    if project.is_relative_to(CHECKOUT):
        parser.error('project directory must be outside the source checkout')
    if args.project.is_symlink():
        parser.error('project directory must not exist')
    try:
        project.mkdir(parents=True)
    except FileExistsError:
        parser.error('project directory must not exist')
    case = cases[args.case]
    for relative, content in case['files'].items():
        path = project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    print(case['prompt'])


if __name__ == '__main__':
    main()
