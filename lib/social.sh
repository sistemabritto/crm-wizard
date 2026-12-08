# shellcheck shell=bash
# Britto Wizard · add-ons de redes sociais (OpenReply/ManyLink e Postiz), credenciais e conexões.
S="$WIZ_DIR/social"
ST_OPENREPLY=britto_openreply
ST_POSTIZ=britto_postiz

confirmar_nao() { # confirmar_nao "Pergunta" (padrão N)
  local r; echo -en "  ${amarelo}$1${reset} ${cinza}[s/N]${reset}: "; read -r r
  [[ "$r" =~ ^[sSyY] ]]
}

host_valido() { [[ "$1" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]]; }
email_valido() { [[ "$1" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; }

travar() { # um comando por vez mexendo no .env e nas stacks
  exec 9>"$BASE/.wizard.lock" && flock -n 9 || { erro "outro comando do britto-wizard está rodando nesta VPS; espere ele terminar"; return 1; }
}

social_base() { # social_base arquivo.env palavra-de-outra-instalação
  travar || return 1
  if [ "$DRY" != 1 ]; then
    stack_existe pgvector || { erro "este add-on usa o banco do CRM (stack pgvector); instale o CRM primeiro"; return 1; }
    local outra; outra=$(docker service ls --format '{{.Name}}' | grep -iE "$2" | grep -v '^britto_' | head -3 | xargs)
    if [ -n "$outra" ]; then
      aviso "já existe outra instalação nesta VPS: $outra. O wizard não mexe nela e criaria uma segunda, vazia."
      confirmar_nao "Instalar uma segunda mesmo assim?" || return 1
    fi
  fi
  if [ "$DRY" != 1 ] && stack_existe "britto_${1%.env}"; then social_integro "$1" || return 1; fi   # já instalado: nunca gera senha nova
  mesclar_env "$S/images.env"; mesclar_env "$S/credenciais.env"; mesclar_env "$S/$1"; gerar_segredos
}

social_integro() { # social_integro arquivo.env: instalação existente com o .env completo? (não inventa senha nem abre o login)
  local l k; while IFS= read -r l; do
    k=${l%%=*}; [[ "$l" =~ ^[A-Z0-9_]+= ]] && [ "$k" != OPENREPLY_EMAIL_SERVER ] || continue
    l=$(env_get "$k"); [ -n "$l" ] && [[ "$l" != __GERAR* ]] || { erro "falta $k no $ENVF; nada foi alterado neste programa"; return 1; }
  done < "$S/$1"
}

perguntar_host() { # perguntar_host CHAVE "Pergunta" subdomínio
  local h atual; atual=$(env_get "$1"); [ -n "$atual" ] || atual="$3.$(env_get HOST_CRM | sed 's/^crm\.//')"
  perguntar h "$2" "$atual"; h=${h,,}
  host_valido "$h" || { erro "endereço inválido: use só o domínio, sem https:// (ex.: $atual)"; return 1; }
  if grep -E '^HOST_[A-Z_]+=' "$ENVF" | grep -v "^$1=" | cut -d= -f2- | grep -qxF "$h"; then erro "$h já é usado por outro programa desta VPS; escolha outro endereço"; return 1; fi
  checar_dns "$h"; env_set "$1" "$h"
}

criar_dono_db() { # criar_dono_db usuário senha banco...: usuário próprio, sem acesso aos bancos do CRM
  local c u=$1 p=$2 b d; shift 2; c=$(container_de pgvector_pgvector)
  [ -n "$c" ] || { erro "container do pgvector não encontrado"; return 1; }
  for b in "$@"; do
    d=$(docker exec "$c" psql -U postgres -tAc "select pg_get_userbyid(datdba) from pg_database where datname='$b'") || { erro "o banco não respondeu"; return 1; }
    [ -z "$d" ] || [ "$d" = "$u" ] || { erro "já existe um banco $b de outro dono; não mexi nele"; return 1; }
  done
  printf '%s\n' "SELECT 'CREATE ROLE $u LOGIN' WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='$u') \\gexec" "ALTER ROLE $u PASSWORD '$p';" \
    | docker exec -i "$c" psql -q -v ON_ERROR_STOP=1 -U postgres >/dev/null 2>>"$BASE/wizard.log" || { erro "não consegui criar o usuário $u no banco"; return 1; }
  for b in "$@"; do
    printf '%s\n' "SELECT 'CREATE DATABASE $b OWNER $u' WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname='$b') \\gexec" "REVOKE CONNECT ON DATABASE $b FROM PUBLIC;" \
      | docker exec -i "$c" psql -q -v ON_ERROR_STOP=1 -U postgres >/dev/null 2>>"$BASE/wizard.log" || { erro "não consegui criar o banco $b"; return 1; }
  done
  ok "banco próprio ($u)"
}

openreply_email() { # monta o endereço SMTP que o OpenReply usa, a partir do SMTP do CRM
  local url
  url=$(H=$(env_get SMTP_ADDRESS) P=$(env_get SMTP_PORT) U=$(env_get SMTP_USERNAME) W=$(env_get SMTP_PASSWORD) python3 -c '
import os
from urllib.parse import quote
h, p, u, w = (os.environ[k].strip() for k in "HPUW")
p = p or "587"
if h and u and w:
    print(("smtps" if p == "465" else "smtp") + f"://{quote(u, safe=str())}:{quote(w, safe=str())}@{h}:{p}" + ("" if p == "465" else "?requireTLS=true"))') || return 1
  env_set OPENREPLY_EMAIL_SERVER "$url"
}

openreply_saude() { curl -fsSk --noproxy '*' --resolve "$(env_get HOST_OPENREPLY):443:127.0.0.1" -o /dev/null --max-time 15 "https://$(env_get HOST_OPENREPLY)/api/health"; }

passo_openreply() {
  local e lista=() x
  cabecalho "Add-on · OpenReply / ManyLink (comentário do Instagram vira Direct)"
  social_base openreply.env 'openreply|manylink' || return 1
  perguntar_host HOST_OPENREPLY "Endereço do OpenReply" direct || return 1
  info "Só os e-mails desta lista conseguem entrar (separe por vírgula)."
  x=$(env_get OPENREPLY_ALLOWED_EMAILS); perguntar e "E-mails com acesso" "${x:-$(env_get ACME_EMAIL)}"
  e=${e// /}; IFS=, read -ra lista <<<"$e"; [ ${#lista[@]} -gt 0 ] || { erro "informe pelo menos um e-mail (lista vazia deixaria o login aberto)"; return 1; }
  for x in "${lista[@]}"; do email_valido "$x" || { erro "e-mail inválido: $x"; return 1; }; done
  env_set OPENREPLY_ALLOWED_EMAILS "$e" && openreply_email || return 1
  if [ "$DRY" = 1 ]; then deploy_portainer $ST_OPENREPLY "$S/stacks/openreply.yaml"; return; fi
  criar_dono_db bw_openreply "$(env_get OPENREPLY_DB_PASSWORD)" bw_openreply || return 1
  volumes_de "$S/stacks/openreply.yaml"
  deploy_portainer $ST_OPENREPLY "$S/stacks/openreply.yaml" || return 1
  esperar "OpenReply no ar (site, fila e envio)" 600 openreply_saude || { erro "veja: docker service logs ${ST_OPENREPLY}_bw-openreply-web"; return 1; }
  grep -qF "OpenReply: https://$(env_get HOST_OPENREPLY)" "$RESUMO" 2>/dev/null \
    || echo "OpenReply: https://$(env_get HOST_OPENREPLY)  (login por link no e-mail)" >> "$RESUMO"
  ok "OpenReply instalado: https://$(env_get HOST_OPENREPLY)"
  [ -n "$(env_get OPENREPLY_EMAIL_SERVER)" ] || aviso "falta o e-mail (SMTP): sem ele ninguém entra. Rode: britto-wizard credenciais email"
  [ -n "$(env_get INSTAGRAM_APP_ID)" ] || info "Próximo passo, ligar o Instagram: britto-wizard credenciais instagram"
}

postiz_dentro() { # postiz_dentro ping|registrar: fala com o Postiz por dentro do contêiner; imprime o código HTTP
  local c; c=$(container_de ${ST_POSTIZ}_bw-postiz-app); [ -n "$c" ] || return 1
  docker exec -i "$c" node -e '
const reg = process.argv[1] === "registrar";
const body = reg ? require("fs").readFileSync(0, "utf8") : undefined;
fetch("http://localhost:3000/auth/" + (reg ? "register" : "can-register"), { method: reg ? "POST" : "GET", body, headers: { "Content-Type": "application/json" }, signal: AbortSignal.timeout(30000) })
  .then((r) => { process.stdout.write(String(r.status)); process.exit(r.ok ? 0 : 1); }, () => { process.stdout.write("000"); process.exit(1); });' "$1"
}
postiz_dono() { docker exec -i "$(container_de pgvector_pgvector)" psql -U postgres -d bw_postiz -tA -v e="${1,,}" <<<'select count(*) from "User" where email = :'"'e'" 2>/dev/null; }
postiz_contas() { # número de contas (0 se o banco ainda está vazio); vazio = o banco não respondeu
  local c t; c=$(container_de pgvector_pgvector)
  t=$(docker exec "$c" psql -U postgres -d bw_postiz -tAc "select to_regclass('public.\"Organization\"') is not null" 2>/dev/null)
  case "$t" in f) echo 0 ;; t) docker exec "$c" psql -U postgres -d bw_postiz -tAc 'select count(*) from "Organization"' 2>/dev/null ;; esac
}
postiz_site() { curl -fsSk --noproxy '*' --resolve "$(env_get HOST_POSTIZ):443:127.0.0.1" -o /dev/null --max-time 15 "https://$(env_get HOST_POSTIZ)/auth/login"; }

postiz_do_resumo() { # retomada: a conta que existe é a última anotada no resumo?
  local e; e=$(awk '/^Postiz: /{f=1} f&&/usuário:/{e=$2; f=0} END{print e}' "$RESUMO" 2>/dev/null)
  [ -n "$e" ] && [ "$(postiz_contas)" = 1 ] && [ "$(postiz_dono "$e")" = 1 ]
}

passo_postiz() {
  local n email senha cod livre
  cabecalho "Add-on · Postiz (agenda e publica nas redes)"
  social_base postiz.env postiz || return 1
  livre=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "${livre:-0}" -lt 2300 ] && ! stack_existe $ST_POSTIZ; then
    aviso "o Postiz usa cerca de 1,7 GB de memória e esta VPS tem ${livre} MB livres"; confirmar_nao "Instalar mesmo assim?" || return 1
  fi
  perguntar_host HOST_POSTIZ "Endereço do Postiz" post || return 1
  if [ "$DRY" = 1 ]; then deploy_portainer $ST_POSTIZ "$S/stacks/postiz.yaml"; return; fi
  criar_dono_db bw_postiz "$(env_get POSTIZ_DB_PASSWORD)" bw_postiz bw_postiz_temporal bw_postiz_temporal_visibility || return 1
  volumes_de "$S/stacks/postiz.yaml"
  # Sem conta ainda? O endereço só fica público depois que o administrador existir (o 1º cadastro vira dono).
  n=$(postiz_contas); [[ "$n" =~ ^[0-9]+$ ]] || { erro "não consegui consultar as contas do Postiz; nada foi alterado"; return 1; }
  if [ "$n" = 0 ]; then
    env_set POSTIZ_PUBLICO false || return 1
    perguntar email "E-mail do administrador do Postiz" "$(env_get ACME_EMAIL)"; email=${email,,}
    email_valido "$email" || { erro "e-mail inválido; rode: britto-wizard addon postiz"; return 1; }
  fi
  deploy_portainer $ST_POSTIZ "$S/stacks/postiz.yaml" || return 1
  esperar "Postiz iniciando (a 1ª vez leva 3 a 6 min)" 900 postiz_dentro ping </dev/null || { erro "veja: docker service logs ${ST_POSTIZ}_bw-postiz-app"; return 1; }
  n=$(postiz_contas); [[ "$n" =~ ^[0-9]+$ ]] || { erro "não consegui consultar as contas do Postiz"; return 1; }
  if [ "$n" = 0 ]; then
    [ -n "${email:-}" ] || { erro "não consegui definir o administrador; rode: britto-wizard addon postiz"; return 1; }
    senha="$(openssl rand -hex 10)Aa1!"
    # A senha vai para o resumo antes do cadastro: se cair no meio, ela não se perde.
    { echo "Postiz: https://$(env_get HOST_POSTIZ)  ($(date "+%d/%m/%Y %H:%M"); vale a senha mais recente)"; echo "  usuário: $email"; echo "  senha:   $senha"; echo; } >> "$RESUMO" \
      && chmod 600 "$RESUMO" && grep -qF "  senha:   $senha" "$RESUMO" || { erro "não consegui gravar a senha em $RESUMO; o endereço continua fechado"; return 1; }
    cod=$(E="$email" P="$senha" O="$(env_get ORG_NAME)" python3 -c 'import json,os;o=os.environ["O"].strip();print(json.dumps({"email":os.environ["E"],"password":os.environ["P"],"provider":"LOCAL","company":o if len(o)>2 else "Meu Negócio"}))' | postiz_dentro registrar)
    [ "$cod" = 200 ] && [ "$(postiz_contas)" = 1 ] && [ "$(postiz_dono "$email")" = 1 ] || { erro "o Postiz recusou o cadastro (HTTP ${cod:-000}); o endereço continua fechado. Rode: britto-wizard addon postiz"; return 1; }
    ok "administrador do Postiz criado (senha em $RESUMO)"
  elif [ -n "${email:-}" ]; then   # não havia conta antes deste deploy e apareceu uma que o wizard não criou
    erro "apareceu uma conta no Postiz que o wizard não criou; o endereço continua fechado"; return 1
  elif [ "$(env_get POSTIZ_PUBLICO)" != true ] && ! postiz_do_resumo; then
    erro "a conta do Postiz não é a que o wizard criou; o endereço continua fechado"; return 1
  fi
  if [ "$(env_get POSTIZ_PUBLICO)" != true ]; then
    env_set POSTIZ_PUBLICO true && deploy_portainer $ST_POSTIZ "$S/stacks/postiz.yaml" || { env_set POSTIZ_PUBLICO false; return 1; }
  fi
  esperar "Postiz em https://$(env_get HOST_POSTIZ)" 300 postiz_site || return 1
  ok "Postiz instalado; novos cadastros fechados"
  info "Próximo passo, ligar as redes: britto-wizard credenciais"
}

## ------------------------------------------------------------------ credenciais
CREDS="email instagram facebook threads youtube tiktok linkedin x ia"
cred_def() { # preenche C_NOME, C_CAMPOS (CHAVE:rótulo, * = segredo) e C_USA (quem recebe)
  case "$1" in
    email)     C_NOME="E-mail (SMTP)";         C_USA="evocrm openreply"; C_CAMPOS=("SMTP_ADDRESS:Servidor SMTP" "SMTP_PORT:Porta" "SMTP_USERNAME:Usuário" "SMTP_PASSWORD:*Senha (Gmail: senha de app)" "MAILER_SENDER_EMAIL:E-mail remetente") ;;
    instagram) C_NOME="Instagram";             C_USA="openreply postiz"; C_CAMPOS=("INSTAGRAM_APP_ID:ID do app do Instagram" "INSTAGRAM_APP_SECRET:*Chave secreta do app do Instagram") ;;
    facebook)  C_NOME="Facebook (app da Meta)"; C_USA="openreply postiz"; C_CAMPOS=("FACEBOOK_APP_ID:ID do app da Meta" "FACEBOOK_APP_SECRET:*Chave secreta do app da Meta") ;;
    threads)   C_NOME="Threads";               C_USA="postiz"; C_CAMPOS=("THREADS_APP_ID:ID do app do Threads" "THREADS_APP_SECRET:*Chave secreta do app do Threads") ;;
    youtube)   C_NOME="YouTube (Google Cloud)"; C_USA="postiz"; C_CAMPOS=("YOUTUBE_CLIENT_ID:Client ID" "YOUTUBE_CLIENT_SECRET:*Client secret") ;;
    tiktok)    C_NOME="TikTok";                C_USA="postiz"; C_CAMPOS=("TIKTOK_CLIENT_ID:Client key" "TIKTOK_CLIENT_SECRET:*Client secret") ;;
    linkedin)  C_NOME="LinkedIn";              C_USA="postiz"; C_CAMPOS=("LINKEDIN_CLIENT_ID:Client ID" "LINKEDIN_CLIENT_SECRET:*Client secret") ;;
    x)         C_NOME="X (Twitter)";           C_USA="postiz"; C_CAMPOS=("X_API_KEY:API key" "X_API_SECRET:*API secret") ;;
    ia)        C_NOME="IA do Postiz (OpenAI)"; C_USA="postiz"; C_CAMPOS=("POSTIZ_OPENAI_API_KEY:*Chave da OpenAI") ;;
    *) return 1 ;;
  esac
}

