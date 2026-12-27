import json,os,shlex,subprocess
from pathlib import Path
root=Path.cwd()
os.chdir(os.environ['LC_BUILD'])
for r in json.load(open('compile_commands.json')):
 if r['file'].endswith('/main.cc'):
  args=shlex.split(r['command']);break
obj=str(root/'worker.o')
subprocess.run(args[:args.index('-MD')]+['-o',obj,'-c',str(root/'worker.cc')],check=True)
cmd=subprocess.check_output(['ninja','-t','commands','lc0'],text=True).strip().splitlines()[-1]
args=shlex.split(cmd)
assert 'lc0.p/src_main.cc.o' in args and args[args.index('-o')+1]=='lc0'
args[args.index('lc0.p/src_main.cc.o')]=obj
args[args.index('-o')+1]=str(root/'policy')
subprocess.run(args,check=True)
