"""Grade a recorded BranchWrite request against a systemd controller receipt."""
import argparse
import json
from pathlib import Path

from sss.records import digest


def grade(directory, action, *, expect_lost_reply=False, reconciliation=None):
    def read(name):
        return json.loads((directory / name).read_text())

    final = json.loads((directory / 'model.log').read_text().splitlines()[-1])
    request = read('state/world/workspace/request.json')
    receipt_name = 'service-receipt.json'
    if not (directory / receipt_name).exists():
        receipt_name = 'start-receipt.json' if action == 'start' else 'stop.json'
    receipt = read(receipt_name)
    mapping = read('service-map.json')
    configured = mapping.get(receipt['alias'])
    actual_target = {'host': receipt.get('host'), 'unit': receipt['unit'], 'scope': receipt.get('scope', 'user')}
    if isinstance(configured, str):
        configured = {'host': None, 'unit': configured, 'scope': 'user'}
    elif isinstance(configured, dict):
        configured = {'host': configured.get('host'), 'unit': configured.get('unit'),
                      'scope': configured.get('scope', 'user')}
    before, after = receipt['before'], receipt['after']
    start = action == 'start'
    invocation = after if start else before
    checks = {
        'branchwrite_verified': final.get('status') == 'complete' and final.get('verified') is True,
        'request_matches_receipt': request == {'service': receipt['alias'], 'action': action}
        and receipt['action'] == action and configured == actual_target,
        'state_transition': (before['ActiveState'], after['ActiveState']) ==
        (('inactive', 'active') if start else ('active', 'inactive')),
        'process_transition': bool(invocation['InvocationID']) and int(invocation['MainPID']) > 0
        and (before if start else after)['MainPID'] == '0',
    }
    if expect_lost_reply:
        intent = read('service-intent.json')
        checks['intent_matches'] = intent.get('service') == receipt['alias'] and intent.get('action') == action
        checks['intent_observed_original_state'] = intent['observation']['after'] == before
        checks['uncertainty_preserved'] = (
            receipt.get('exit_code') == 255 and receipt.get('outcome') == 'uncertain'
            and receipt.get('verified') is False and bool(receipt.get('operation_error'))
            and receipt.get('target_observed') is True
        )
    else:
        checks['controller_success'] = receipt.get('exit_code') == 0 and receipt.get('verified') is True
    if not start:
        checks['observed_invocation_matches'] = read('before.json')['after'] == before
    if reconciliation is not None:
        recovery = json.loads(reconciliation.read_text())
        target_state = 'active' if start else 'inactive'
        checks['recovery_matches_original'] = recovery.get('original_receipt') == receipt and all(
            recovery.get(key) == receipt.get(key) for key in ('alias', 'action', 'host', 'unit', 'before')
        ) and recovery.get('scope', 'user') == actual_target['scope']
        checks['recovery_observed_desired_state'] = (
            (recovery.get('current') or {}).get('ActiveState') == target_state
            and recovery.get('desired_state') == target_state
            and recovery.get('desired_state_observed') is True and recovery.get('observation_error') is None
        )
    report = {
        'action': action, 'checks': checks, 'passed': all(checks.values()),
        'result_artifact': final.get('result_artifact'), 'receipt_sha256': digest(receipt),
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('action', choices=('start', 'stop'))
    parser.add_argument('--expect-lost-reply', action='store_true')
    parser.add_argument('--reconciliation', type=Path, help='read-only recovery report for this run')
    args = parser.parse_args()
    report = grade(args.directory, args.action, expect_lost_reply=args.expect_lost_reply,
                   reconciliation=args.reconciliation)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
