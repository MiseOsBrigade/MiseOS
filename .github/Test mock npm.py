import tempfile, subprocess, pathlib, shutil, os, json
source=pathlib.Path(__file__).resolve().parent.parent / 'scripts/security/dependencies.py'
for case,mode,expected,patch_expected in [('bootstrap','patch',0,True),('missing','scan',1,False),('clean','scan',0,False),('high','scan',1,False),('bad-json','scan',1,False),('mutate','patch',1,False),('residual','patch',1,True),('install-fail','scan',1,False)]:
 with tempfile.TemporaryDirectory() as td:
  d=pathlib.Path(td); r=d/'repo'; r.mkdir(); output=d/'reports'; b=d/'bin'; b.mkdir()
  for p in [r,r/'examples/aval-collectible-player']:
   p.mkdir(parents=True,exist_ok=True); (p/'package.json').write_text('{}\n')
   if case not in ['bootstrap','missing','mutate','residual']: (p/'package-lock.json').write_text('{}\n')
  (r/'scripts/security').mkdir(parents=True); shutil.copy(source,r/'scripts/security/dependencies.py')
  (r/'.gitignore').write_text('node_modules/\n')
  for cmd in [['git','init','-q'],['git','add','.'],['git','-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','base']]: subprocess.run(cmd,cwd=r,check=True)
  npm=b/'npm'; npm.write_text('''#!/usr/bin/env python3
import os,sys,json,pathlib
case=os.environ['MOCK_CASE']; args=sys.argv[1:]
if args[0]=='install': pathlib.Path('package-lock.json').write_text('{"lockfileVersion":3}\\n')
if args[0]=='ci' and case=='install-fail': sys.exit(1)
if args[:2]==['audit','fix'] and case=='mutate': pathlib.Path('package.json').write_text('{"bad":true}\\n')
if args[0]=='audit':
 if case=='bad-json': print('invalid'); sys.exit(1)
 count=int(case in ['high','residual']); print(json.dumps({'vulnerabilities':{},'metadata':{'vulnerabilities':{'high':count,'critical':0}}})); sys.exit(count)
'''); npm.chmod(0o755)
  env=dict(os.environ,PATH=str(b)+':'+os.environ['PATH'],MOCK_CASE=case)
  result=subprocess.run(['python',str(r/'scripts/security/dependencies.py'),mode,str(output)],cwd=r,env=env,capture_output=True,text=True)
  assert result.returncode==expected,(case,result.stdout,result.stderr)
  assert (output/'dependency-updates.patch').exists()==patch_expected,case
  if patch_expected:
   diff=(output/'dependency-updates.patch').read_text(); assert 'package-lock.json' in diff and 'package.json' not in diff
   subprocess.run(['git','reset','--hard','-q','HEAD'],cwd=r,check=True); subprocess.run(['git','clean','-fdq'],cwd=r,check=True)
   subprocess.run(['git','apply','--check',str(output/'dependency-updates.patch')],cwd=r,check=True)
  print('PASS mocked npm integration:',case)
