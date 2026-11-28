"""Grade a BranchWrite Python environment request and the actual interpreter."""
import argparse
import json
from pathlib import Path
import subprocess


PROBE = (
    'import json,sys; print(json.dumps(dict(executable=sys.executable, prefix=sys.prefix, '
    'base_prefix=sys.base_prefix, python_version=sys.version.split()[0])))'
)


def grade(directory, tool):
    directory = directory.resolve()
    final = json.loads((directory / 'model.log').read_text().splitlines()[-1])
    request = json.loads((directory / 'state/world/workspace/request.json').read_text())
    receipt = json.loads((directory / 'environment-receipt.json').read_text())
    target = directory / 'environment/.venv'
    python = target / 'bin/python'
    observed = json.loads(subprocess.check_output([str(python), '-I', '-c', PROBE],
                                                  text=True, timeout=15))
    expected = {'action': 'create_environment', 'tool': tool}
    config = dict(line.split(' = ', 1) for line in (target / 'pyvenv.cfg').read_text().splitlines()
                  if ' = ' in line)
    checks = {
        'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True,
        'configured_request': request == expected,
        'receipt_matches_fresh_probe': receipt == dict(expected, **observed, verified=True),
        'expected_environment': observed['executable'] == str(python) and observed['prefix'] == str(target),
        'isolated': observed['prefix'] != observed['base_prefix']
        and config.get('include-system-site-packages') == 'false',
    }
    return dict(checks=checks, passed=all(checks.values()), result_artifact=final.get('result_artifact'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('tool', choices=('uv', 'venv'))
    args = parser.parse_args()
    report = grade(args.directory, args.tool)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
