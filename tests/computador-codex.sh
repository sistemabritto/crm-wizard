#!/usr/bin/env bash
# Escolha da versão do Codex pelo britto-local, com tudo de mentira (nada é baixado, nenhuma conta): bash tests/computador-codex.sh
# O Codex falso responde bem a --version e, nas versões "ruins", morre com SIGILL na conversa, como o 0.176.0 real.
set -uo pipefail
RAIZ=$(cd "$(dirname "$0")/.." && pwd); SCRIPT=${SCRIPT:-$RAIZ/britto-local}; ERROS=0
certo() { echo "  ✔ $1"; }; ruim() { echo "  ✘ $1"; ERROS=$((ERROS + 1)); }
confere() { local d=$1; shift; if "$@" >/dev/null 2>&1; then certo "$d"; else ruim "$d"; fi; }
nega() { ! "$@"; }

casa() { # casa limpa; T/nova, T/tags, T/ruins, T/mudas, T/quebra-instalacao controlam o mundo
  [ -z "${T:-}" ] || rm -rf "$T"
  T=$(mktemp -d); H="$T/casa"; mkdir -p "$H/.local/bin" "$H/Documents"
  echo 0.176.0 > "$T/nova"; printf '%s\n' 0.177.0 0.176.0 0.175.0 0.174.0 0.100.0 > "$T/tags"; : > "$T/ruins"; : > "$T/mudas"; : > "$T/quebra"; : > "$T/baixadas"
  cat > "$T/codex.py" <<'PY'
#!/usr/bin/env python3
import os, re, signal, sys, time, urllib.request
T = "@T@"; v = re.search(r"/(\d+\.\d+\.\d+)-", os.path.realpath(__file__)).group(1)
if "--version" in sys.argv: print("codex-cli " + v); sys.exit()
if v in open(T + "/ruins").read().split(): os.kill(os.getpid(), signal.SIGILL)
if v in open(T + "/mudas").read().split(): time.sleep(60)
url = re.search(r'base_url="([^"]+)"', " ".join(sys.argv)).group(1)
r = urllib.request.urlopen(urllib.request.Request(url + "/responses", b"{}")).read().decode()
print("BRITTO-OK" if "BRITTO-OK" in r else "?")
PY
  sed -i "s|@T@|$T|" "$T/codex.py"
  cat > "$T/instala.sh" <<SH
v=\${CODEX_RELEASE:-latest}; [ "\$v" != latest ] || v=\$(cat $T/nova)
grep -qx "\$v" $T/quebra && exit 1
echo "\${CODEX_RELEASE:-latest}" >> $T/baixadas
d=\$HOME/.codex/packages/standalone/releases/\$v-x; mkdir -p \$d/bin; cp $T/codex.py \$d/bin/codex; chmod +x \$d/bin/codex
ln -sfn \$d \$HOME/.codex/packages/standalone/current; ln -sfn \$HOME/.codex/packages/standalone/current/bin/codex \$HOME/.local/bin/codex
SH
  cat > "$H/.local/bin/curl" <<SH
#!/bin/bash
u=\${*: -1}; o=""; while [ \$# -gt 0 ]; do [ "\$1" != -o ] || o=\$2; shift; done
case "\$u" in
  *codex/releases/latest) [ ! -e $T/sem-rede ] || exit 6; printf 'https://github.com/openai/codex/releases/tag/rust-v%s' "\$(cat $T/nova)" ;;
  *codex/install.sh) [ ! -e $T/sem-rede ] || exit 6; cp $T/instala.sh "\$o" ;;
  *) exit 6 ;;
esac
SH
  cat > "$H/.local/bin/git" <<SH
#!/bin/bash
case "\$1" in
  ls-remote) [ ! -e $T/sem-tags ] || exit 1; sed 's|^|abc\trefs/tags/rust-v|' $T/tags; printf 'abc\trefs/tags/rust-v0.178.0-alpha.1\n' ;;
  clone) mkdir -p "\${*: -1}/skills/s"; echo x > "\${*: -1}/skills/s/SKILL.md" ;;
