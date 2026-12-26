#!/usr/bin/env python3
"""Instala skills e prepara a importação, sem depender de pacotes Python externos."""
import getpass, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.request, zipfile

HOME = pathlib.Path.home()
RAW = 'https://raw.githubusercontent.com/sistemabritto/crm-wizard/' + os.getenv('BRITTO_REF', 'main')
DEST = HOME / '.agents/skills'
TEST = os.getenv('BRITTO_TESTE') == '1'
# Onde o OpenBot guarda os agentes em cada sistema: é por aqui que o time não sai repetido.
OPENBOT = {'darwin': HOME / 'Library/Application Support', 'win32': pathlib.Path(os.getenv('APPDATA') or HOME / 'AppData/Roaming')}.get(sys.platform, HOME / '.config') / 'OpenBot/openbot.db'

def fetch(url, data=None, headers=None):
    if not (url.startswith('https://') or (TEST and url.startswith('http://127.0.0.1:'))):
        raise ValueError('endereço inseguro')
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        result = r.read(52428801)
    if len(result) > 52428800: raise ValueError('resposta grande demais')
    return result

def perguntar(texto):
    # Sem teclado (entrada fechada), vale a resposta padrão.
    try: return input(texto)
    except EOFError: print(); return ''

def ler_segredo(texto):
    # Uso real: sem eco. Só no teste automático, com entrada por pipe, lê a linha normal
    # (no Windows o getpass lê o console e ignoraria o pipe).
    if TEST and not sys.stdin.isatty(): return perguntar(texto)
    return getpass.getpass(texto)

def id_computador():
    # Mesma conta do britto-local: sha256(conteúdo do machine-id + "britto\n"), para o
    # mesmo computador não gastar duas vagas. Mac usa o IOPlatformUUID e Windows o MachineGuid,
    # que não mudam com a rede. O servidor recebe só o resumo.
    base = None
    if sys.platform == 'darwin':
        out = subprocess.run(['ioreg','-rd1','-c','IOPlatformExpertDevice'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True).stdout
        m = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', out)
        if m: base = m.group(1) + '\n'
    elif os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Cryptography', 0, winreg.KEY_READ | getattr(winreg,'KEY_WOW64_64KEY',0)) as k:
                base = str(winreg.QueryValueEx(k, 'MachineGuid')[0]) + '\n'
        except OSError: base = None
    else:
        try: base = pathlib.Path('/etc/machine-id').read_text()
        except OSError: base = None
    if not base:
        import socket; base = socket.gethostname() + '\n'
    return hashlib.sha256((base + 'britto\n').encode()).hexdigest()

ERROS_PACOTE = {
    400: 'não foi possível identificar este computador.',
    401: 'chave não encontrada. Confira se copiou a chave inteira do e-mail da compra.',
    402: 'sua chave é de uma edição anterior. Faça a atualização em sistemabritto.com.br e rode de novo.',
    403: 'esta chave está bloqueada. Fale com o suporte.',
    409: 'esta chave já está em uso no número máximo de computadores. Fale com o suporte para liberar uma vaga.',
    429: 'muitas tentativas seguidas. Espere alguns minutos e rode de novo.',
}

def install_zip(blob, paid=False):
    import io, stat
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        entries = z.infolist()
        if len(entries)>2000 or sum(i.file_size for i in entries)>200*1024*1024: raise ValueError('pacote grande demais')
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            for i in entries:
                parts = pathlib.PurePosixPath(i.filename).parts
                if not parts or '\\' in i.filename or i.filename.startswith('/') or '..' in parts or stat.S_ISLNK(i.external_attr >> 16): raise ValueError('arquivo inseguro no pacote')
                # Arquivo público GitHub contém uma pasta inicial; pacote pago usa skills/.
                if 'skills' not in parts: continue
                n = parts.index('skills'); rel = parts[n+1:]
                if len(rel)<2 or (not paid and rel[0] not in ('radar-de-mercado','primeiros-passos')): continue
                target = root.joinpath(*rel)
                if i.is_dir(): target.mkdir(parents=True, exist_ok=True); continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(i))
                if i.external_attr >> 16 & 0o111: target.chmod(0o755)
            DEST.mkdir(parents=True, exist_ok=True)
            for skill in root.iterdir():
                if not (skill/'SKILL.md').is_file() or skill.name == 'financeiro-juridico-wizard': continue
                target=DEST/skill.name
                if target.exists():
                    backup=HOME/'.agents/skills-antes-britto'; backup.mkdir(parents=True,exist_ok=True)
                    if (backup/skill.name).exists(): shutil.move(str(backup/skill.name),str(backup/(skill.name+'-'+next(tempfile._get_candidate_names()))))
                    shutil.move(str(target),str(backup/skill.name))
                shutil.copytree(skill,target)