cred_situacao() { # completo | falta
  local c; cred_def "$1"; for c in "${C_CAMPOS[@]}"; do [ -n "$(env_get "${c%%:*}")" ] || { echo falta; return; }; done; echo completo
}

cred_enderecos() { # o que colar no painel da rede
  local p o; p=$(env_get HOST_POSTIZ); o=$(env_get HOST_OPENREPLY)
  case "$1" in
    instagram)
      [ -n "$o" ] && { info "OpenReply · URL de redirecionamento: https://$o/api/instagram/callback"; info "OpenReply · Webhook: https://$o/api/webhook"
        info "OpenReply · Token de verificação do webhook: $(env_get OPENREPLY_WEBHOOK_TOKEN)"
        aviso "Cada app da Meta tem um só webhook: use um app para o OpenReply e outro para o Instagram do CRM."; }
      [ -n "$p" ] && info "Postiz · URL de redirecionamento: https://$p/integrations/social/instagram-standalone" ;;
    facebook) [ -n "$p" ] && { info "Postiz · URL de redirecionamento: https://$p/integrations/social/facebook"; info "Postiz · (Instagram pela página) https://$p/integrations/social/instagram"; } ;;
    threads|youtube|tiktok|linkedin|x) [ -n "$p" ] && info "Postiz · URL de redirecionamento: https://$p/integrations/social/$1" ;;
  esac
  return 0
}