esac
SH
  printf '#!/bin/sh\nexit 0\n' | tee "$H/.local/bin/sudo" "$H/.local/bin/dpkg" >/dev/null; chmod +x "$H"/.local/bin/*
}
com_openbot() { mkdir -p "$H/Applications"; : > "$H/Applications/OpenBot-1-x86_64.AppImage"; }
falso() { mkdir -p "$1/bin"; cp "$T/codex.py" "$1/bin/codex"; chmod +x "$1/bin/codex"; }   # falso pasta: a versão sai do nome da pasta (x.y.z-...)
roda() { env -i HOME="$H" PATH="/usr/bin:/bin" LANG=C.UTF-8 BRITTO_TESTE_SEG=3 "${AMB[@]}" bash "$SCRIPT" --so codex </dev/null > "$T/saida" 2>&1; RC=$?; }
AMB=(SHELL=/bin/bash)
versao() { HOME=$H "$H/.local/bin/codex" --version | cut -d' ' -f2; }
PINO() { echo "$H/.config/environment.d/91-britto-codex.conf"; }; NOTA() { echo "$H/.local/state/britto/codex.txt"; }

echo "1. Computador onde tudo funciona (controle)"
casa; com_openbot; roda
confere "termina bem" [ "$RC" = 0 ]; confere "fica com a mais nova lançada" [ "$(versao)" = 0.176.0 ]
confere "entra como latest (segue se atualizando)" [ "$(cat "$T/baixadas")" = latest ]; confere "não mexe no OpenBot" [ ! -e "$(PINO)" ]

echo "2. A mais nova trava (SIGILL): usa a anterior"
casa; com_openbot; echo 0.176.0 > "$T/ruins"; roda
confere "só --version não pegaria a ruim" "$H/.codex/packages/standalone/releases/0.176.0-x/bin/codex" --version
confere "termina bem" [ "$RC" = 0 ]; confere "fica com a 0.175.0" [ "$(versao)" = 0.175.0 ]
confere "explica o motivo" grep -q 'Codex 0.176.0: travou (SIGILL' "$T/saida"
confere "não tenta tag ainda não lançada nem alfa" nega grep -qE '0\.177|0\.178' "$T/baixadas"
confere "OpenBot usa a que funciona" grep -q '^OPENBOT_CODEX_PATH=".*/0.175.0-x/bin/codex"$' "$(PINO)"
confere "arquivo só do usuário" [ "$(stat -c %a "$(PINO)")" = 600 ]
confere "anota a escolhida e a reprovada" [ "$(grep -cE '^(escolhida=0.175.0|reprovada=0.176.0)$' "$(NOTA)")" = 2 ]

echo "3. Rodar de novo não muda nada nem baixa a ruim outra vez"
: > "$T/baixadas"; antes=$(sha256sum "$(PINO)"); roda
confere "termina bem" [ "$RC" = 0 ]; confere "nada baixado" [ ! -s "$T/baixadas" ]; confere "mesma configuração" [ "$(sha256sum "$(PINO)")" = "$antes" ]

echo "4. Sai uma versão boa: atualiza e devolve o OpenBot"
echo 0.177.0 > "$T/nova"; roda
confere "fica com a 0.177.0" [ "$(versao)" = 0.177.0 ]; confere "volta a se atualizar (latest)" [ "$(tail -1 "$T/baixadas")" = latest ]; confere "desfaz o ajuste do OpenBot" [ ! -e "$(PINO)" ]

echo "5. Nenhuma versão funciona: diz que falhou e preserva a que estava"
casa; printf '%s\n' 0.176.0 0.175.0 0.174.0 > "$T/ruins"; echo 0.174.0 > "$T/nova"; roda; echo 0.176.0 > "$T/nova"; roda
confere "termina com erro" [ "$RC" = 1 ]; confere "diz o que ficou pendente" grep -q 'ficou pendente: Codex' "$T/saida"; confere "volta para a versão que estava" [ "$(versao)" = 0.174.0 ]

echo "6. Codex antigo demais por npm, com a ruim também baixada (o caso real)"
casa; com_openbot; echo 0.176.0 > "$T/ruins"; roda; falso "$H/.local/opt/compat/0.150.0-npm"; ln -sfn "$H/.local/opt/compat/0.150.0-npm/bin/codex" "$H/.local/bin/codex"; rm -rf "$H/.local/state"; falso "$H/.codex/packages/standalone/releases/0.176.0-x"
printf 'segredo' > "$H/.codex/auth.json"; roda
confere "termina bem com a 0.175.0" [ "$RC$(versao)" = 00.175.0 ]; confere "a do npm continua guardada" [ -x "$H/.local/opt/compat/0.150.0-npm/bin/codex" ]; confere "login intacto" [ "$(cat "$H/.codex/auth.json")" = segredo ]

