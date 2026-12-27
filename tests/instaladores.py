#!/usr/bin/env python3
import json, os, pathlib, sqlite3, subprocess, sys, tempfile, zipfile
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
 home=pathlib.Path(d)/'home'; home.mkdir()
 fixture=pathlib.Path(d)/'free.zip'
 with zipfile.ZipFile(fixture,'w') as z:
  for name in ('radar-de-mercado','primeiros-passos'):
   for f in (root/'skills'/name).rglob('*'):
    if f.is_file(): z.write(f,'skills/'+name+'/'+f.relative_to(root/'skills'/name).as_posix())
 env=dict(os.environ,HOME=str(home),USERPROFILE=str(home),APPDATA=str(home/'AppData/Roaming'),BRITTO_TESTE='1',BRITTO_FIXTURE_ZIP=str(fixture))
 p=subprocess.run([sys.executable,str(root/'lib/instalador-portatil.py')],input='2\n\n',text=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 print(p.stdout)
 assert p.returncode == 0
 out=home/'Downloads/time-britto-openbot.zip'
 with zipfile.ZipFile(out) as z:
  manifest=json.loads(z.read('openbot-import.json'))
  assert manifest['format']=='openbot-agent-import' and manifest['version']==1
  assert any(a['key']=='radar' for a in manifest['agents'])
 print('Fluxo gratuito e ZIP do time: OK')
 # Quem já tem o agente não ganha outro, no Linux, no Mac e no Windows.
 banco=home/{'darwin':'Library/Application Support','win32':'AppData/Roaming'}.get(sys.platform,'.config')/'OpenBot/openbot.db'
 banco.parent.mkdir(parents=True); pasta=home/'radar'; pasta.mkdir()
 b=sqlite3.connect(str(banco)); b.execute('create table projection_agents (agent_json text)')
 b.execute('insert into projection_agents values (?)',(json.dumps({'name':'Radar','workspacePath':str(pasta)}),)); b.commit(); b.close()
 p=subprocess.run([sys.executable,str(root/'lib/instalador-portatil.py')],input='2\n\n',text=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert p.returncode==0 and not out.exists(),p.stdout
 assert 'nada para importar' in p.stdout and 'Radar: "Instale em você as skills' in p.stdout,p.stdout
 print('Reinstalar não repete agente: OK')
# Ativação com servidor local: exercita o contrato /v1/pacote e o ZIP pago.
import http.server, threading
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  assert self.path=='/v1/pacote' and data['chave']=='BRITTO-'+'A'*20 and len(data['maquina'])==64
  self.send_response(200); self.end_headers(); self.wfile.write(self.server.package)
with tempfile.TemporaryDirectory() as d:
 home=pathlib.Path(d)/'home'; home.mkdir(); fixture=pathlib.Path(d)/'skills.zip'
 with zipfile.ZipFile(fixture,'w') as z:
  for name in ('radar-de-mercado','primeiros-passos'):
   for f in (root/'skills'/name).rglob('*'):
    if f.is_file(): z.write(f,'skills/'+name+'/'+f.relative_to(root/'skills'/name).as_posix())
 try: srv=http.server.HTTPServer(('127.0.0.1',0),Handler)
 except PermissionError:
  print('Ativação simulada: NÃO TESTADA (sandbox impede abertura de socket)'); sys.exit(0)
 srv.package=fixture.read_bytes()
 thread=threading.Thread(target=srv.serve_forever,daemon=True); thread.start()
 env=dict(os.environ,HOME=str(home),USERPROFILE=str(home),APPDATA=str(home/'AppData/Roaming'),BRITTO_TESTE='1',BRITTO_FIXTURE_ZIP=str(fixture),BRITTO_LICENCA='http://127.0.0.1:'+str(srv.server_port))
 try:
  p=subprocess.run([sys.executable,str(root/'lib/instalador-portatil.py')],input='1\nBRITTO-'+'A'*20+'\n\n',text=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
  assert p.returncode==0,p.stdout
  assert 'Skills pagas instaladas' in p.stdout
  print('Ativação simulada /v1/pacote: OK')
 finally: srv.shutdown(); srv.server_close()
