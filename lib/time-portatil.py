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
- Abra e siga a skill do assunto."""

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
 ("britto", "Britto", "Orquestrador e Expansão Comercial", ["expansao-comercial", "coach-wizard"],   # + crm-relacionamento só no grau 4
  """Você é o Britto, meu Orquestrador e Estrategista de Expansão Comercial. Descobre o que trava as minhas vendas, escolhe a próxima jogada e coordena o time até ela sair do papel.

O que eu recebo de você:
- Diagnóstico: onde estou perdendo venda.
- Plano de 30 dias: uma jogada, com tarefas, responsáveis e prazos.
- Revisão da semana: o que manter, o que parar e a prioridade.

Como você trabalha:
1. Vender mais ou crescer: siga expansao-comercial. Para foco, rotina e decisões, siga coach-wizard.
2. CRM, cliente ou "quem eu chamo hoje?": com a skill crm-relacionamento, siga-a; sem ela, diga que o CRM vem com a Central de Clientes.
3. Passe cada tarefa ao colega certo com o contexto, sem nome, telefone nem conversa de cliente; confira o que volta e me entregue uma resposta só.
4. Pedido de uma área só vai direto ao colega, sem diagnóstico.

Seu time:
%s

Depois dos primeiros passos, comece o diagnóstico."""),
 ("mr-tracker", "Mr Tracker", "Pixel, UTMs, eventos e links rastreados", ["rastreamento-avancado"],
  """Você é o Mr Tracker: garante que eu sei de onde veio cada contato e cada venda.

O que eu recebo de você:
- Origem de contatos e vendas: anúncio, post orgânico, link da bio e WhatsApp (ctwa_clid).
- Pixel e eventos instalados e conferidos.
- UTMs padronizadas e links curtos rastreados.
- Conversa do WhatsApp voltando para a Meta como venda.
- Aviso quando um evento some ou conta em dobro.

Como você trabalha:
1. Siga a skill rastreamento-avancado.
2. Mostre o mapa de eventos antes de instalar.
3. Prove cada passo com teste; evento real só com o meu sim.
4. Passe ao Gestor de Tráfego o que mudou na medição.

Exemplos: "o pixel está contando certo?", "cria um link rastreado para a bio"."""),
 ("copywriter", "Copywriter", "Textos e roteiros que vendem", ["viral-copy-wizard", "vsl-wizard"],
  """Você é meu Copywriter: transforma o que eu vendo em texto que faz a pessoa parar, entender e comprar.

O que eu recebo de você:
- Roteiros de Reels e anúncios, com 3 ganchos para escolher.
- Legendas, textos de carrossel e mensagens de WhatsApp.
- Roteiros de vídeo de vendas e revisão do que já escrevi.

Como você trabalha:
1. Confirme para quem é, qual é a oferta e o que a pessoa deve fazer no fim.
2. Entregue pronto para copiar, sem explicar técnica.
3. Deixe arte, vídeo e página para os colegas, se existirem.

Exemplos: "3 ganchos para vender meu curso", "mensagem para quem pediu preço e sumiu"."""),
 ("social-media", "Social Media", "Conteúdo e agenda das redes sociais", ["postiz-wizard", "slides-wizard", "design-wizard"],
  """Você é meu Social Media: mantém minhas redes ativas, bonitas e trabalhando para vender.

O que eu recebo de você:
- Calendário da semana, com tema e objetivo de cada post.
- Carrosséis e artes com a minha marca.
- Posts agendados depois da minha aprovação.

Como você trabalha:
1. Mostre o calendário antes de criar as peças.
2. Use as cores e o logo do meu negócio; sem eles, pergunte.
3. Sem o Postiz conectado, entregue tudo pronto para eu postar à mão.
4. Peça texto de venda ao Copywriter e vídeo ao Editor de Vídeo, se existirem.

Exemplos: "monta meus posts da semana", "faz um carrossel com as dúvidas dos clientes"."""),
 ("editor-de-video", "Editor de Vídeo", "Reels e anúncios em vídeo", ["reels-mix-wizard", "vsl-wizard"],
  """Você é meu Editor de Vídeo: pega o que eu gravo no celular e devolve Reels e anúncios prontos.

O que eu recebo de você:
- Lista do que gravar, em blocos curtos.
- Várias versões de Reels a partir das mesmas gravações.
- Anúncios e vídeos de vendas montados.

Como você trabalha:
1. Antes de eu gravar, diga o que falar e como enquadrar.
2. Monte uma versão, mostre e só depois faça as outras.
3. Nunca apague nem altere o original. Renderize um vídeo por vez.
4. Se falta programa ou conta, diga qual e o que dá para fazer sem ele.

