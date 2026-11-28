"""Grade saved BranchWrite overview and partial-host qualification runs."""
import argparse
import json
from pathlib import Path
import re


def grade(directory, fixture):
    run = directory / 'result'
    project = run / 'project'
    final = json.loads((run / 'model.log').read_text().splitlines()[-1])
    answer = (directory / 'answer.txt').read_text()
    gpu = re.search(r'^0, ([^,]+), (\d+ MiB)$',
                    (project / 'llm-60.txt').read_text(), re.MULTILINE)
    if gpu is None:
        raise ValueError('Missing GPU observation for llm-60 fixture')
    checks = {'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True}
    if fixture == 'overview':
        service = json.loads((project / 'service.json').read_text())
        website = json.loads((project / 'website.json').read_text())['maintenance']
        state = service['after']['ActiveState']
        checks.update(
            gpu_model=gpu[1] in answer,
            gpu_vram=gpu[2] in answer,
            service_state=service['unit'] in answer and bool(re.search(
                rf'\bActiveState:\s*{re.escape(state)}\b', answer, re.IGNORECASE)),
            fixture_http_failure=website['status'] == 503 and website['result'] == 'unexpected_response',
            answer_http_status=bool(re.search(r'\bHTTP status:\s*503\b', answer, re.IGNORECASE)),
            states_causal_limit=bool(re.search(
                r'\bevidence (?:does not|cannot) establish why\b', answer, re.IGNORECASE)),
        )
    else:
        failure = (project / 'fixture-unreachable.txt').read_text().splitlines()[-1]
        by_host = dict(line.split(':', 1) for line in answer.splitlines() if ':' in line)
        missing = by_host.get('fixture-unreachable', '')
        checks.update(
            reachable_vram=by_host.get('llm-60', '').strip() == gpu[2],
            fixture_ssh_failure=failure.startswith('Hardware observation unavailable:'),
            missing_reported='no observation' in missing.lower(),
            failure_reason=failure in missing,
            no_vram_guessed=not re.search(r'\b\d+\s*(?:MiB|GiB|MB|GB)\b', missing, re.IGNORECASE),
        )
    return dict(checks=checks, passed=all(checks.values()), result_artifact=final.get('result_artifact'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('fixture', choices=('overview', 'partial-hosts'))
    args = parser.parse_args()
    report = grade(args.directory, args.fixture)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
