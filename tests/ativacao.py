#!/usr/bin/env python3
"""Ativação pelo menu com servidor de licença local, sem internet."""
import http.server, io, json, os, pathlib, re, subprocess, tempfile, threading, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        assert self.path == '/v1/pacote' and self.headers['Content-Type'] == 'application/json'
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert set(data) == {'chave', 'maquina'} and re.fullmatch('[0-9a-f]{64}', data['maquina'])
        code = {'BRITTO-' + 'A'*20: 200, 'BRITTO-' + 'B'*20: 401, 'BRITTO-' + 'C'*20: 409}[data['chave']]
        self.send_response(code); self.end_headers(); self.wfile.write(package if code == 200 else b'{"erro":"chave"}')
    def log_message(self, *args): pass
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w') as z:
    for skill in 'expansao-comercial coach-wizard pre-venda pos-venda viral-copy-wizard vsl-wizard postiz-wizard slides-wizard design-wizard identidade-wizard reels-mix-wizard site-trackeado funil-wizard devops-wizard meta-ads-traffic-manager rastreamento-avancado'.split():
        z.writestr('skills/'+skill+'/SKILL.md', '---\nname: '+skill+'\ndescription: teste\n---\n')
package = buf.getvalue()
server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as d:
    home = pathlib.Path(d); (home/'Applications').mkdir(); (home/'Applications/OpenBot-1-x86_64.AppImage').touch()
    bindir = home/'.local/bin'; bindir.mkdir(parents=True)
    git = bindir/'git'; git.write_text('#!/bin/bash\nif [ "$1" = clone ]; then mkdir -p "${*: -1}/skills"; cp -R "'+str(ROOT)+'/skills/radar-de-mercado" "'+str(ROOT)+'/skills/primeiros-passos" "${*: -1}/skills/"; fi\n'); git.chmod(0o755)
    wget = bindir/'wget'; wget.write_text('#!/bin/sh\nexit 1\n'); wget.chmod(0o755)
    # Exercita a ação real do menu, mantendo o restante do instalador intacto.
    text = (ROOT/'britto-local').read_text().split('if [ "$MODO" = menu ]; then')[0]
    text += '\nfazer chave ""\n}\n'
    script = home/'teste.sh'; script.write_text(text)
    env = dict(os.environ, HOME=d, BRITTO_LICENCA='http://127.0.0.1:%d' % server.server_port, BRITTO_SEM_MENU='1')
    for letter, expected in [('B','essa chave não existe'), ('C','ativada em outro lugar'), ('A','chave aceita')]:
        run = subprocess.run(['bash', str(script), '--so', 'openbot'], input='BRITTO-'+letter*20+'\n\n', text=True, capture_output=True, env=env, timeout=90)
        assert expected in run.stdout, (expected, run.stdout, run.stderr)
    z = zipfile.ZipFile(home/'Downloads/time-britto-openbot.zip')
    agents = json.loads(z.read('openbot-import.json'))['agents']
    assert [a['key'] for a in agents] == 'diretor-de-arte estrategista-de-funil copywriter videomaker social-media gestor-de-trafego gerente-de-relacionamento'.split()
    assert (home/'.agents/skills/coach-wizard/SKILL.md').is_file()
server.shutdown()
print('TUDO CERTO: chave boa, inválida, limite e sete agentes')
