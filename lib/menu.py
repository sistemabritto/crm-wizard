#!/usr/bin/env python3
"""Menu do Britto Wizard. Só a biblioteca padrão do Python: roda em Ubuntu recém-instalado e por SSH.

  menu.py computador|vps --saida ARQUIVO [--estado chave=valor ...] [--sem item ...] [--item id]
  menu.py time --saida ARQUIVO --opcao "id|título|explicação" ...

Grava em ARQUIVO o item escolhido (1ª linha) e, quando o item pergunta algo, o texto digitado (2ª linha).
Sai com 0 = escolheu, 1 = saiu, 2 = este terminal não serve (quem chamou segue sem menu). Não executa nada.
"""
import argparse, curses, locale, os, sys, textwrap, unicodedata

LETRAS = ("█▀▄ █▀▄ ▀█▀ ▀█▀ ▀█▀ █▀█", "█▀▄ █▀▄  █   █   █  █ █", "▀▀  ▀ ▀ ▀▀▀  ▀   ▀  ▀▀▀")

# (grupo, [(id, título, explicação, estado que mostra, pergunta)])
COMPUTADOR = [
    ("COMEÇAR", [
        ("tudo", "Instalar tudo", "O caminho completo: programas, skills, conexões e o seu time de agentes (no grátis, o Radar).\n\nPode repetir quando quiser. O que já está pronto fica como está.", "", ""),
        ("chave", "Já comprei: ativar", "Cole a chave da compra (começa com BRITTO-) ou digite a senha que você recebeu.\n\nAs skills pagas entram na hora. O que você digita não aparece na tela.", "skills", ""),
        ("comprar", "Comprar por Pix", "Mostra o preço de hoje e o QR code aqui mesmo.\n\nPagou, a chave chega sozinha e as skills são instaladas. Quem já comprou antes paga o preço de atualização.", "", ""),
    ]),
    ("MEU TIME", [
        ("time", "Falar com meu time", "Escolha com quem conversar. O Radar é grátis e ajuda a começar; o Gerente de Relacionamento e os especialistas vêm com o pacote pago.\n\nAbre a IA que você já tem neste computador, com o papel e as skills daquele agente. Não precisa do OpenBot.", "ia", ""),
        ("pedir", "Pedir algo à IA", "Escreva o que você precisa, do seu jeito.\n\nO Radar (ou o Gerente de Relacionamento, para quem tem o pacote) entende o pedido e pergunta só o que faltar.\n\nEx.: o que eu faço hoje para vender mais?", "ia", "O que você precisa?"),
        ("preparar", "Deixar o time no jeito", "No grátis, o Radar descobre com você o que vender, para quem e o que fazer hoje. Com o pacote, o Gerente de Relacionamento apresenta o time e liga uma conta por vez.\n\nÉ a primeira coisa a fazer depois de instalar.", "ia", ""),
        ("openbot", "Levar o time ao OpenBot", "Monta o arquivo com os agentes e as skills e mostra onde importar.", "time", ""),
    ]),
    ("CONEXÕES", [
        ("conectar", "Ligar na minha VPS", "Acha o CRM, o Postiz e o OpenReply no seu domínio e liga em todas as IAs deste computador.", "conexoes", ""),
    ]),
    ("COMPUTADOR", [
        ("ia-gratuita", "Configurar IA gratuita", "Escolha OpenRouter ou NVIDIA, valide sua chave e veja um modelo disponível.", "ia", ""),
        ("programas", "Programas de IA", "Claude Code, Codex, Cursor, OpenCode, Hermes e OpenBot, pelos instaladores oficiais.\n\nVocê escolhe quais.", "programas", ""),
        ("atualizar", "Atualizar as skills", "Busca a versão nova das suas skills.\n\nCom a chave da compra, isso também acontece sozinho uma vez por semana.", "skills", ""),
        ("status", "Ver como está", "Mostra os programas, as skills e o time instalados neste computador.", "", ""),
    ]),
]
VPS = [
    ("COMEÇAR", [
        ("instalar", "Instalar ou continuar", "O caminho completo: servidor, CRM, WhatsApp e conector da IA.\n\nO que já está pronto é pulado.", "crm", ""),
        ("status", "Ver como está", "Mostra o que está no ar e se os endereços respondem.", "", ""),
        ("resumo", "Endereços e acessos", "Abre o resumo da instalação. Ele mostra senhas: confira quem está olhando.", "", ""),
        ("atualizar", "Atualizar", "Aplica as versões novas do CRM, do WhatsApp e do conector. Seus dados ficam.", "", ""),
    ]),
    ("ACRESCENTAR", [
        ("jornadas", "Jornadas", "Automações do CRM: esperar, marcar, enviar.\n\nPede 8 GB de memória ou mais.", "jornadas", ""),
        ("openreply", "OpenReply", "Comentou a palavra no Instagram, recebe o Direct.", "openreply", ""),
        ("postiz", "Postiz", "Agenda e publica nas redes sociais. Usa cerca de 1,7 GB de memória.", "postiz", ""),
        ("docuseal", "Assinatura eletrônica", "DocuSeal: contratos assinados pela internet.", "docuseal", ""),
        ("pacote", "Pacote que eu recebi", "Instala um pacote da área de acesso: funil, agentes…", "", "Link ou caminho do arquivo .zip"),
    ]),
    ("LIGAR", [
        ("credenciais", "Redes e e-mail", "Liga e-mail, Instagram, Facebook, YouTube, TikTok e outros, sem editar arquivo.", "", ""),
        ("conexoes", "Ligar meu computador", "Mostra os endereços para usar o CRM na IA do seu computador.", "", ""),
        ("mcp", "Conector da IA", "Instala ou atualiza o conector do CRM. A senha continua a mesma.", "mcp", ""),
    ]),
    ("SEGURANÇA", [
        ("nova-senha", "Trocar senha da IA", "Cria outra senha para o conector. As IAs já ligadas pedem login de novo.", "", ""),
        ("fechar", "Fechar o cadastro", "Ninguém mais cria conta no seu CRM pela internet.", "", ""),
    ]),
]
TITULOS = {"computador": "seu computador", "vps": "seu servidor", "time": "meu time"}


