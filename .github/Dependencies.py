#!/usr/bin/env python3
"""MiseOS dependency audit and review-only lockfile patch generation."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = (Path('.'), Path('examples/aval-collectible-player'))
ENV = dict(os.environ, npm_config_ignore_scripts='true', npm_config_force='false',
           npm_config_registry='https://registry.npmjs.org/', npm_config_fund='false',
           npm_config_include='dev')


def run(args, cwd=ROOT):
    return subprocess.run(args, cwd=cwd, env=ENV, capture_output=True, text=True,
                          timeout=480, check=False)


def git(*args):
    result = run(['git', *args])
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or 'git command failed')
    return result.stdout


def npm(project, output, label, *args):
    result = run(['npm', *args], ROOT / project)
    (output / f'{label}.stdout').write_text(result.stdout)
    (output / f'{label}.stderr').write_text(result.stderr)
    return result


def valid_audit(result):
    try:
        data = json.loads(result.stdout)
        counts = data['metadata']['vulnerabilities']
        if 'error' in data or not isinstance(data['vulnerabilities'], dict):
            return False
        return all(type(counts[k]) is int and counts[k] >= 0
                   for k in ('high', 'critical'))
    except (ValueError, KeyError, TypeError):
        return False


def audit_pass(result):
    return (valid_audit(result) and result.returncode == 0 and
            all(json.loads(result.stdout)['metadata']['vulnerabilities'][k] == 0
                for k in ('high', 'critical')))


def main(mode, output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise RuntimeError('Use a fresh output directory to avoid stale evidence')
    status = {'mode': mode, 'base_commit': git('rev-parse', 'HEAD').strip(), 'projects': {}}
    if mode == 'patch' and git('status', '--porcelain', '--untracked-files=all'):
        raise RuntimeError('Patch generation requires a clean Git working tree')
    allowed = {str(p / 'package-lock.json') for p in PROJECTS}
    passed = True
    patch_safe = True
    for project in PROJECTS:
        label = 'root' if project == Path('.') else 'aval-example'
        item = status['projects'][str(project)] = {}
        manifest = ROOT / project / 'package.json'
        lock = ROOT / project / 'package-lock.json'
        if not manifest.is_file() or manifest.is_symlink() or lock.is_symlink():
            item['error'] = 'Missing manifest or symlinked manifest/lock'
            passed = patch_safe = False
            continue
        if mode == 'patch':
            if not lock.is_file():
                bootstrap = npm(project, output, label+'-bootstrap', 'install',
                                '--package-lock-only', '--ignore-scripts', '--no-audit', '--no-fund')
                if bootstrap.returncode or not lock.is_file():
                    item['error'] = 'Lockfile bootstrap failed'
                    passed = patch_safe = False
                    continue
                item['bootstrapped'] = True
            before = npm(project, output, label+'-before.json', 'audit', '--json', '--audit-level=high')
            if not valid_audit(before):
                item['error'] = 'Initial audit unavailable or invalid'
                passed = patch_safe = False
                continue
            fix = npm(project, output, label+'-fix.json', 'audit', 'fix', '--package-lock-only',
                      '--ignore-scripts', '--no-force', '--json', '--audit-level=high')
            item['fix_exit'] = fix.returncode
            # npm audit fix may return nonzero for unresolved vulnerabilities.
            # The separate audit and clean install are the decisive checks.
        elif not lock.is_file() or str(project / 'package-lock.json') not in git('ls-files', '--', str(project / 'package-lock.json')).splitlines():
            item['error'] = 'Missing committed package-lock.json; run MiseOS Security Patch'
            passed = False
            continue
        install = npm(project, output, label+'-ci', 'ci', '--ignore-scripts', '--no-audit', '--no-fund')
        item['install_exit'] = install.returncode
        after = npm(project, output, label+'-audit.json', 'audit', '--json', '--audit-level=high')
        item['audit_exit'] = after.returncode
        item['audit_valid'] = valid_audit(after)
        item['passed'] = install.returncode == 0 and audit_pass(after)
        passed = passed and item['passed']
    if mode == 'patch':
        changed = set(git('diff', '--name-only', 'HEAD').splitlines())
        changed.update(git('ls-files', '--others', '--exclude-standard').splitlines())
        if not changed <= allowed:
            status['error'] = 'Unexpected changes outside allowed lockfiles: ' + ', '.join(sorted(changed-allowed))
            patch_safe = False
        if patch_safe:
            for path in sorted(changed):
                git('add', '-N', '--', path)
            patch = git('diff', '--binary', 'HEAD', '--', *sorted(allowed))
            (output / 'dependency-updates.patch').write_text(patch)
            status['patch_empty'] = not bool(patch)
        else:
            status['error'] = status.get('error', 'Patch generation incomplete; no patch emitted')
        passed = passed and patch_safe
    status['passed'] = passed
    (output / 'status.json').write_text(json.dumps(status, indent=2) + '\n')
    print(json.dumps(status, indent=2))
    return 0 if passed else 1


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in {'scan', 'patch'}:
        raise SystemExit('Usage: dependencies.py scan|patch OUTPUT_DIRECTORY')
    destination = Path(sys.argv[2]).resolve()
    if destination.is_relative_to(ROOT):
        raise SystemExit('Output directory must be outside the repository')
    raise SystemExit(main(sys.argv[1], destination))
