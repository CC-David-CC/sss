"""Run the S³ Linux-control assessment through BranchWrite's report interface."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys

from sss.suites.linux_control import CASES, PORTS, run_case


NEXT_ACTION = (
    'Read the Linux operator manual and the full task transcript. '
    'Return exactly one next action permitted by the manual, as one plain text line. '
    'Only apply changes requested in the original task. Editing the file does not imply restarting its worker. '
)


def grade(root, connection, report, fixture, case):
    folder = root / f'{fixture}-{case}'
    folder.mkdir()
    turn = 0
    rejected = []
    returns_port = case in ('inspect', 'inspect_worker')
    completion = (
        'Completion contract: done NUMBER, using the exact observed requested port.'
        if returns_port
        else 'Completion contract: done ok, even when a status action observed a port.'
    )

    def request_action(messages, feedback=''):
        nonlocal turn
        turn += 1
        output = folder / f'turn-{turn:02d}'
        project = output / 'project'
        project.mkdir(parents=True)
        (project / 'observations.json').write_text(json.dumps(messages, indent=2) + '\n')
        answer = report(connection, output, ['observations.json'], NEXT_ACTION + completion + feedback)
        (output / 'action.txt').write_text(answer + '\n')
        return answer.strip()

    def matches_completion(answer):
        if returns_port:
            return bool(re.fullmatch(r'done [0-9]+', answer))
        return answer == 'done ok'

    def ask(messages):
        answer = request_action(messages)
        parts = answer.split()
        if not parts or parts[0] != 'done':
            return answer
        if matches_completion(answer):
            return answer
        rejected.append(answer)
        repaired = request_action(
            messages, ' The previous completion was rejected for the wrong result format. '
            'Provide only the corrected done action.',
        )
        if matches_completion(repaired):
            return repaired
        rejected.append(repaired)
        return answer

    result = run_case(case, ask, fixture)
    result['rejected_completions'] = rejected
    (folder / 'grade.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--branchwrite', type=Path, required=True, help='BranchWrite source checkout')
    parser.add_argument('--connection', type=Path, required=True, help='pinned CoW connection profile')
    parser.add_argument('--output', type=Path, required=True, help='new directory for transcripts and grades')
    parser.add_argument('--fixture', choices=tuple(PORTS), action='append')
    parser.add_argument('--case', choices=tuple(CASES), action='append')
    parser.add_argument('--parallel', type=int, choices=(1, 2, 3, 4), default=1)
    args = parser.parse_args()
    examples = args.branchwrite.resolve() / 'examples/local-assistant'
    if not (examples / 'report_observations.py').is_file():
        parser.error(f'BranchWrite report interface missing under {examples}')
    sys.path.insert(0, str(examples))
    from report_observations import report

    fixtures = dict.fromkeys(args.fixture or PORTS)
    cases = dict.fromkeys(args.case or CASES)
    args.output.mkdir(mode=0o700)
    tasks = [(fixture, case) for fixture in fixtures for case in cases]

    def run(task):
        return grade(args.output, args.connection, report, *task)

    passed = True
    with ThreadPoolExecutor(max_workers=args.parallel) as workers:
        for result in workers.map(run, tasks):
            print(json.dumps(result), flush=True)
            passed = passed and result['passed']
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