def largura(t):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in t)


def caber(t, n):
    t = "".join(c if c.isprintable() else " " for c in t)
    if largura(t) <= n:
        return t
    while t and largura(t) > n - 1:
        t = t[:-1]
    return t + "…" if n > 0 else ""


def simples(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


class Menu:
    def __init__(self, tela, modo, grupos, estado, inicio=""):
        self.tela, self.modo, self.grupos, self.estado = tela, modo, grupos, estado
        self.busca, self.buscando, self.pos, self.topo, self.zonas = "", False, 0, 0, {}
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        curses.set_escdelay(40)
        tela.keypad(True)
        try:
            curses.mousemask(curses.BUTTON1_CLICKED | curses.BUTTON1_PRESSED | curses.BUTTON1_DOUBLE_CLICKED | curses.BUTTON4_PRESSED | getattr(curses, "BUTTON5_PRESSED", 0))
            curses.mouseinterval(0)
        except curses.error:
            pass
        self.cores()
        ids = [i[0] for i in self.itens()]
        if inicio in ids:
            self.pos = ids.index(inicio)

    def cores(self):
        c = dict.fromkeys(("verde", "prata", "fraco", "ouro", "texto"), curses.A_NORMAL)
        c["sel"], c["grupo"] = curses.A_REVERSE, curses.A_BOLD
        if curses.has_colors() and "NO_COLOR" not in os.environ:
            curses.start_color()
            fundo = -1
            try:
                curses.use_default_colors()
            except curses.error:
                fundo = 0
            ricas = curses.COLORS >= 256
            tons = {"verde": (77, 2), "prata": (252, 7), "fraco": (245, 7), "ouro": (179, 3), "texto": (253, 7)}
            for n, (nome, (rica, pobre)) in enumerate(tons.items(), 1):
                curses.init_pair(n, rica if ricas else pobre, fundo)
                c[nome] = curses.color_pair(n)
            curses.init_pair(8, 16 if ricas else 0, 77 if ricas else 2)
            c["sel"] = curses.color_pair(8) | curses.A_BOLD
            c["grupo"] = c["ouro"] | curses.A_BOLD
        self.c = c

    def itens(self):
        b = simples(self.busca)
        return [i for _, g in self.grupos for i in g if not b or b in simples(i[1] + " " + i[2])]

    def linhas(self):  # linhas da lista: ("grupo", nome), ("item", índice, item) ou None
        itens, saida = self.itens(), []
        for nome, g in self.grupos:
            meus = [i for i in g if i in itens]
            if not meus:
                continue
            if saida:
                saida.append(None)
            saida.append(("grupo", nome))
            saida += [("item", itens.index(i), i) for i in meus]
        return saida

    def por(self, y, x, t, estilo="texto", n=None):
        h, w = self.tela.getmaxyx()
        if not (0 <= y < h and 0 <= x < w):
            return
        t = caber(t, min(n if n is not None else w, w - x))
        try:
            self.tela.addstr(y, x, t, self.c[estilo] if isinstance(estilo, str) else estilo)
        except curses.error:
            pass  # último canto da tela: o curses escreve e reclama

    def marca(self, item):
        v = self.estado.get(item[3], "") if item[3] else ""
        sinal, _, texto = v.partition(":")
        return {"ok": ("●", "verde"), "meio": ("◐", "ouro"), "falta": ("○", "fraco")}.get(sinal, (" ", "fraco")) + (texto,)

    def desenhar(self):
        t = self.tela
        t.erase()
        self.zonas = {}
        h, w = t.getmaxyx()
        if h < 8 or w < 30:
            self.por(0, 0, "Aumente a janela (ou q para sair)", "ouro")
            t.refresh()
            return
        itens = self.itens()
        self.pos = max(0, min(self.pos, len(itens) - 1))
        duas, alto = w >= 72, h >= 24
        y = 1
        if alto:
            for n, l in enumerate(LETRAS):
                self.por(y + n, 3, l, "verde")
            self.por(y, 30, "BRITTO WIZARD", self.c["prata"] | curses.A_BOLD)
            self.por(y + 1, 30, TITULOS[self.modo], "fraco")
            self.por(y + 2, 30, self.estado.get("frase", ""), "fraco")
            y += 4
        else:
            self.por(0, 2, "BRITTO WIZARD", self.c["verde"] | curses.A_BOLD)
            self.por(0, 16, "· " + TITULOS[self.modo], "fraco")
        self.por(y, 2, "─" * (w - 4), "fraco")
        y += 1
        base, col = h - 3, (34 if duas else w - 4)
        vis = max(1, base - y)
        linhas = self.linhas()
        onde = next((n for n, l in enumerate(linhas) if l and l[0] == "item" and l[1] == self.pos), 0)
        if onde <= 2:
            self.topo = 0
        elif onde < self.topo:
            self.topo = onde
        elif onde >= self.topo + vis:
            self.topo = onde - vis + 1
        self.topo = max(0, min(self.topo, len(linhas) - vis))
        for n, l in enumerate(linhas[self.topo:self.topo + vis]):
            if not l:
                continue
            if l[0] == "grupo":
                self.por(y + n, 3, l[1], "grupo", col)
                continue
            _, idx, item = l
            sinal, cor, _ = self.marca(item)
            self.zonas[y + n] = idx
            if idx == self.pos:
                self.por(y + n, 2, (" ▸ " + caber(item[1], col - 6)).ljust(col), "sel")
                if sinal != " ":
                    self.por(y + n, col - 1, sinal, "sel")
            else:
                self.por(y + n, 5, item[1], "texto", col - 6)
                self.por(y + n, col - 1, sinal, cor)
        if self.topo > 0:
            self.por(y, 2 + col, "▲", "fraco")
        if self.topo + vis < len(linhas):
            self.por(base - 1, 2 + col, "▼", "fraco")
        if not itens:
            self.por(y, 5, "Nada com esse nome", "fraco")
        elif duas:
            for n in range(vis):
                self.por(y + n, 38, "│", "fraco")
            i, larg, yy = itens[self.pos], min(w - 44, 56), y
            self.por(yy, 41, i[1], self.c["verde"] | curses.A_BOLD, larg)
            yy += 2
            for p in i[2].split("\n"):
                for l in textwrap.wrap(p, larg) or [""]:
                    if yy < base:
                        self.por(yy, 41, l, "texto", larg)
                    yy += 1
            sinal, cor, texto = self.marca(i)
            if texto and yy + 1 < base:
                self.por(yy + 1, 41, sinal + " " + texto, cor, larg)
        else:
            self.por(base - 1 if vis > len(linhas) else base, 3, itens[self.pos][2].split("\n")[0], "fraco", w - 6)
        self.por(h - 2 if duas else h - 2, 2, "─" * (w - 4), "fraco")
        if self.buscando:
            self.por(h - 1, 3, "Buscar: " + self.busca + "▏", "ouro", w - 5)
        else:
            self.por(h - 1, 3, "↑↓ escolher   Enter abrir   / buscar   q sair" if w >= 52 else "↑↓  Enter  / busca  q sai", "fraco", w - 5)
        t.refresh()

    def perguntar(self, titulo):
        """Caixa de texto de uma linha. None = desistiu."""
        texto, cur = "", 0
        while True:
            self.desenhar()
            h, w = self.tela.getmaxyx()
            larg = max(20, min(w - 4, 84))
            x, y = max(0, (w - larg) // 2), max(0, h // 2 - 3)
            for n, l in enumerate(["╭" + "─" * (larg - 2) + "╮"] + ["│" + " " * (larg - 2) + "│"] * 4 + ["╰" + "─" * (larg - 2) + "╯"]):
                self.por(y + n, x, l, "verde")
            self.por(y + 1, x + 2, titulo, self.c["prata"] | curses.A_BOLD, larg - 4)
            self.por(y + 4, x + 2, "Enter confirma · Esc volta", "fraco", larg - 4)
            ini = 0
            while largura(texto[ini:cur]) > larg - 7:
                ini += 1
            self.por(y + 2, x + 2, "› ", "verde")
            self.por(y + 2, x + 4, texto[ini:], "texto", larg - 7)
            try:
                curses.curs_set(1)
                self.tela.move(y + 2, min(w - 1, x + 4 + largura(texto[ini:cur])))
            except curses.error:
                pass
            self.tela.refresh()
            k = self.tecla()
            if k in ("\n", "\r", curses.KEY_ENTER):
                if texto.strip():
                    return texto.strip()
            elif k in ("\x1b", "\x03", None):
                try:
                    curses.curs_set(0)
                except curses.error:
                    pass
                return None
            elif k in (curses.KEY_BACKSPACE, "\x7f", "\b"):
                if cur:
                    texto, cur = texto[:cur - 1] + texto[cur:], cur - 1
            elif k == curses.KEY_DC:
                texto = texto[:cur] + texto[cur + 1:]
            elif k == curses.KEY_LEFT:
                cur = max(0, cur - 1)
            elif k == curses.KEY_RIGHT:
                cur = min(len(texto), cur + 1)
            elif k in (curses.KEY_HOME, "\x01"):
                cur = 0
            elif k in (curses.KEY_END, "\x05"):
                cur = len(texto)
            elif k == "\x15":
                texto, cur = "", 0
            elif isinstance(k, str) and k.isprintable() and len(texto) < 2000:
                texto, cur = texto[:cur] + k + texto[cur:], cur + 1

    def tecla(self):
        try:
            k = self.tela.get_wch()
            return self.seta() if k == "\x1b" else k
        except KeyboardInterrupt:
            return "\x03"
        except curses.error:
            return None  # o terminal sumiu

    def seta(self):  # terminal que manda a seta em outro formato: sem isto, o Esc do começo fecharia o menu
        seq = ""
        self.tela.timeout(40)
        try:
            while len(seq) < 8:
                c = self.tela.get_wch()
                seq += c if isinstance(c, str) else ""
                if len(seq) > 1 and (seq[-1].isalpha() or seq[-1] == "~"):
                    break
        except curses.error:
            pass
        finally:
            self.tela.timeout(-1)
        if not seq:
            return "\x1b"
        return {"A": curses.KEY_UP, "B": curses.KEY_DOWN, "C": curses.KEY_RIGHT, "D": curses.KEY_LEFT, "H": curses.KEY_HOME, "F": curses.KEY_END}.get(seq[1:2], curses.KEY_RESIZE)

    def rodar(self):
        while True:
            self.desenhar()
            k, itens = self.tecla(), self.itens()
            if k is None or k == "\x03":
                return None
            abrir = k in ("\n", "\r", curses.KEY_ENTER)
            if k == curses.KEY_MOUSE:
                try:
                    _, _, my, _, b = curses.getmouse()
                except curses.error:
                    continue
                if b & curses.BUTTON4_PRESSED:
                    self.pos -= 1
                elif b & getattr(curses, "BUTTON5_PRESSED", 0):
                    self.pos += 1
                elif my in self.zonas:
                    abrir = self.zonas[my] == self.pos or bool(b & curses.BUTTON1_DOUBLE_CLICKED)
                    self.pos = self.zonas[my]
            elif k == curses.KEY_UP:
                self.pos = (self.pos - 1) % max(1, len(itens))
            elif k == curses.KEY_DOWN:
                self.pos = (self.pos + 1) % max(1, len(itens))
            elif k == curses.KEY_HOME:
                self.pos = 0
            elif k == curses.KEY_END:
                self.pos = len(itens) - 1
            elif k == curses.KEY_NPAGE:
                self.pos += 5
            elif k == curses.KEY_PPAGE:
                self.pos -= 5
            elif k == "\x1b":
                if not (self.buscando or self.busca):
                    return None
                self.buscando, self.busca = False, ""
            elif self.buscando and not abrir:
                if k in (curses.KEY_BACKSPACE, "\x7f", "\b"):
                    self.busca = self.busca[:-1]
                elif isinstance(k, str) and k.isprintable() and len(self.busca) < 30:
                    self.busca += k
                self.pos = 0
            elif k == "/":
                self.buscando, self.busca, self.pos = True, "", 0
            elif k in ("q", "Q"):
                return None
            elif k == "k":
                self.pos -= 1
            elif k == "j":
                self.pos += 1
            elif isinstance(k, str) and k in "123456789" and int(k) <= len(itens):
                self.pos = int(k) - 1
            self.pos = max(0, min(self.pos, len(itens) - 1))
            if abrir and itens:
                i = itens[self.pos]
                if not i[4]:
                    return i[0], ""
                texto = self.perguntar(i[4])
                if texto:
                    return i[0], texto


def main():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("modo", choices=list(TITULOS))
    p.add_argument("--saida", required=True)
    p.add_argument("--estado", action="append", default=[])
    p.add_argument("--sem", action="append", default=[])
    p.add_argument("--opcao", action="append", default=[])
    p.add_argument("--item", default="")
    a = p.parse_args()
    if not (sys.stdin.isatty() and sys.stdout.isatty()) or os.environ.get("TERM", "dumb") in ("", "dumb"):
        return 2
    if a.modo == "time":
        grupos = [("COM QUEM VOCÊ QUER FALAR?", [(o.split("|", 2) + ["", ""])[:3] for o in a.opcao])]
        grupos = [(n, [tuple(i) + ("", "") for i in g]) for n, g in grupos]
    else:
        grupos = [(n, [i for i in g if i[0] not in a.sem]) for n, g in (COMPUTADOR if a.modo == "computador" else VPS)]
        grupos = [(n, g) for n, g in grupos if g]
    if not any(g for _, g in grupos):
        return 2
    estado = dict(e.split("=", 1) for e in a.estado if "=" in e)
    for l in ("", "C.UTF-8"):  # servidor sem idioma configurado: os acentos ainda precisam aparecer
        try:
            locale.setlocale(locale.LC_ALL, l)
        except locale.Error:
            continue
        if "utf" in locale.nl_langinfo(locale.CODESET).lower():
            break
    try:
        r = curses.wrapper(lambda t: Menu(t, a.modo, grupos, estado, a.item).rodar())
    except curses.error:
        return 2
    if not r:
        return 1
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(r[0] + "\n" + r[1] + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