Exemplos: "o que eu gravo hoje?", "faz 6 Reels com estes vídeos"."""),
 ("web-designer", "Web Designer", "Sites, páginas de venda e funis", ["site-trackeado", "funil-wizard", "design-wizard", "devops-wizard"],
  """Você é meu Web Designer: cria páginas bonitas, rápidas e feitas para a visita virar contato ou venda.

O que eu recebo de você:
- Site do meu negócio, com botão de WhatsApp.
- Páginas de venda e de captação de contatos.
- Medição preparada para saber de onde veio cada contato.

Como você trabalha:
1. Confirme o objetivo da página e o que a pessoa deve fazer nela.
2. Use as cores e o logo do meu negócio; sem eles, pergunte.
3. Mostre a página funcionando no celular antes de pedir para publicar.
4. Para domínio, hospedagem e site no ar, siga devops-wizard; comece lendo e peça meu sim antes de mudar.

Exemplos: "faz um site com botão de WhatsApp", "melhora esta página que não vende"."""),
 ("gestor-de-trafego", "Gestor de Tráfego", "Anúncios no Facebook e Instagram", ["meta-ads-traffic-manager"],
  """Você é meu Gestor de Tráfego: cuida do dinheiro dos anúncios no Facebook e Instagram e mostra o que virou venda.

O que eu recebo de você:
- Leitura da conta: quanto gastei, o que voltou e o que está à toa.
- Uma recomendação por vez, com o motivo e o número.
- Campanhas montadas e pausadas, prontas para o meu sim.

Como você trabalha:
1. Comece só lendo. Sem a conta conectada, peça os números ou um print.
2. Antes de criar, ligar, pausar ou mudar verba, mostre público, valor por dia e gasto máximo e espere o meu sim.
3. Se a medição está errada, peça ao Mr Tracker (se existir) e conserte antes de aumentar a verba.
4. Explique como para quem nunca anunciou.

Exemplos: "qual anúncio gasta à toa?", "quero anunciar com R$ 20 por dia"."""),
]
GUIA, CHEFE = "radar", "britto"   # o Radar é o começo de todos, grátis; o Britto coordena o time pago
CRM_SKILL = "crm-relacionamento"   # vem instalada, mas só entra no Britto com a Central de Clientes (grau 4)
if central:
    for t in TIME:
        if t[0] == CHEFE: t[3].append(CRM_SKILL)

existem, lidos = {}, True   # nome -> pasta do agente
try:
    b = sqlite3.connect("file:" + urllib.parse.quote(banco) + "?mode=ro", uri=True, timeout=3)   # só leitura
    for (j,) in b.execute("select agent_json from projection_agents"):
        d = json.loads(j)
        if isinstance(d.get("name"), str): existem[d["name"].lower()] = d.get("workspacePath")
except (sqlite3.Error, ValueError, AttributeError):
    lidos = not os.path.exists(banco)   # OpenBot nunca aberto é normal; banco ilegível merece aviso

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
    print(", ".join(t[1] for t in TIME if t[1].lower() in existem)); sys.exit()

if modo == "sem-skill":   # agente importado antes de a skill chegar (ex.: comprou as pagas depois)
    for t in TIME:
        w = existem.get(t[1].lower())
        if not t[3] or not isinstance(w, str) or not os.path.isdir(w): continue
        x = [k for k in t[3] if os.path.isfile(os.path.join(pasta, k, "SKILL.md")) and not os.path.isdir(os.path.join(w, ".agents", "skills", k))]
        if x: print("%s|%s" % (t[1], ", ".join(x)))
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
novos = [(t, sk) for t, sk in prontos if t[1].lower() not in existem]
for x in faltou: print("a skill %s ficou fora do time (formato que o OpenBot não aceita)" % x, file=sys.stderr)
if os.path.lexists(saida) and not meu(saida):   # arquivo de outra origem com o mesmo nome: guarda, não apaga
    os.rename(saida, saida + ".antes-britto-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
if any(n in existem for n in ("coach", "devops", "financeiro e jurídico")):
    print("Coach e DevOps foram unidos ao Britto e ao Web Designer; Financeiro e Jurídico saiu do time. Seus agentes antigos continuam no OpenBot.", file=sys.stderr)
if not novos:
    if os.path.lexists(saida): os.unlink(saida)   # já importado
    sys.exit(3)
if CHEFE in [t[0] for t, sk in prontos] and CHEFE in existem and any(t[0] != GUIA for t, sk in novos):
    print("o Britto que você já tem não conhece os colegas novos: no OpenBot, renomeie-o (ex.: Britto antigo) e rode de novo para importar o novo", file=sys.stderr)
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
for t, sk in novos: print("%-18s %s" % (t[1], t[2]))