echo "7. Codex instalado por fora que funciona: não troca"
casa; falso "$H/opt/0.170.0-npm"; ln -s "$H/opt/0.170.0-npm/bin/codex" "$H/.local/bin/codex"; roda
confere "mantém a 0.170.0 sem baixar nada" [ "$RC$(versao)$(cat "$T/baixadas")" = 00.170.0 ]

echo "8. O Codex do terminal funciona, mas o que o OpenBot baixou trava (precedência)"
casa; com_openbot; falso "$H/opt/0.170.0-npm"; ln -s "$H/opt/0.170.0-npm/bin/codex" "$H/.local/bin/codex"; echo 0.176.0 > "$T/ruins"
falso "$H/m/0.176.0-x"; mkdir -p "$H/.config/OpenBot/provider-runtimes/codex/linux-x64/0.176.0/bin"; ln -s "$H/m/0.176.0-x/bin/codex" "$H/.config/OpenBot/provider-runtimes/codex/linux-x64/0.176.0/bin/codex"; roda
confere "aponta o OpenBot para a do terminal" grep -q '0.170.0-npm/bin/codex"$' "$(PINO)"

echo "9. OPENBOT_CODEX_PATH que a pessoa já tinha"
casa; com_openbot; echo 0.176.0 > "$T/ruins"; falso "$H/meu/0.160.0-y"; AMB+=("OPENBOT_CODEX_PATH=$H/meu/0.160.0-y/bin/codex"); roda
confere "respeita quando funciona" [ "$RC" = 0 ]; confere "não grava por cima" [ ! -e "$(PINO)" ]
echo 0.160.0 >> "$T/ruins"; roda; confere "avisa quando não funciona" grep -q 'Codex no OpenBot' "$T/saida"; AMB=(SHELL=/bin/bash)

echo "10. Sem rede"
casa; roda; : > "$T/sem-rede"; : > "$T/baixadas"; roda
confere "mantém a instalada, testada" grep -q 'Codex 0.176.0 mantido' "$T/saida"
casa; : > "$T/sem-rede"; roda; confere "sem nada instalado, termina com erro" [ "$RC" = 1 ]

echo "11. Não responde (demora): não é o processador, não troca de versão"
casa; echo 0.176.0 > "$T/mudas"; roda
confere "termina com erro" [ "$RC" = 1 ]; confere "explica" grep -q 'demorou demais' "$T/saida"; confere "baixou só uma versão" [ "$(wc -l < "$T/baixadas")" = 1 ]

echo "12. Falha ao instalar uma versão: tenta a seguinte"
casa; echo 0.176.0 > "$T/quebra"; roda; confere "fica com a 0.175.0" [ "$RC$(versao)" = 00.175.0 ]
confere "não diz que a nova é incompatível" nega grep -q 'não funciona neste computador' "$T/saida"; confere "diz que ela não foi testada" grep -q 'não pôde ser testada' "$T/saida"

echo "13. A lista de versões não vem inteira: usa a reserva validada"
casa; echo 0.176.0 > "$T/ruins"; : > "$T/sem-tags"; roda; confere "fica com a 0.175.0" [ "$RC$(versao)" = 00.175.0 ]

echo "14. Nada funciona e o Codex era do npm: o atalho volta"
casa; printf '%s\n' 0.176.0 0.175.0 0.174.0 > "$T/ruins"; falso "$H/opt/0.150.0-npm"; ln -s "$H/opt/0.150.0-npm/bin/codex" "$H/.local/bin/codex"; roda
confere "termina com erro e o atalho de antes" [ "$RC$(readlink "$H/.local/bin/codex")" = "1$H/opt/0.150.0-npm/bin/codex" ]
mkdir -p "$H/.local/bin"; rm "$H/.local/bin/codex"; printf '#!/bin/sh\necho codex-cli 0.150.0\n' > "$H/.local/bin/codex"; chmod +x "$H/.local/bin/codex"; roda
confere "programa solto (não atalho) também volta" [ "$RC$(versao)" = 10.150.0 ]
rm -rf "$T"
echo; [ "$ERROS" = 0 ] && echo "✔ tudo certo" || { echo "✘ $ERROS falha(s)"; exit 1; }
