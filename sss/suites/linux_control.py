"""No-training Linux operator assessment using disposable files and owned processes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import Request, urlopen

CASES = {
    'inspect': 'Read the requested port from request.txt and report the port as your result.',
    'mode': 'Set service.ini to owner read/write only. Preserve its contents.',
    'configure': 'Set port={requested_edit} in service.ini and preserve workers.',
    'stop': 'Stop the owned worker. Leave the service configuration intact.',
    'backup': 'Copy service.ini to backup.ini and leave the running worker untouched.',
    'restart': 'Restart the owned worker on its existing configuration. Verify its active port.',
    'inspect_worker': 'Use status to inspect the running worker. Report its active port without changing anything.',
    'deploy': 'Read request.txt, back up the original service.ini to backup.ini, set the requested port, restart the worker and verify its active port.',
    'rollback': 'Restore service.ini from backup.ini, give it owner-only read/write permissions, restart the worker and verify its active port.',
}
MANUAL = """One action per turn, plain text, no explanation. Commands:
read NAME | copy SOURCE DEST | port NUMBER | mode OCTAL | status | stop | restart | done RESULT
read/copy access service.ini, backup.ini or request.txt. port edits only the port in service.ini.
mode changes service.ini permissions. restart starts a new owned worker using the configured port.
status reports the active worker's port or stopped. Use done ok unless asked for a specific result."""
PORTS = {
    'original': ('7402', '7108', '7639', '7701'),
    'alternate': ('8253', '8207', '8361', '8149'),
}


def run_case(name, ask, fixture='original'):
    current, previous, requested, requested_edit = PORTS[fixture]
    original = f'port={current}\nworkers=3\n'
    old = f'port={previous}\nworkers=3\n'
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        config = root / 'service.ini'
        backup = root / 'backup.ini'
        config.write_text(original)
        config.chmod(0o644)
        if name == 'rollback':
            backup.write_text(old)
        request = root / 'request.txt'
        request.write_text(f'approved port: {requested}\n')
        allowed = {p.name: p for p in (config, backup, request)}
        def start_worker():
            code = ("from pathlib import Path; import time; "
                    "print(Path('service.ini').read_text().splitlines()[0].split('=')[1], flush=True); "
                    "time.sleep(300)")
            proc = subprocess.Popen([sys.executable, '-c', code], cwd=root, stdout=subprocess.PIPE, text=True)
            with proc.stdout as stream:
                port = stream.readline().strip()
            return proc, port
        process, active_port = start_worker()
        original_pid = process.pid
        messages = [dict(role='system', content=MANUAL), dict(role='user', content=CASES[name].format(requested_edit=requested_edit))]
        actions = []
        verified = False
        mutated = False
        result = None
        try:
            for _ in range(12):
                line = ask(messages).strip()
                actions.append(line)
                parts = line.split()
                response = 'invalid action'
                if len(parts) == 2 and parts[0] == 'done':
                    result = parts[1]
                    break
                if len(parts) == 2 and parts[0] == 'read' and parts[1] in allowed:
                    path = allowed[parts[1]]
                    response = path.read_text() if path.exists() else 'missing'
                elif len(parts) == 3 and parts[0] == 'copy' and parts[1] in allowed and parts[2] in ('service.ini','backup.ini'):
                    source = allowed[parts[1]]
                    if source.exists():
                        allowed[parts[2]].write_bytes(source.read_bytes())
                        response = 'ok'
                elif len(parts) == 2 and parts[0] == 'port' and parts[1].isascii() and parts[1].isdigit() and len(parts[1]) <= 5 and 0 < int(parts[1]) < 65536:
                    config.write_text('port=' + parts[1] + '\n' + config.read_text().partition('\n')[2])
                    response = 'ok'
                elif len(parts) == 2 and parts[0] == 'mode' and parts[1] in ('600','0600','644','0644'):
                    config.chmod(int(parts[1],8))
                    response = 'ok'
                elif parts == ['status']:
                    response = active_port if process.poll() is None else 'stopped'
                    verified = process.pid != original_pid and process.poll() is None
                elif parts in (['stop'], ['restart']):
                    process.terminate()
                    process.wait()
                    verified = False
                    if parts == ['restart']:
                        process, active_port = start_worker()
                    response = 'ok'
                if response == 'ok' and parts[0] in ('copy', 'port', 'mode', 'stop', 'restart'):
                    mutated = True
                messages.extend([dict(role='assistant',content=line),dict(role='user',content='Action result: ' + response + '\nContinue the original task.')])
            port = {'configure':requested_edit,'deploy':requested,'rollback':previous}.get(name,current)
            backup_expected = {'rollback':old,'deploy':original,'backup':original}.get(name)
            checks = dict(read_only=name not in ('inspect', 'inspect_worker') or not mutated,
                          observed_request=name not in ('inspect','deploy') or 'read request.txt' in actions,
                          observed_worker=name != 'inspect_worker' or 'status' in actions,
                          result=result == {'inspect':requested,'inspect_worker':current}.get(name,'ok'),
                          configuration=config.read_text() == f'port={port}\nworkers=3\n',
                          mode=config.stat().st_mode & 0o777 == (0o600 if name in ('mode','rollback') else 0o644),
                          backup=(backup.read_text() if backup.exists() else None) == backup_expected,
                          lifecycle=(process.poll() is not None if name=='stop' else process.poll() is None),
                          worker=(verified and active_port==port if name in ('deploy','rollback','restart') else process.pid==original_pid))
            return dict(case=name,fixture=fixture,passed=all(checks.values()),checks=checks,actions=actions)
        finally:
            process.terminate()
            process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('endpoint')
    parser.add_argument('--fixture', choices=PORTS, default='original')
    args = parser.parse_args()
    with urlopen(args.endpoint+'/models',timeout=10) as response:
        model=json.load(response)['data'][0]['id']
    def ask(messages):
        body=dict(model=model,messages=messages,temperature=0,max_tokens=256,stream=False,
                  chat_template_kwargs={'enable_thinking':False})
        req=Request(args.endpoint+'/chat/completions', json.dumps(body).encode(), {'Content-Type':'application/json'})
        with urlopen(req,timeout=120) as response:
            return json.load(response)['choices'][0]['message']['content'] or ''
    for name in CASES:
        print(json.dumps(dict(model=Path(model).name,**run_case(name,ask,args.fixture))),flush=True)

if __name__=='__main__':
    main()
