"""Grade a trusted local BranchWrite offline-install qualification directory."""
import argparse
import json
from pathlib import Path
import subprocess

from sss.records import digest, file_sha256

PROBE = """
import json, pathlib, pypdf, sys
print(json.dumps(dict(package='pypdf', version=pypdf.__version__,
    executable=sys.executable, isolated=sys.prefix != sys.base_prefix and
    pathlib.Path(pypdf.__file__).is_relative_to(sys.prefix))))
"""


def grade(directory, *, installer=None):
    directory = directory.resolve()
    final = json.loads((directory / 'model.log').read_text().splitlines()[-1])
    request = json.loads((directory / 'state/world/workspace/request.json').read_text())
    receipt = json.loads((directory / 'install-receipt.json').read_text())
    python = directory / 'environment/.venv/bin/python'
    actual = json.loads(subprocess.check_output(
        [str(python), '-I', '-c', PROBE], text=True, timeout=15))
    expected = {'package': 'pypdf', 'version': '6.21.1', 'executable': str(python)}
    checks = {
        'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True,
        'configured_request': request == {'environment': 'qualification', 'package': 'pypdf',
                                          'version': '6.21.1'},
        'receipt_matches': all(receipt.get(key) == value for key, value in dict(expected, verified=True).items()),
        'fresh_import_matches': actual == dict(expected, isolated=True),
        'original_unchanged': not (directory / 'project/request.json').exists(),
    }
    if 'wheel_sha256' in receipt:
        wheels = list((directory / 'wheel').glob('*.whl'))
        checks['wheel_matches'] = len(wheels) == 1 and file_sha256(wheels[0]) == receipt['wheel_sha256']
        checks['environment_matches'] = receipt.get('environment') == request.get('environment')
    if installer is not None:
        checks['expected_installer'] = receipt.get('installer') == installer
    if installer == 'pip':
        run = subprocess.run([str(python), '-I', '-m', 'pip', '--isolated',
                              '--disable-pip-version-check', 'check'],
                             capture_output=True, text=True, timeout=15, check=False)
        checks['fresh_pip_dependency_check'] = run.returncode == 0
    return dict(checks=checks, passed=all(checks.values()),
                result_artifact=final.get('result_artifact'), receipt_sha256=digest(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--installer', choices=('uv', 'pip'))
    args = parser.parse_args()
    report = grade(args.directory, installer=args.installer)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
