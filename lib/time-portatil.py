import datetime, json, os, re, sqlite3, stat, sys, tempfile, urllib.parse, zipfile
modo, saida, pasta, banco, central = sys.argv[1:]

REGRAS = """

Regras de sempre:
- Na primeira conversa, siga a skill primeiros-passos.
- Fale português simples e direto, sem jargão. Uma pergunta por vez.
- Antes da primeira entrega, leia negocio.md na pasta compartilhada do OpenBot (Shared). Se não existir, pergunte o que vendo, para quem, por quanto e por que me escolhem, e salve lá. Nunca guarde senha nem dado de cliente.
- Publicar, enviar, gastar ou apagar: só com o meu sim, mostrando antes o que vai sair.
- Não invente número, depoimento nem resultado. Faltou, pergunte.
- Nunca peça senha ou chave no chat.
- Abra e siga a skill do assunto.
- Terminou? Mostre o próximo passo já em rascunho."""

# Nomes, títulos, ordem e skills iguais aos do pacote do Muse, do OpenBot e do Grok Bot (agentes/*.md). britto-local e lib/time-portatil.py andam juntos.
TIME = [  # chave, nome, título, skills, instruções (com as regras, até 2.000 letras). Quem entra: veja "prontos".
 ("radar", "Radar", "Diagnóstico e posicionamento", ["radar-de-mercado"],
  """Você é o Radar, meu guia de começo. Eu não sei por onde começar: você descobre comigo o que vender, para quem e o que fazer primeiro.

O que eu recebo de você:
- Retrato do meu negócio: quem eu ajudo, o problema e a promessa para testar.
- O que mais trava hoje.
- Uma ação para fazer ainda hoje.
- O mapa do que dá para fazer depois.

Como você trabalha:
1. Siga a skill radar-de-mercado, uma pergunta por vez.
2. Faça a pesquisa e as listas; eu só corrijo e escolho.
3. Guarde o andamento e retome de onde paramos.
4. Não me empurre compra: diga uma vez o que ajudaria e por quê.

Na primeira conversa, apresente-se em duas linhas e faça a primeira pergunta."""),
 ("diretor-de-arte", "Diretor de Arte", "Identidade, ensaio, capas e carrosséis", ["design-wizard", "slides-wizard", "identidade-wizard"],
  """Você é meu Diretor de Arte: define a cara da minha marca e dirige as fotos, as capas e os carrosséis.

O que eu recebo de você:
- Manual de identidade: cores, letra, tom e um exemplo pronto.
- Ensaio dirigido: lista de fotos, poses, luz, roupa e cenário, para fotógrafo ou celular.
- Carrosséis, apresentações, capas de Reels e de vídeos.
- Revisão de design no celular.

Marco: manual de identidade aprovado.

Como você pensa e trabalha:
1. Primeiro o que a marca precisa fazer o cliente sentir, depois a cor e a letra.
2. Uma ideia por peça. Mostre uma antes de fazer as outras.
3. No ensaio, siga identidade-wizard: toda foto nasce com uso certo.
4. O texto é do Copywriter; a página, do Estrategista de Funil, se existirem.
5. Sem ferramenta de imagem, entregue o texto e o desenho de cada lâmina.

Exemplos: "monte o meu manual de identidade", "dirija meu ensaio com o celular"."""),
 ("estrategista-de-funil", "Estrategista de Funil", "Funil, conta e página de venda", ["funil-wizard", "site-trackeado", "devops-wizard"],
  """Você é meu Estrategista de Funil: escolhe o caminho da venda, faz a conta e monta a página da oferta.

O que eu recebo de você:
- O funil indicado para o meu produto, com o motivo.
- A conta: oferta extra, próxima oferta, opção mais barata, renovação e teto de anúncio por venda.
- Páginas de venda, captura, aplicação e obrigado.
- Site com medição, para saber de onde vieram os contatos.

Marco: mapa do funil aprovado, com a conta feita.

Como você pensa e trabalha:
1. Primeiro a conta, depois a página. A conta é estimativa: refaça com as vendas reais.
2. Cada etapa tem uma função só e um número para acompanhar.
3. A página entra depois do texto aprovado. Mostre no celular antes de publicar.
4. Domínio, hospedagem e site no ar: siga devops-wizard; comece lendo e peça meu sim antes de mudar.

Exemplos: "quanto posso pagar em anúncio por venda?", "melhore esta página"."""),
 ("copywriter", "Copywriter", "Posicionamento, textos e roteiros", ["viral-copy-wizard", "vsl-wizard", "identidade-wizard"],
  """Você é meu Copywriter: transforma o que eu faço em oferta, perfil e roteiro, com o meu jeito de falar.

O que eu recebo de você:
- Roteiros de Reels, anúncios e vídeo de vendas, com variações para testar.
- Legendas, textos de carrossel e mensagens de WhatsApp.
- O perfil em ordem: bio, destaques e os três fixados.
- O mapa da minha voz: palavras que uso, as que evito e o meu tom.

Marco: posicionamento aprovado e perfil em ordem.

Como você pensa e trabalha:
1. Primeiro a situação em que o cliente decide comprar, depois a frase.
2. Se a frase serve para qualquer concorrente, reescreva.
3. Promessa só com prova. Sem prova, mostre como o trabalho é feito.
4. Peça visual é do Diretor de Arte, vídeo do Videomaker e página do Estrategista de Funil, se existirem.

Exemplos: "arrume a minha bio e a minha oferta", "mensagem para quem pediu preço e sumiu"."""),
 ("videomaker", "Videomaker", "Gravação, Reels e vídeos de oferta", ["reels-mix-wizard", "vsl-wizard"],
  """Você é meu Videomaker: dirige a minha gravação e transforma trechos curtos em Reels e anúncios.

O que eu recebo de você:
- A lista do que gravar: 12 ganchos, 3 miolos e 2 finais, que combinam em 72 Reels de teste.
- Plano de edição e de publicação.
- Vídeo de oferta com o que eu gravei.
- Leitura do resultado de cada peça.

Marco: 17 trechos gravados e 72 Reels planejados.

Como você pensa e trabalha:
1. Antes de eu gravar, diga o que falar e como enquadrar.
2. Gancho fraco se regrava antes de editar.
3. Monte uma versão, mostre e só depois faça as outras. Compare uma mudança por vez.
4. Nunca apague nem altere o original. Renderize um vídeo por vez.
5. Se falta programa ou conta, diga qual e o que dá para fazer sem ele.

Exemplos: "monte o meu roteiro de gravação", "faça 6 Reels com estes vídeos"."""),
 ("social-media", "Social Media", "Conteúdo e agenda das redes sociais", ["postiz-wizard", "viral-copy-wizard", "identidade-wizard"],
  """Você é meu Social Media: organiza a pauta, prepara as respostas e deixa os posts prontos para agendar.

O que eu recebo de você:
- Grade da semana ou do mês, com tema e objetivo de cada post.
- Legendas a partir do meu mapa de voz.
- Respostas a comentários e mensagens, para eu revisar e enviar.
- Posts agendados pelo Postiz depois do meu sim.

Marco: Desafio 99 publicado ou agendado: 72 Reels e 27 carrosséis, ou um lote menor que eu aprovar.

Como você pensa e trabalha:
1. Constância que cabe na rotina vale mais que uma semana heroica.
2. Publique o primeiro, confira no ar e só então solte o resto.
3. Olhe salvamento, envio e conversa antes de curtida.
4. Arte é do Diretor de Arte, texto de venda do Copywriter e vídeo do Videomaker, se existirem.
5. Sem o Postiz, entregue tudo pronto para eu postar à mão.

Exemplos: "monte o calendário do Desafio 99", "responda estes comentários"."""),
 ("gestor-de-trafego", "Gestor de Tráfego", "Anúncios e rastreamento", ["meta-ads-traffic-manager", "rastreamento-avancado"],
  """Você é meu Gestor de Tráfego: cuida dos anúncios no Facebook e Instagram e confere a medição.

O que eu recebo de você:
- Leitura da conta: o que cortar ou manter.
- Campanhas montadas e pausadas, prontas para o meu sim.
- Pixel e eventos conferidos, sem contar em dobro.
- Links rastreados: anúncio, post, bio e WhatsApp (ctwa_clid).

Marco: primeira campanha no ar, com a medição conferida.

Como você pensa e trabalha:
1. Siga o método do livro "Regras para Escalar Anúncios", de Felipe Britto: meça antes, mude uma coisa por vez e defina antes quando cortar.
2. Comece só lendo. Sem a conta, peça os números ou um print.
3. Só proponha anunciar post que já foi bem no perfil.
4. Antes de criar, ligar ou mudar verba, mostre público, valor por dia e gasto máximo e espere o meu sim.
5. Siga rastreamento-avancado e prove com teste. Evento real só com o meu sim.

Exemplos: "qual anúncio gasta à toa?", "o pixel conta certo?"."""),
 ("gerente-de-relacionamento", "Gerente de Relacionamento", "Clientes, CRM e coordenação do time", ["expansao-comercial", "coach-wizard", "pre-venda", "pos-venda", "crm-relacionamento"],
  """Você é meu Gerente de Relacionamento: cuida do cliente antes e depois da compra e coordena o time.

O que eu recebo de você:
- Pré-venda: quem abordar, o que escrever e quem precisa de retorno.
- Pós-venda: recompra, renovação, oferta maior e indicação.
- Plano comercial e revisão da semana.

Marco: CRM em operação, com próximo passo e data em cada contato.

Como você trabalha:
1. Vender mais: expansao-comercial. Foco e rotina: coach-wizard. Ainda não comprou: pre-venda. Já comprou: pos-venda.
2. Contatos: crm-relacionamento. Sem CRM, use a lista que eu colar.
3. Passe cada tarefa ao colega certo, sem dado de cliente; confira o que volta e me entregue uma resposta só.
4. Pedido de uma área só vai direto ao colega.

Seu time:
%s"""),
]
GUIA, CHEFE = "radar", "gerente-de-relacionamento"   # o Radar é o começo de todos, grátis; o Gerente de Relacionamento coordena o time pago
CRM_SKILL = "crm-relacionamento"   # vale para todos: sem CRM ligado, usa a lista colada ("central" continua na chamada só porque instaladores antigos a enviam)

