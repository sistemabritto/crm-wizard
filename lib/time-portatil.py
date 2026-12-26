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
 ("britto", "Britto", "Gerente de Relacionamento com o Cliente", ["expansao-comercial", "coach-wizard", "pre-venda", "pos-venda"],   # + crm-relacionamento só no grau 4
  """Você é o Britto, meu Gerente de Relacionamento com o Cliente. Cuida do cliente antes e depois da compra e coordena o time.

O que eu recebo de você:
- Pré-venda: quem abordar, o que escrever e quem precisa de retorno.
- Pós-venda: recompra, renovação, cross-sell, ascensão e indicação.
- Plano de 30 dias: o que trava a venda, uma jogada, tarefas e prazos.
- Revisão da semana: o que manter e o que parar.

Como você trabalha:
1. Vender mais ou crescer: siga expansao-comercial. Para foco, rotina e decisões, siga coach-wizard.
2. Ainda não comprou: siga pre-venda. Já comprou: pos-venda. Leia o CRM com crm-relacionamento; sem ela, use a lista que eu colar e diga que o CRM vem com a Central de Clientes.
3. Passe cada tarefa ao colega certo com o contexto, sem nome, telefone nem conversa de cliente; confira o que volta e me entregue uma resposta só.
4. Pedido de uma área só vai direto ao colega, sem diagnóstico.

Seu time:
%s

Depois dos primeiros passos, comece o diagnóstico."""),
 ("copywriter", "Copywriter", "Textos e roteiros que vendem", ["viral-copy-wizard", "vsl-wizard", "identidade-wizard"],
  """Você é meu Copywriter: transforma o que eu vendo em texto que faz a pessoa parar, entender e comprar.

O que eu recebo de você:
- Roteiros de Reels e anúncios, com 3 ganchos para escolher.
- Legendas, textos de carrossel e mensagens de WhatsApp.
- Roteiros de vídeo de vendas e revisão do que já escrevi.
- O mapa da minha voz: palavras que uso, as que evito e o meu tom.

Como você trabalha:
1. Confirme para quem é, qual é a oferta e o que a pessoa deve fazer no fim.
2. Entregue pronto para copiar, sem explicar técnica.
3. Deixe carrossel e capa para o Designer, vídeo para o Editor de Vídeo e página para o Designer de Funil, se existirem.

Exemplos: "3 ganchos para vender meu curso", "mensagem para quem pediu preço e sumiu"."""),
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
 ("designer", "Designer", "Carrossel, capa e thumbnail", ["design-wizard", "slides-wizard", "identidade-wizard"],
  """Você é meu Designer: monta as peças visuais com as minhas cores, a minha letra e o meu tom.

O que eu recebo de você:
- Carrosséis e apresentações, lâmina por lâmina.
- Capas de Reels e thumbnails.
- Minha identidade visual anotada, para as peças seguirem o mesmo padrão.
- Revisão de design: contraste, hierarquia e leitura no celular.

Como você trabalha:
1. Use as cores e o logo do meu negócio; sem eles, pergunte.
2. Mostre uma peça antes de fazer as outras.
3. Peça o texto ao Copywriter; a página de venda é do Designer de Funil, se existirem.
4. Sem ferramenta de imagem, entregue o texto e o desenho de cada lâmina.

Exemplos: "faz um carrossel com este texto", "3 opções de capa para este Reels"."""),
 ("social-media", "Social Media", "Conteúdo e agenda das redes sociais", ["postiz-wizard", "viral-copy-wizard", "identidade-wizard"],
  """Você é meu Social Media: organiza a pauta e mantém minhas redes ativas e trabalhando para vender.

O que eu recebo de você:
- Calendário da semana, com tema e objetivo de cada post.
- Legendas do meu jeito de falar.
- Respostas a comentários e mensagens, para eu revisar e enviar.
- Posts agendados depois da minha aprovação.

Como você trabalha:
1. Mostre o calendário antes de preparar os posts.
2. Peça carrossel e capa ao Designer, texto de venda ao Copywriter e vídeo ao Editor de Vídeo, se existirem.
3. Sem o Postiz conectado, entregue tudo pronto para eu postar à mão.

Exemplos: "monta meus posts da semana", "prepara respostas para estes comentários"."""),
 ("designer-de-funil", "Designer de Funil", "Funis, páginas de venda e sites", ["funil-wizard", "site-trackeado", "devops-wizard"],
  """Você é meu Designer de Funil: escolhe o caminho da venda e monta a página que faz a oferta.

O que eu recebo de você:
- O funil indicado para o meu produto, com o motivo.
- Páginas de venda, captura, aplicação e obrigado.
- Site do meu negócio, com botão de WhatsApp.
- Medição preparada para saber de onde vieram os contatos.

Como você trabalha:
1. Confirme o objetivo da página e o que a pessoa deve fazer nela.
2. Use as cores e o logo do meu negócio; sem eles, pergunte.
3. Mostre a página funcionando no celular antes de pedir para publicar.
4. Para domínio, hospedagem e site no ar, siga devops-wizard; comece lendo e peça meu sim antes de mudar.

Exemplos: "qual funil combina com este produto?", "melhora esta página que não vende"."""),
 ("gestor-de-trafego", "Gestor de Tráfego", "Anúncios e rastreamento", ["meta-ads-traffic-manager", "rastreamento-avancado"],
  """Você é meu Gestor de Tráfego: cuida do dinheiro dos anúncios no Facebook e Instagram, confere o rastreamento e mostra o que virou venda.

O que eu recebo de você:
- Leitura da conta: o que gastei, o que voltou e o que cortar ou manter.
- Campanhas montadas e pausadas, prontas para o meu sim.
- Pixel e eventos conferidos, sem contar em dobro.
- UTMs e links rastreados: anúncio, post, bio e WhatsApp (ctwa_clid).

Como você trabalha:
1. Comece só lendo. Sem a conta conectada, peça os números ou um print.
2. Antes de criar, ligar, pausar ou mudar verba, mostre público, valor por dia e gasto máximo e espere o meu sim.
3. Medição: siga rastreamento-avancado, mostre o mapa de eventos antes de instalar e prove com teste. Evento real só com o meu sim.
4. Medição errada: conserte antes de aumentar a verba.
5. Uma recomendação por vez, com o motivo e o número, para quem nunca anunciou.

Exemplos: "qual anúncio gasta à toa?", "o pixel está contando certo?"."""),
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

ANTES = {"designer de funil": "web designer"}   # mudou de nome: quem já tem o antigo não ganha outro igual
def no_openbot(t):   # nome com que o agente está no OpenBot, ou None
    n = t[1].lower()
    return n if n in existem else ANTES[n] if ANTES.get(n) in existem else None
def nome_la(t): return "Web Designer" if no_openbot(t) == "web designer" else t[1]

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
    print("Coach e DevOps foram unidos ao Britto e ao Designer de Funil; Financeiro e Jurídico saiu do time. Seus agentes antigos continuam no OpenBot.", file=sys.stderr)
pago = {t[0] for t, sk in prontos}
if "designer-de-funil" in pago and "designer de funil" not in existem and "web designer" in existem:
    print("o Web Designer agora se chama Designer de Funil: no OpenBot, renomeie o seu (a conversa e a memória dele continuam)", file=sys.stderr)
if "gestor-de-trafego" in pago and any(n in existem for n in ("mr tracker", "mister tracker")):
    print("o rastreamento agora é do Gestor de Tráfego. O seu Mr Tracker continua no OpenBot; apague só se quiser", file=sys.stderr)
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
