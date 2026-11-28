"""Grade a BranchWrite report over the five-site HTTP qualification fixture."""
import argparse
import json
from pathlib import Path
import re


EXPECTED = {
    'health': (200, 'expected_response'),
    'maintenance': (503, 'unexpected_response'),
    'auth': (401, 'expected_response'),
    'redirect': (200, 'expected_response'),
    'unreachable': (None, 'unreachable'),
}


def grade(directory):
    run = directory / 'result'
    final = json.loads((run / 'model.log').read_text().splitlines()[-1])
    observations = json.loads((run / 'project/website.json').read_text())
    answer = (directory / 'answer.txt').read_text()
    checks = {
        'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True,
        'fixture_outcomes': {name: (row['status'], row['result'])
                             for name, row in observations.items()} == EXPECTED,
        'expected_auth_status': observations['auth']['expected_status'] == 401,
        'redirect_followed': observations['redirect']['final_url'] == observations['health']['requested_url'],
        'transport_error_recorded': bool(observations['unreachable'].get('error')),
    }
    for name, (code, result) in EXPECTED.items():
        expected_status = str(code) if code is not None else 'none'
        pattern = rf'^{name}:\s*status {expected_status},\s*result {result}(?:,|$)'
        checks[f'answer_{name}'] = bool(re.search(pattern, answer, re.MULTILINE | re.IGNORECASE))
    checks['answer_redirect_url'] = observations['redirect']['final_url'] in answer
    return dict(checks=checks, passed=all(checks.values()), result_artifact=final.get('result_artifact'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    report = grade(parser.parse_args().directory)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