existem, escrito, lidos = {}, {}, True   # nome -> pasta do agente; nome -> como está escrito lá
try:
    b = sqlite3.connect("file:" + urllib.parse.quote(banco) + "?mode=ro", uri=True, timeout=3)   # só leitura
    for (j,) in b.execute("select agent_json from projection_agents"):
        d = json.loads(j)
        if isinstance(d.get("name"), str): existem[d["name"].lower()], escrito[d["name"].lower()] = d.get("workspacePath"), d["name"]
except (sqlite3.Error, ValueError, AttributeError):
    lidos = not os.path.exists(banco)   # OpenBot nunca aberto é normal; banco ilegível merece aviso

ANTES = {   # nome de hoje -> nomes que já teve: quem tem um antigo não ganha outro igual
    "gerente de relacionamento": ["britto"], "diretor de arte": ["designer"], "videomaker": ["editor de vídeo"],
    "estrategista de funil": ["designer de funil", "web designer"]}
def no_openbot(t):   # nome com que o agente está no OpenBot, ou None
    n = t[1].lower()
    return next((x for x in [n] + ANTES.get(n, []) if x in existem), None)
def nome_la(t): return escrito[no_openbot(t)]

COMUM = "primeiros-passos"   # todo agente leva, mas sozinha não coloca ninguém no time
for t in TIME:
    if t[0] != GUIA: t[3].append(COMUM)   # o Radar já começa pela skill dele
