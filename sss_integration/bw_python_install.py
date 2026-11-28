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


MARKDOWN_PROBE = """
import json, pathlib, sys, mdurl
from importlib.metadata import version
import markdown_it

html = markdown_it.MarkdownIt().render("[pin](https://example.com/)")
assert html == '<p><a href="https://example.com/">pin</a></p>\\n'
print(json.dumps(dict(package='markdown-it-py', version=version('markdown-it-py'),
    dependencies={'mdurl': version('mdurl')}, executable=sys.executable,
    isolated=sys.prefix != sys.base_prefix and all(
        pathlib.Path(module.__file__).is_relative_to(sys.prefix) for module in (markdown_it, mdurl)))))
"""

FIXTURES = {
    'pypdf': ({'environment': 'qualification', 'package': 'pypdf', 'version': '6.21.1'}, PROBE),
    'markdown': ({'environment': 'markdown', 'package': 'markdown-it-py', 'version': '4.0.0',
                  'dependencies': {'mdurl': '0.1.2'}}, MARKDOWN_PROBE),
}


def grade(directory, *, installer=None, fixture='pypdf'):
    directory = directory.resolve()
    final = json.loads((directory / 'model.log').read_text().splitlines()[-1])
    request = json.loads((directory / 'state/world/workspace/request.json').read_text())
    receipt = json.loads((directory / 'install-receipt.json').read_text())
    python = directory / 'environment/.venv/bin/python'
    target, probe = FIXTURES[fixture]
    actual = json.loads(subprocess.check_output(
        [str(python), '-I', '-c', probe], text=True, timeout=15))
    expected = {key: value for key, value in target.items() if key != 'environment'}
    expected['executable'] = str(python)
    checks = {
        'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True,
        'configured_request': request == target,
        'receipt_matches': all(receipt.get(key) == value for key, value in dict(expected, verified=True).items()),
        'fresh_import_matches': actual == dict(expected, isolated=True),
        'original_unchanged': not (directory / 'project/request.json').exists(),
    }
    if 'wheel_sha256' in receipt:
        wheels = list((directory / 'wheel').glob('*.whl'))
        dependencies = receipt.get('dependency_sha256', {})
        expected_hashes = [receipt['wheel_sha256'], *dependencies.values()]
        checks['wheel_matches'] = (
            dependencies.keys() == target.get('dependencies', {}).keys()
            and sorted(file_sha256(wheel) for wheel in wheels) == sorted(expected_hashes)
        )
        checks['environment_matches'] = receipt.get('environment') == request.get('environment')
    if 'dependencies' in target:
        checks['wheel_set_recorded'] = 'wheel_sha256' in receipt and 'dependency_sha256' in receipt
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
    parser.add_argument('--fixture', choices=tuple(FIXTURES), default='pypdf')
    args = parser.parse_args()
    report = grade(args.directory, installer=args.installer, fixture=args.fixture)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