cred_aplicar() { # cred_aplicar alvo...: reinicia só quem está instalado e usa a credencial
  local a falhou=0 D; D="$WIZ_DIR/crm/$(env_get BRITTO_CRM)"
  for a in "$@"; do
    case "$a" in
      evocrm)    stack_existe evocrm && { deploy_portainer evocrm "$D/stacks/evocrm.yaml" || falhou=1; } ;;
      openreply) stack_existe $ST_OPENREPLY && { { social_integro openreply.env && openreply_email && deploy_portainer $ST_OPENREPLY "$S/stacks/openreply.yaml"; } || falhou=1; } ;;
      postiz)    stack_existe $ST_POSTIZ && { { social_integro postiz.env && deploy_portainer $ST_POSTIZ "$S/stacks/postiz.yaml"; } || falhou=1; } ;;
    esac
  done
  return $falhou
}

credenciais() { # credenciais [grupo]
  local g=${1:-} i=1 c k r v mudou=0 lista; read -ra lista <<<"$CREDS"
  [ -f "$ENVF" ] || { erro "nada instalado ainda nesta VPS"; return 1; }
  travar || return 1
  mesclar_env "$S/credenciais.env"
  cabecalho "Credenciais"
  if [ -z "$g" ]; then
    for c in "${lista[@]}"; do
      cred_def "$c"
      if [ "$(cred_situacao "$c")" = completo ]; then r="${verde}✔ configurado${reset}"; else r="${cinza}falta${reset}"; fi
      echo -e "   ${verde}[$i]${reset} $C_NOME  $r  ${cinza}→ ${C_USA// /, }${reset}"; i=$((i + 1))
    done
    echo; info "WhatsApp, Instagram e Facebook do CRM e a chave de IA dos agentes ficam no painel do CRM (guias 02, 03 e 05)."
    echo; perguntar g "Qual configurar? (Enter sai)" ""; [ -n "$g" ] || return 0
    [[ "$g" =~ ^[1-9]$ ]] && g=${lista[$((g - 1))]:-}
  fi
  cred_def "$g" || { erro "opção inválida; use: $CREDS"; return 1; }
  info "$C_NOME: cole no painel da rede os endereços abaixo e traga as chaves de lá."
  cred_enderecos "$g"; echo
  info "Enter mantém o valor atual; um hífen (-) apaga. Segredos não aparecem na tela."
  for c in "${C_CAMPOS[@]}"; do
    k=${c%%:*}; r=${c#*:}
    if [[ "$r" == \** ]]; then
      echo -en "  ${amarelo}${r#\*}${reset} ${cinza}[$([ -n "$(env_get "$k")" ] && echo já configurado || echo vazio)]${reset}: "; IFS= read -rs v; echo
    else echo -en "  ${amarelo}$r${reset} ${cinza}[$(env_get "$k")]${reset}: "; IFS= read -r v; fi
    v=$(printf '%s' "$v" | tr -d '\000-\037\177' | sed -E 's/^ +//; s/ +$//')
    [ -n "$v" ] || continue; [ "$v" = - ] && v=""
    [ "$v" = "$(env_get "$k")" ] && continue
    env_set "$k" "$v" || return 1; mudou=1
  done
  if [ "$g" = email ] && [ -n "$(env_get MAILER_SENDER_EMAIL)" ]; then v=$(env_get MAILER_SENDER_EMAIL); env_set SMTP_DOMAIN "${v#*@}"; fi
  [ "$mudou" = 1 ] || info "nenhum valor novo; reaplicando o que está gravado"
  # shellcheck disable=SC2086
  cred_aplicar $C_USA || { erro "valores gravados, mas um serviço não atualizou. Rode de novo: britto-wizard credenciais $g"; return 1; }
  ok "$C_NOME: gravado e aplicado (o serviço leva até 5 min para voltar)"
}

## -------------------------------------------------------------------- conexões
conexoes() { # endereços para ligar o computador; nenhum segredo
  local m="" p="" o="" cmd
  stack_existe evocrm_mcp && m=$(env_get HOST_MCP); stack_existe $ST_POSTIZ && p=$(env_get HOST_POSTIZ); stack_existe $ST_OPENREPLY && o=$(env_get HOST_OPENREPLY)
  cabecalho "Conexões · do servidor para o seu computador"
  [ -n "${m:-}" ] && info "CRM (+ WhatsApp e Jornadas): https://$m/mcp   entra com a senha do conector (britto-wizard resumo)"
  [ -n "${p:-}" ] && info "Postiz:    https://$p/api/mcp   chave em Postiz › Settings › Public API"
  [ -n "${o:-}" ] && info "OpenReply: https://$o/api/mcp   chave em https://$o/integrations (vale até 90 dias; só leitura)"
  [ -n "${m:-}${p:-}${o:-}" ] || { aviso "nenhum conector instalado ainda"; return 1; }
  cmd="bash <(curl -fsSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local)"
  echo; info "No SEU COMPUTADOR (Ubuntu), rode:"; echo; echo "$cmd"; echo
  local d=${m#mcp.}
  if [ -n "${m:-}" ] && [ "$m" = "mcp.$d" ] && [[ "${p:-post.$d}" = "post.$d" && "${o:-direct.$d}" = "direct.$d" ]]; then info "Quando ele perguntar o domínio, responda: $d"
  else info "Você usou endereços próprios: acrescente no fim do comando:${m:+ --crm $m}${p:+ --postiz $p}${o:+ --openreply $o}"; fi
  info "Ele instala Claude Code, Codex, Cursor, OpenCode, Hermes, OpenBot e as skills, e já liga tudo nesta VPS."
}