def main():
    if TEST and os.getenv('BRITTO_FIXTURE_ZIP'):
        public = pathlib.Path(os.environ['BRITTO_FIXTURE_ZIP']).read_bytes()
    else:
        public = fetch('https://github.com/sistemabritto/crm-wizard/archive/refs/heads/'+os.getenv('BRITTO_REF','main')+'.zip')
    install_zip(public)
    print('1) Já comprei: ativar   2) Continuar com skills grátis')
    choice=perguntar('Escolha [2]: ').strip()
    if choice == '1':
        key=ler_segredo('Chave da compra (não aparece): ')
        key=re.sub('[^A-Z0-9]','',key.upper())
        if not re.fullmatch(r'BRITTO[A-Z2-7]{20}',key): raise ValueError('chave de compra inválida')
        key='BRITTO-'+key[6:]
        machine=id_computador()
        url=os.getenv('BRITTO_LICENCA','https://licenca.sistemabritto.com.br').rstrip('/')+'/v1/pacote'
        try: paid=fetch(url,json.dumps({'chave':key,'maquina':machine}).encode(),{'Content-Type':'application/json'})
        except urllib.error.HTTPError as e:
            raise ValueError(ERROS_PACOTE.get(e.code,'o servidor da licença respondeu erro %d. Tente de novo mais tarde.' % e.code))
        install_zip(paid, True)
        print('Skills pagas instaladas.')
    print('Quer usar IA gratuita? (OpenRouter ou NVIDIA)')
    choice=perguntar('1) OpenRouter  2) NVIDIA  [Enter para pular]: ').strip()
    if choice in ('1','2'):
        key=ler_segredo('Cole sua chave (não aparece): ')
        if not re.fullmatch(r'[A-Za-z0-9._-]+',key): raise ValueError('formato de chave inválido')
        base=('https://openrouter.ai/api' if choice=='1' else 'https://integrate.api.nvidia.com')
        auth={'Authorization':'Bearer '+key}
        models=json.loads(fetch(base+'/v1/models',headers=auth))['data']
        if choice=='1': fetch(base+'/v1/auth/key',headers=auth)
        pref=([ 'nvidia/nemotron-3-ultra-550b-a55b:free','z-ai/glm-5.3:free','google/gemma-4-31b-it:free'] if choice=='1' else ['moonshotai/kimi-k3.1-pro','nvidia/nemotron-3-ultra-550b-a55b'])
        model=next((x for x in pref if x in {m['id'] for m in models}),None)
        if not model: raise ValueError('nenhum modelo preferido disponível')
        cfg=HOME/'.config/britto'; cfg.mkdir(parents=True,exist_ok=True)
        if os.name == 'nt':
            account = subprocess.check_output(['whoami'], text=True).strip()
            subprocess.run(['icacls', str(cfg), '/inheritance:r', '/grant:r', account+':(OI)(CI)F'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            cfg.chmod(0o700)
        f=cfg/'ia-chave'; fd=os.open(str(f),os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
        with os.fdopen(fd,'w') as out: out.write(key+'\n')
        if os.name != 'nt': os.chmod(f,0o600)
        print('Modelo disponível:',model)
        print('No OpenBot: Configurações do servidor › Providers › OpenRouter.' if choice=='1' else 'Configure NVIDIA no OpenCode e selecione OpenCode no OpenBot.')
        print('A chave está em',f,'; copie ao provedor, sem enviar no chat. Modelos gratuitos têm limites e podem mudar.')
    out=HOME/'Downloads/time-britto-openbot.zip'; out.parent.mkdir(parents=True,exist_ok=True)
    local=pathlib.Path(__file__).with_name('time-portatil.py')
    if local.is_file(): code=local.read_bytes()
    else: code=fetch(RAW+'/lib/time-portatil.py')
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'time.py'; p.write_bytes(code)
        result=subprocess.run([sys.executable,str(p),'zip',str(out),str(DEST),str(OPENBOT),''])
        if result.returncode not in (0,3): raise RuntimeError('não foi possível montar o time')
        falta=subprocess.run([sys.executable,'-X','utf8',str(p),'sem-skill','',str(DEST),str(OPENBOT),''],stdout=subprocess.PIPE,encoding='utf-8').stdout
    if result.returncode==3: print('O time já está no OpenBot: nada para importar.')
    else: print('No OpenBot: Configurações do servidor › Importar › Grok Bot. Arquivo:',out)
    if falta.strip(): print('No OpenBot, dê as skills novas a quem já estava lá (cole a frase na conversa de cada um):')
    for linha in falta.splitlines():
        quem,_,quais=linha.partition('|'); print('  %s: "Instale em você as skills de ~/.agents/skills: %s"' % (quem,quais))

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError,RuntimeError,zipfile.BadZipFile) as e:
        print('Falha:',str(e),file=sys.stderr); sys.exit(1)
