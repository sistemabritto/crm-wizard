#!/usr/bin/env python3
"""O menu abre de verdade num terminal de mentira: python3 tests/menu.py (só a biblioteca padrão)."""
import fcntl, os, pty, select, struct, sys, tempfile, termios, time
MENU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "menu.py"); erros = 0


def roda(teclas, *args, linhas=32, colunas=104):
    f = tempfile.mktemp(); pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(TERM="xterm-256color", LANG="C.UTF-8"); time.sleep(.3)
        os.execv(sys.executable, [sys.executable, "-I", MENU, *args, "--saida", f])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", linhas, colunas, 0, 0)); tela = b""

    def le(seg):
        nonlocal tela
        fim = time.time() + seg
        while time.time() < fim:
            if select.select([fd], [], [], .1)[0]:
                try: x = os.read(fd, 65536)
                except OSError: return
                if not x: return
                tela += x
    fim = time.time() + 20   # espera desenhar e ficar quieto (máquina lenta)
    while time.time() < fim:
        antes = len(tela); le(1)
        if tela and len(tela) == antes: break
    for t in teclas:
        try: os.write(fd, t.encode())
        except OSError: break
        le(.5)
    feito, fim = 0, time.time() + 10
    while not feito and time.time() < fim:
        le(.2); feito, st = os.waitpid(pid, os.WNOHANG); time.sleep(.05)
    if not feito: os.kill(pid, 9); os.waitpid(pid, 0); st = None
    os.close(fd)
    saida = open(f).read().split("\n") if os.path.exists(f) else [""]
    return (None if st is None else os.waitstatus_to_exitcode(st)), saida, tela


def ok(nome, c):
    global erros
    print("  %s %s" % ("✔" if c else "✘", nome)); erros += not c


B, E = "\x1b[B", "\n"
for modo, primeiro in (("computador", "tudo"), ("vps", "instalar")):
    rc, s, t = roda([E], modo); ok(modo + ": Enter escolhe o primeiro", (rc, s[0]) == (0, primeiro))
    rc, s, t = roda(["q"], modo); ok(modo + ": q sai sem escolher", rc == 1)
rc, s, t = roda([B, E], "computador"); ok("seta para baixo", s[0] == "chave")
rc, s, t = roda(["/", "comprar", E], "computador", "--sem", "comprar"); ok("item escondido não é achado", s[0] != "comprar")
rc, s, t = roda(["/", "pix", E], "computador"); ok("busca", s[0] == "comprar")
rc, s, t = roda(["/", "pedir", E, "quero vender mais; $(x) não sei", E], "computador"); ok("texto livre chega igual", s[:2] == ["pedir", "quero vender mais; $(x) não sei"])
rc, s, t = roda([B, E], "time", "--opcao", "britto|Britto|x", "--opcao", "copywriter|Copywriter|y"); ok("lista do time", s[0] == "copywriter")
rc, s, t = roda([E], "computador", linhas=12, colunas=40); ok("janela pequena não quebra", rc in (0, 1, 2) and b"Traceback" not in t)
print("TUDO CERTO" if not erros else "%d ERRO(S)" % erros); sys.exit(bool(erros))