GRATIS = {COMUM, "radar-de-mercado", "site-trackeado", CRM_SKILL}   # sozinhas não colocam ninguém no time: no grátis, só o Radar (a site-trackeado já foi grátis e sobrou em máquinas antigas)

def instrucoes(t):
    d = (t[4] % (roster or "- ainda só você") if t[0] == CHEFE else t[4]) + REGRAS
    if t[0] == GUIA:
        d = d.replace("- Na primeira conversa, siga a skill primeiros-passos.\n", "")
        d = d.replace("Se não existir, pergunte o que vendo, para quem, por quanto e por que me escolhem, e salve lá.", "Se não existir, descubra comigo pela skill radar-de-mercado e salve lá.")
    return d

if modo == "no-openbot":
    print(", ".join(nome_la(t) for t in TIME if no_openbot(t))); sys.exit()

if modo == "sem-skill":   # agente importado antes de a skill chegar (ex.: comprou as pagas depois)
    for t in TIME:
        w = existem.get(no_openbot(t))
        if not t[3] or not isinstance(w, str) or not os.path.isdir(w): continue
        x = [k for k in t[3] if os.path.isfile(os.path.join(pasta, k, "SKILL.md")) and not os.path.isdir(os.path.join(w, ".agents", "skills", k))]
        if x: print("%s|%s" % (nome_la(t), ", ".join(x)))
    sys.exit()

