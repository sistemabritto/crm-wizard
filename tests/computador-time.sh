#!/usr/bin/env bash
# Skills e time do OpenBot pelo britto-local, com tudo de mentira (nada é baixado, nenhuma conta): bash tests/computador-time.sh
set -uo pipefail
RAIZ=$(cd "$(dirname "$0")/.." && pwd); SCRIPT=${SCRIPT:-$RAIZ/britto-local}; ERROS=0
certo() { echo "  ✔ $1"; }; ruim() { echo "  ✘ $1"; ERROS=$((ERROS + 1)); }
confere() { local d=$1; shift; if "$@" >/dev/null 2>&1; then certo "$d"; else ruim "$d"; fi; }
nega() { ! "$@"; }
PAGAS="expansao-comercial coach-wizard pre-venda pos-venda devops-wizard viral-copy-wizard vsl-wizard slides-wizard design-wizard identidade-wizard reels-mix-wizard postiz-wizard funil-wizard meta-ads-traffic-manager rastreamento-avancado site-trackeado"

casa() {
  [ -z "${T:-}" ] || rm -rf "$T"
  T=$(mktemp -d); H="$T/casa"; mkdir -p "$H/.local/bin" "$H/Downloads" "$H/Applications" "$T/p/skills"
  printf '#!/bin/sh\nexit 0\n' > "$H/Applications/OpenBot-1-x86_64.AppImage"; chmod +x "$H/Applications/OpenBot-1-x86_64.AppImage"
  for x in $PAGAS; do mkdir -p "$T/p/skills/$x"; printf -- '---\nname: %s\ndescription: Faz isto: aquilo, cor #0a0a0a e "aspas".\n---\ntexto: não mexer #aqui\n' "$x" > "$T/p/skills/$x/SKILL.md"; done
  mkdir -p "$T/p/skills/vsl-wizard/scripts"; printf '#!/bin/sh\n' > "$T/p/skills/vsl-wizard/scripts/x.sh"; chmod +x "$T/p/skills/vsl-wizard/scripts/x.sh"
  echo segredo > "$T/p/skills/vsl-wizard/.env"; echo x > "$T/p/skills/vsl-wizard/velho.zip"; ln -s /etc/hostname "$T/lnk"
  (cd "$T/p" && python3 -I -m zipfile -c "$T/pacote.zip" skills)
  printf '#!/bin/sh\nexit 6\n' > "$H/.local/bin/curl"
  cat > "$H/.local/bin/git" <<SH
#!/bin/bash
case "\$1" in clone) mkdir -p "\${*: -1}/skills"; cp -R "$RAIZ/skills/primeiros-passos" "$RAIZ/skills/radar-de-mercado" "\${*: -1}/skills/"; [ ! -f "$H/sem-radar" ] || rm -rf "\${*: -1}/skills/radar-de-mercado" ;; ls-remote) exit 1 ;; esac
SH
  printf '#!/bin/sh\nexit 0\n' | tee "$H/.local/bin/sudo" "$H/.local/bin/dpkg" "$H/.local/bin/systemctl" >/dev/null; chmod +x "$H"/.local/bin/*
}
roda() { env -i HOME="$H" PATH="/usr/bin:/bin" LANG=C.UTF-8 SHELL=/bin/bash bash "$SCRIPT" "$@" </dev/null > "$T/saida" 2>&1; RC=$?; }
tudo() { roda --so openbot --skills "$T/pacote.zip"; }
Z() { echo "$H/Downloads/time-britto-openbot.zip"; }
diz() { grep -qF -- "$1" "$T/saida"; }
agentes() { python3 -I -c 'import json,sys,zipfile; print(" ".join(a["key"] for a in json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"]))' "$(Z)"; }
banco() { # banco nome...: agentes que "já existem" no OpenBot
  mkdir -p "$H/.config/OpenBot"; python3 -I - "$H/.config/OpenBot/openbot.db" "$@" <<'PY'
import json, sqlite3, sys
b = sqlite3.connect(sys.argv[1]); b.execute("create table if not exists projection_agents (agent_json text)")
for n in sys.argv[2:]: b.execute("insert into projection_agents values (?)", (json.dumps({"name": n}),))
b.commit()
PY
}
regras() { # as regras do leitor do OpenBot 0.87 (agent-import-manifest, skill-package), reescritas aqui
  python3 -I - "$1" <<'PY'
import json, re, sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); nomes = z.namelist(); m = json.loads(z.read("openbot-import.json"))
assert m["format"] == "openbot-agent-import" and m["version"] == 1 and m["agents"]
assert len(set(nomes)) == len(nomes)
for n in nomes:
    f = n.split("/")[-1].lower()
    assert not n.startswith("/") and ".." not in n and not f.startswith(".env") and not re.search(r"private.*key|\.(zip|tar|tgz|gz|7z|rar)$", f), n
for a in m["agents"]:
    assert re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", a["key"])
    assert 0 < len(a["name"]) <= 80 and len(a["title"]) <= 120 and 0 < len(a["description"]) <= 2000, (a["key"], len(a["description"]))
    assert not a["routines"] and not a["memories"] and len(a["skills"]) <= 32
    for s in a["skills"]:
        assert s.startswith("agents/%s/" % a["key"])
        t = z.read(s + "/SKILL.md").decode(); c = re.match(r"^---\s*\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)", t)[1]
        for campo, lim in (("name", 80), ("description", 1024)):
            v = re.search("^%s: *(.*)$" % campo, c, re.M)[1]
            if v[0] == '"': v = json.loads(v)
            elif v[0] not in "'|>": assert ": " not in v and " #" not in v, (s, campo)
            assert 0 < len(v) <= lim
        dentro = [i for i in z.infolist() if i.filename.startswith(s + "/")]
        assert len(dentro) <= 200 and sum(i.file_size for i in dentro) <= 10485760
PY
}

echo "1. Computador novo, com as skills pagas"
casa; tudo
confere "termina bem" [ "$RC" = 0 ]
TODOS="britto copywriter editor-de-video designer social-media designer-de-funil gestor-de-trafego"
confere "7 agentes pagos no arquivo" [ "$(agentes)" = "$TODOS" ]
confere "nome, título e skills iguais aos do pacote do Muse, OpenBot e Grok Bot" python3 -I -c 'import json,sys,zipfile
T="""Britto|Gerente de Relacionamento com o Cliente|expansao-comercial coach-wizard pre-venda pos-venda
Copywriter|Textos e roteiros que vendem|viral-copy-wizard vsl-wizard identidade-wizard
Editor de Vídeo|Reels e anúncios em vídeo|reels-mix-wizard vsl-wizard
Designer|Carrossel, capa e thumbnail|design-wizard slides-wizard identidade-wizard
Social Media|Conteúdo e agenda das redes sociais|postiz-wizard viral-copy-wizard identidade-wizard
Designer de Funil|Funis, páginas de venda e sites|funil-wizard site-trackeado devops-wizard
Gestor de Tráfego|Anúncios e rastreamento|meta-ads-traffic-manager rastreamento-avancado"""
a=json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"]
assert ["%s|%s|%s" % (x["name"],x["title"]," ".join(s.split("/")[-1] for s in x["skills"][:-1])) for x in a]==T.split("\n")
assert all(x["skills"][-1].endswith("/primeiros-passos") for x in a)
assert not any(v in x["description"] for x in a for v in ("Tracker","Web Designer"))' "$(Z)"
confere "Linux, Mac e Windows usam a mesma lista" diff "$RAIZ/lib/time-portatil.py" <(awk 'f&&/^PY$/{exit} f; /"\$OPENBOT_BANCO" "\$central" <</{f=1}' "$RAIZ/britto-local")
confere "o arquivo segue as regras do OpenBot" regras "$(Z)"
confere "só o dono lê o arquivo" [ "$(stat -c %a "$(Z)")" = 600 ]
confere "sem sobra de arquivo temporário" nega compgen -G "$H/Downloads/.britto*"
confere "mostra as 18 skills" diz "Skills instaladas: 18"
confere "mostra o que cada skill faz" diz "roteiros, legendas e textos que vendem"
confere "Britto é o orquestrador, com a skill dele, sem o CRM e com o time na ponta da língua" python3 -I -c 'import json,sys,zipfile; a=json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"]; b=a[0]; assert b["title"]=="Gerente de Relacionamento com o Cliente" and b["skills"][0].endswith("/expansao-comercial") and not any(x.endswith("/crm-relacionamento") for x in b["skills"]) and all("- "+x["name"]+":" in b["description"] for x in a if x is not b) and "- Britto" not in b["description"]' "$(Z)"
confere "os agentes pagos recebem as regras comuns" python3 -I -c 'import json,sys,zipfile; a=json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"]; assert all("siga a skill primeiros-passos" in x["description"] for x in a)' "$(Z)"
confere "com o time pago, quem recebe é o Britto" diz "mande um oi para o Britto"
confere "diz onde importar" diz "Configurações do servidor › Importar"
confere "nada de texto para colar" [ ! -e "$H/Documents/OpenBot - montar meu time.txt" ]
confere "programa da skill continua executável" python3 -I -c 'import sys,zipfile; sys.exit(0 if zipfile.ZipFile(sys.argv[1]).getinfo("agents/copywriter/skills/vsl-wizard/scripts/x.sh").external_attr>>16 & 0o111 else 1)' "$(Z)"
confere "cabeçalho consertado só onde precisa" grep -qxF 'description: "Faz isto: aquilo, cor #0a0a0a e \"aspas\"."' "$H/.agents/skills/viral-copy-wizard/SKILL.md"
confere "resto da skill intacto" grep -qxF 'texto: não mexer #aqui' "$H/.agents/skills/viral-copy-wizard/SKILL.md"

echo "2. Rodar de novo"
tudo
confere "não troca skill igual" [ ! -e "$H/.agents/skills-antes-britto" ]
banco Radar Britto copywriter "Social Media"; tudo
confere "só entra quem falta" [ "$(agentes)" = "editor-de-video designer designer-de-funil gestor-de-trafego" ]
confere "e avisa que o Britto de antes não conhece os novos" diz "o Britto que você já tem não conhece os colegas novos"
banco "Financeiro e Jurídico" Coach DevOps "Mr Tracker" "Editor de Vídeo" "Web Designer" "Gestor de Tráfego"; tudo
confere "time antigo: só entra o Designer, sem repetir o Web Designer" [ "$(agentes)" = designer ]
confere "manda renomear o Web Designer" diz "o Web Designer agora se chama Designer de Funil"
confere "explica o Mr Tracker sem apagar" diz "o rastreamento agora é do Gestor de Tráfego"
banco Designer; tudo
confere "avisa sobre os papéis antigos e preserva os agentes" diz "Seus agentes antigos continuam no OpenBot"
confere "time completo: sem arquivo para importar" [ ! -e "$(Z)" ]
confere "e não manda importar" nega diz "Importar"
confere "diz que o time já está lá" diz "o time já está no OpenBot"
roda --status
confere "--status mostra skills e time" eval 'diz "Skills instaladas: 18" && diz "Time no OpenBot: Radar, Britto"'

echo meu > "$(Z)"; tudo
confere "arquivo da pessoa com o mesmo nome é guardado" grep -qx meu "$(Z)".antes-britto-*

echo "3. Só as grátis"
casa; roda --so openbot
confere "termina bem" [ "$RC" = 0 ]
confere "só o Radar" [ "$(agentes)" = radar ]
confere "só com a skill dele" python3 -I -c 'import json,sys,zipfile; a=json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"][0]; assert a["skills"]==["agents/radar/skills/radar-de-mercado"]' "$(Z)"
confere "fala com o Radar, e fala no singular" eval 'diz "mande um oi para o Radar" && diz "Time montado: 1 agente, já"'
confere "o CRM não aparece como faltando" nega diz crm-relacionamento
confere "no grátis, só as skills do Radar" eval '[ -f "$H/.agents/skills/radar-de-mercado/SKILL.md" ] && [ -f "$H/.agents/skills/primeiros-passos/SKILL.md" ] && [ ! -e "$H/.agents/skills/site-trackeado" ]'
mv "$(Z)" "$T/gratis.zip"; tudo
confere "comprou sem ter importado: vem o time todo e o site rastreado" eval '[ "$(agentes | wc -w)" = 7 ] && [ -f "$H/.agents/skills/site-trackeado/SKILL.md" ]'
casa; banco Britto "Web Designer"; roda --so openbot
confere "quem já tinha o Britto grátis ganha só o Radar" [ "$(agentes)" = radar ]
casa; roda --so openbot
confere "regras do OpenBot" regras "$(Z)"
confere "diz quais faltam" diz "ainda sem: expansao-comercial"

mkdir -p "$T/ws/.agents/skills/site-trackeado"; banco
python3 -I - "$H/.config/OpenBot/openbot.db" "$T/ws" <<'PY'
import json, sqlite3, sys
b = sqlite3.connect(sys.argv[1]); b.execute("insert into projection_agents values (?)", (json.dumps({"name": "Web Designer", "workspacePath": sys.argv[2]}),)); b.commit()
PY
tudo
confere "comprou depois: mostra as skills que faltam ao agente antigo" diz 'Web Designer: "Instale em você as skills de ~/.agents/skills: funil-wizard, devops-wizard, primeiros-passos"'

mkdir -p "$H/.agents/skills/crm-relacionamento"; printf -- '---\nname: crm-relacionamento\ndescription: x\n---\n' > "$H/.agents/skills/crm-relacionamento/SKILL.md"; roda --status
confere "quem já tem a skill do CRM continua vendo" diz "crm-relacionamento"

casa; roda --so openbot; mv "$(Z)" "$T/antigo.zip"; rm -rf "$H/.agents/skills/radar-de-mercado"; cp "$T/antigo.zip" "$(Z)"
touch "$H/sem-radar"; roda --so openbot; rm "$H/sem-radar"
confere "sem o Radar, o .zip de antes não fica para importar" [ ! -e "$(Z)" ]
cp "$T/antigo.zip" "$H/Downloads/meu.zip"; echo meu > "$(Z)"; touch "$H/sem-radar"; roda --so openbot; rm "$H/sem-radar"
confere "e o arquivo da pessoa continua lá" grep -qx meu "$(Z)"

casa; rm -rf "$H/.agents/skills/radar-de-mercado"; printf '#!/bin/sh\nprintf "%%s\\n" "$@" > "$HOME/claude-recebeu"\n' > "$H/.local/bin/claude"; chmod +x "$H/.local/bin/claude"
{ sed '/^if \[ "\$MODO" = menu \]; then/,$d' "$SCRIPT"; echo 'conversar radar oi; echo "rc=$?"'; echo '}'; } > "$T/conversar.sh"
env -i HOME="$H" PATH="$H/.local/bin:/usr/bin:/bin" LANG=C.UTF-8 BRITTO_SEM_MENU=1 bash "$T/conversar.sh" --so openbot </dev/null > "$T/saida" 2>&1
confere "instalação de antes do Radar: o menu busca a skill e abre a conversa" eval 'diz "rc=0" && [ -f "$H/.agents/skills/radar-de-mercado/SKILL.md" ] && grep -q "Você é o Radar" "$H/claude-recebeu"'

echo "4. CRM só no grau 4 (Central de Clientes)"
casa; mkdir -p "$T/p/skills/crm-relacionamento"; printf -- '---\nname: crm-relacionamento\ndescription: x\n---\n' > "$T/p/skills/crm-relacionamento/SKILL.md"; (cd "$T/p" && python3 -I -m zipfile -c "$T/pacote.zip" skills); tudo
britto_tem_crm() { python3 -I -c 'import json,sys,zipfile; a=json.loads(zipfile.ZipFile(sys.argv[1]).read("openbot-import.json"))["agents"]; b=[x for x in a if x["key"]=="britto"][0]; sys.exit(0 if "agents/britto/skills/crm-relacionamento" in b["skills"] else 1)' "$(Z)"; }
confere "a skill do CRM vem instalada" [ -f "$H/.agents/skills/crm-relacionamento/SKILL.md" ]
confere "mas sem o CRM configurado o Britto não a recebe" nega britto_tem_crm
mkdir -p "$H/.config/britto"; echo mcp.exemplo.com.br > "$H/.config/britto/central"; rm -f "$(Z)"; tudo
confere "com o CRM configurado, o Britto recebe a skill do CRM" eval 'britto_tem_crm && regras "$(Z)"'
casa; mkdir -p "$T/p/skills/crm-relacionamento"; printf -- '---\nname: crm-relacionamento\ndescription: x\n---\n' > "$T/p/skills/crm-relacionamento/SKILL.md"; (cd "$T/p" && python3 -I -m zipfile -c "$T/pacote.zip" skills)
mkdir -p "$H/.codex"; printf '[mcp_servers.crm]\nurl = "https://mcp.exemplo.com.br/mcp"\n' > "$H/.codex/config.toml"; tudo
confere "instalação antiga com o CRM já ligado no Codex: o Britto recebe a skill do CRM" britto_tem_crm
mkdir -p "$H/.config/britto"; echo mcp.exemplo.com.br > "$H/.config/britto/central"
banco Radar Britto; python3 -I - "$H/.config/OpenBot/openbot.db" "$T/ws2" <<'PY'
import json, sqlite3, sys
b = sqlite3.connect(sys.argv[1]); b.execute("update projection_agents set agent_json=? where agent_json like '%Britto%'", (json.dumps({"name": "Britto", "workspacePath": sys.argv[2]}),)); b.commit()
PY
mkdir -p "$T/ws2"; tudo
confere "quem já tinha o Britto ganha a frase com a skill do CRM" diz 'Britto: "Instale em você as skills de ~/.agents/skills: expansao-comercial, coach-wizard, pre-venda, pos-venda, crm-relacionamento, primeiros-passos"'

echo "5. Banco do OpenBot ilegível e computador sem OpenBot"
casa; mkdir -p "$H/.config/OpenBot"; echo lixo > "$H/.config/OpenBot/openbot.db"; tudo
confere "banco estranho: monta o time inteiro" [ "$(agentes | wc -w)" = 7 ]
confere "avisa que não deu para ver" diz "não consegui ver quem já está"
confere "e não mexe nele" [ "$(cat "$H/.config/OpenBot/openbot.db")" = lixo ]
casa; mkdir -p "$H/.agents/skills/viral-copy-wizard"; echo "sem cabeçalho" > "$T/p/skills/viral-copy-wizard/SKILL.md"; (cd "$T/p" && python3 -I -m zipfile -c "$T/pacote.zip" skills); tudo
confere "skill estragada fica fora e o resto segue" eval '[ "$(agentes | wc -w)" = 7 ] && diz "viral-copy-wizard ficou fora" && regras "$(Z)"'
casa; rm "$H"/Applications/*; roda --conectar
confere "sem OpenBot não cria arquivo" [ ! -e "$(Z)" ]

rm -rf "$T"; echo; [ "$ERROS" = 0 ] && echo "TUDO CERTO" || { echo "$ERROS erro(s)"; exit 1; }
