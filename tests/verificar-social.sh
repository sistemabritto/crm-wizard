#!/usr/bin/env bash
# Verifica OpenReply, Postiz, credenciais e conexões depois de instalados (GitHub Actions). Sai != 0 se algo falhar.
# SEGREDO = valor gravado por "credenciais instagram"; tem que chegar igual aos dois programas.
set -u
falhas=0
checa() { if eval "$2"; then echo "✔ $1"; else echo "✘ $1"; falhas=$((falhas + 1)); fi; }
code() { curl -sk -o /dev/null -w '%{http_code}' --max-time 30 "$@"; }
cont() { docker ps -q -f "name=^$1\." | head -1; }
P=https://post.teste.local O=https://direct.teste.local
env_do() { docker exec "$(cont "$1")" printenv "$2" 2>/dev/null; }
for i in $(seq 1 60); do   # "credenciais" reinicia os dois: espera os contêineres novos
  [ "$(env_do britto_postiz_bw-postiz-app INSTAGRAM_APP_SECRET)" = "$SEGREDO" ] && [ "$(env_do britto_openreply_bw-openreply-web INSTAGRAM_APP_SECRET)" = "$SEGREDO" ] \
    && [ "$(code $O/api/health)" = 200 ] && [ "$(code $P/api/auth/can-register)" = 200 ] && [ "$(code $P/auth/login)" = 200 ] && break
  sleep 10
done
checa "segredo do Instagram chegou igual no Postiz" '[ "$(env_do britto_postiz_bw-postiz-app INSTAGRAM_APP_SECRET)" = "$SEGREDO" ]'
checa "segredo do Instagram chegou igual no OpenReply" '[ "$(env_do britto_openreply_bw-openreply-web INSTAGRAM_APP_SECRET)" = "$SEGREDO" ]'
checa "OpenReply saudável (banco, fila e envio)" '[ "$(code $O/api/health)" = 200 ]'
checa "OpenReply: conector exige chave (401)" '[ "$(code -X POST -H "Content-Type: application/json" -d "{}" $O/api/mcp)" = 401 ]'
T=$(grep -m1 ^OPENREPLY_WEBHOOK_TOKEN= /opt/britto/.env | cut -d= -f2-)
checa "OpenReply: webhook aceita o token de verificação" '[ "$(curl -sk "$O/api/webhook?hub.mode=subscribe&hub.verify_token=$T&hub.challenge=4242")" = 4242 ]'
checa "OpenReply: agendador chama as rotinas" 'docker service logs britto_openreply_bw-openreply-cron 2>&1 | grep -q "scheduler started"'
checa "Postiz: página de login no ar" '[ "$(code $P/auth/login)" = 200 ]'
E=$(awk '/^Postiz: /{f=1} f&&/usuário:/{e=$2; f=0} END{print e}' /opt/britto/RESUMO.txt); S=$(awk '/^Postiz: /{f=1} f&&/senha:/{e=$2; f=0} END{print e}' /opt/britto/RESUMO.txt)
L=$(printf '{"email":"%s","password":"%s","provider":"LOCAL"}' "$E" "$S" | code -X POST -H 'Content-Type: application/json' --data-binary @- $P/api/auth/login)
checa "Postiz: administrador entra com a senha do resumo (veio $L)" '[ "$L" = 200 ]'
R=$(curl -sk --max-time 30 -X POST -H 'Content-Type: application/json' -d '{"email":"intruso@exemplo.com.br","password":"Intruso123!","provider":"LOCAL","company":"Intruso"}' $P/api/auth/register)
checa "Postiz: segundo cadastro recusado ($R)" '[[ "$R" == *"Registration is disabled"* ]]'
checa "Postiz: só uma conta" '[ "$(docker exec "$(cont pgvector_pgvector)" psql -U postgres -d bw_postiz -tAc "select count(*) from \"Organization\"")" = 1 ]'
TC=$(cont britto_postiz_bw-postiz-temporal); t() { docker exec "$TC" temporal "$@" --address bw-postiz-temporal:7233 2>&1; }
A=$(t operator search-attribute list)
checa "Temporal do Postiz tem postId e organizationId" 'grep -q postId <<<"$A" && grep -q organizationId <<<"$A"'
W=$(t workflow list --query 'postId="abc" AND ExecutionStatus="Running"'); rc=$?
checa "Temporal do Postiz aceita a busca por postId" '[ $rc = 0 ]'; [ $rc = 0 ] || echo "$W" | head -3
t workflow list | head -8
echo "== memória"; docker stats --no-stream --format '{{.MemUsage}} {{.Name}}' | grep britto_ | cut -c1-90
X=$(docker exec -e PGPASSWORD="$(grep -m1 ^POSTIZ_DB_PASSWORD= /opt/britto/.env | cut -d= -f2-)" "$(cont pgvector_pgvector)" psql -h pgvector -U bw_postiz -d evocrm -tAc 'select count(*) from users' 2>&1)
checa "usuário do Postiz não lê os dados do CRM" 'grep -q "permission denied" <<<"$X"'
C=$(TERM=dumb britto-wizard conexoes 2>&1)
checa "conexoes mostra os três endereços" 'grep -q "britto-local) --crm mcp.teste.local --postiz post.teste.local --openreply direct.teste.local" <<<"$C"'
checa ".env continua 600" '[ "$(stat -c %a /opt/britto/.env)" = 600 ]'
echo "== resultado: $falhas falha(s)"; exit "$falhas"