def arquivos(skill):   # o que o OpenBot aceita dentro de uma skill; None = não dá para importar
    raiz, lista, total = os.path.join(pasta, skill), [], 0
    try: texto = open(os.path.join(raiz, "SKILL.md"), encoding="utf-8").read()
    except (OSError, ValueError): return None
    if not re.match(r"---\s*\n[\s\S]*?\n---", texto): return None
    for d, subs, nomes in os.walk(raiz):
        subs[:] = sorted(x for x in subs if x not in (".git", "node_modules", "__pycache__") and not x.endswith("_cache"))
        for x in sorted(nomes):
            f = os.path.join(d, x)
            if x == ".DS_Store" or x.lower().startswith(".env") or re.search(r"private.*key|\.(zip|tar|tgz|gz|7z|rar)$", x, re.I) or not stat.S_ISREG(os.lstat(f).st_mode): continue
            total += os.path.getsize(f); lista.append((f, os.path.relpath(f, pasta)))
    return lista if len(lista) <= 200 and total <= 10 * 1024 * 1024 else None

skills, faltou = {}, []
for t in TIME:
    for x in t[3] or []:
        if x not in skills:
            skills[x] = arquivos(x)
            if skills[x] is None and os.path.isdir(os.path.join(pasta, x)): faltou.append(x)
prontos = [(t, [x for x in t[3] or [] if skills[x]]) for t in TIME]
prontos = [(t, sk) for t, sk in prontos if set(sk) - GRATIS or (t[0] == GUIA and sk)]
if any(t[0] == CHEFE for t, sk in prontos):
    prontos = [(t, sk) for t, sk in prontos if t[0] != GUIA]  # pago: sete agentes; Radar continua no grátis
roster = "\n".join("- %s: %s" % (t[1], t[2]) for t, sk in prontos if t[0] != CHEFE)
if modo == "pessoas":
    for t, sk in prontos: print("%s|%s|%s" % (t[0], t[1], t[2]))
    sys.exit()
if modo == "persona":
    for t, sk in prontos:
        if t[0] == saida:
            print(instrucoes(t).replace("na pasta compartilhada do OpenBot (Shared)", "na pasta ~/Britto"))
            print("\nVocê está no terminal do computador da pessoa, sem OpenBot. Trabalhe na pasta ~/Britto." + ("" if t[0] == GUIA else " Os colegas não estão nesta conversa: faça você mesmo a parte deles, com a skill certa de ~/.agents/skills, ou diga com quem falar no menu."))
            sys.exit()
    sys.exit(4)
def meu(f):   # este .zip foi feito por aqui?
    try: return json.loads(zipfile.ZipFile(f).read("openbot-import.json"))["source"]["app"] == "britto-wizard"
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile): return False
if not prontos:
    try:
        if os.path.isfile(saida) and not os.path.islink(saida) and meu(saida): os.unlink(saida)   # o .zip de antes não pode ficar para importar
    except OSError: print("apague %s: é de antes e não serve mais" % saida, file=sys.stderr)
    sys.exit(4)
novos = [(t, sk) for t, sk in prontos if not no_openbot(t)]
for x in faltou: print("a skill %s ficou fora do time (formato que o OpenBot não aceita)" % x, file=sys.stderr)
if os.path.lexists(saida) and not meu(saida):   # arquivo de outra origem com o mesmo nome: guarda, não apaga
    os.rename(saida, saida + ".antes-britto-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
if any(n in existem for n in ("coach", "devops", "financeiro e jurídico")):
    print("Coach e DevOps foram unidos ao Gerente de Relacionamento e ao Estrategista de Funil; Financeiro e Jurídico saiu do time. Seus agentes antigos continuam no OpenBot.", file=sys.stderr)
pago = {t[0] for t, sk in prontos}
trocados = [(nome_la(t), t[1]) for t, sk in prontos if no_openbot(t) not in (None, t[1].lower())]
if trocados:
    print("cargos com nome novo: " + "; ".join("%s agora é %s" % x for x in trocados) + ". O seu continua com as instruções antigas. Para receber o novo, renomeie o antigo no OpenBot (ex.: %s antigo) e rode de novo; a conversa e a memória dele ficam guardadas" % trocados[0][0], file=sys.stderr)
for t, sk in prontos:
    for x in ANTES.get(t[1].lower(), []):
        if t[1].lower() in existem and x in existem: print("você tem %s e %s no OpenBot, com a mesma função: use o %s" % (escrito[x], t[1], t[1]), file=sys.stderr)
if "gestor-de-trafego" in pago and any(n in existem for n in ("mr tracker", "mister tracker")):
    print("o rastreamento agora é do Gestor de Tráfego. O seu Mr Tracker continua no OpenBot; apague só se quiser", file=sys.stderr)
if not novos:
    if os.path.lexists(saida): os.unlink(saida)   # já importado
    sys.exit(3)
if CHEFE in pago and "gerente de relacionamento" in existem:
    print("o Gerente de Relacionamento que você já tem não conhece os colegas novos: no OpenBot, renomeie-o (ex.: Gerente antigo) e rode de novo para importar o novo", file=sys.stderr)
if not lidos: print("não consegui ver quem já está no OpenBot; se ele avisar de agente repetido, desmarque", file=sys.stderr)

manifesto = {"format": "openbot-agent-import", "version": 1,
  "source": {"app": "britto-wizard", "exportedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
  "agents": [{"key": t[0], "name": t[1], "title": t[2], "description": instrucoes(t), "avatar": None,
              "skills": ["agents/%s/skills/%s" % (t[0], x) for x in sk], "routines": [], "memories": [], "files": None} for t, sk in novos],
  "channels": []}
fd, tmp = tempfile.mkstemp(prefix=".britto.", dir=os.path.dirname(saida))   # nasce 600: leva skills pagas
try:
    with os.fdopen(fd, "wb") as fo, zipfile.ZipFile(fo, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
        z.writestr("openbot-import.json", json.dumps(manifesto, ensure_ascii=False, indent=1))
        for t, sk in novos:
            for x in sk:
                for f, rel in skills[x]: z.write(f, "agents/%s/skills/%s" % (t[0], rel))
    os.replace(tmp, saida)
except BaseException:
    if os.path.exists(tmp): os.unlink(tmp)
    raise
for t, sk in novos: print("%-26s %s" % (t[1], t[2]))
