#!/usr/bin/env bash
# Verificação pós-instalação do evo-britto-crm (usada no GitHub Actions). Sai != 0 se algo falhar.
# VERIFICAR_FUNIL=1 confere o add-on funil; COMPARAR_COM=arquivo.json confere que nada duplicou.
set -u
falhas=0
checa() { if eval "$2"; then echo "✔ $1"; else echo "✘ $1"; falhas=$((falhas + 1)); fi; }
code() { curl -sk -o /dev/null -w '%{http_code}' --max-time 20 "$@"; }

echo "== aguardando estabilizar (até 20 min)"; estavel=nao; n=0
for i in $(seq 1 120); do
  fora=$(docker service ls --format '{{.Replicas}} {{.Name}}' | awk '{split($1,a,"/"); if (a[1]!=a[2]) print $2}')
  trocando=$(docker service inspect $(docker service ls -q) --format '{{if .UpdateStatus}}{{.UpdateStatus.State}}{{end}}' | grep -cE "updating|rollback_started")   # deploy ainda trocando contêiner
  [ -z "$fora" ] && [ "$trocando" = 0 ] && [ "$(code https://api-crm.teste.local/health)" = 200 ] && n=$((n + 1)) || n=0
  [ "$n" -ge 3 ] && { estavel=sim; break; }; sleep 10   # 3 leituras seguidas: o Swarm demora a marcar uma troca pendente
done
echo "== serviços"; docker service ls --format '{{.Replicas}} {{.Name}}' | sort -k2
for i in $(seq 1 12); do   # um serviço reiniciando na hora da conferência ganha até 2 min
  fora=$(docker service ls --format '{{.Replicas}} {{.Name}}' | awk '{split($1,a,"/"); if (a[1]!=a[2]) print $2}')
  [ -z "$fora" ] && break; sleep 10
done
for s in $fora; do echo "   histórico de $s:"; docker service ps "$s" --no-trunc --format '     {{.Name}} {{.DesiredState}} {{.CurrentState}} {{.Error}}' | head -5; done
checa "serviços estáveis, sem deploy nem rollback em andamento" '[ "$estavel" = sim ]'
checa "todos os serviços com réplicas completas (${fora:-nenhum fora})" '[ -z "$fora" ]'

echo "== endereços"
checa "API do CRM /health = 200" '[ "$(code https://api-crm.teste.local/health)" = 200 ]'
P=$(code https://crm.teste.local/)
checa "painel do CRM = 200 (veio $P)" '[ "$P" = 200 ]'
checa "Portainer = 200" '[ "$(code https://portainer.teste.local/)" = 200 ]'
checa "Evolution Go /server/ok = 200" '[ "$(code https://whatsapp.teste.local/server/ok)" = 200 ]'
for i in 1 2 3; do MC=$(code -X POST https://mcp.teste.local/mcp); [[ "$MC" =~ ^40[13]$ ]] && break; sleep 10; done
checa "conector MCP responde e exige login (401/403, veio $MC)" '[[ "$MC" =~ ^40[13]$ ]]'
[[ "$MC" =~ ^40[13]$ ]] || docker service ps evocrm_mcp_mcp --no-trunc --format '   {{.CurrentState}} {{.Error}}' 2>/dev/null | head -3
for i in $(seq 1 18); do DS=$(code https://assinatura.teste.local/); [[ "$DS" =~ ^(200|302)$ ]] && break; sleep 10; done   # 1ª subida: até 3 min
checa "DocuSeal no ar (200/302, veio $DS)" '[[ "$DS" =~ ^(200|302)$ ]]'
# o token que vale é o segredo montado no conector (a imagem não tem shell, mas tem node)
M=$(docker ps -q -f name=^evocrm_mcp_mcp\\. | head -1)
A=$(docker ps -q -f name=^evocrm_evocrm_auth\\. | head -1)
TOK=$( [ -n "$M" ] && docker exec "$M" node -e 'process.stdout.write(require("fs").readFileSync("/run/secrets/britto_mcp_crm_token","utf8"))' 2>/dev/null )
R=$(code -H "api_access_token: $TOK" https://api-crm.teste.local/api/v1/contacts)
checa "token do conector (${#TOK} caracteres) autentica na API do CRM (contatos = 200, veio $R)" '[ "$R" = 200 ]'
if [ "$R" != 200 ]; then   # diagnóstico sem expor o token
  echo "   resposta: $(curl -sk --max-time 20 -H "api_access_token: $TOK" https://api-crm.teste.local/api/v1/contacts | head -c 400)"
  echo "t=AccessToken.find_by(name: 'Conector MCP'); u=t&.owner; puts({escopos: t&.scopes.to_s.split(',').size, contacts_read: t&.has_scope?('contacts.read'), dono_tipo: t&.owner_type, papeis: (u.respond_to?(:user_roles) ? u.user_roles.map { |r| r.role&.key } : '-'), usuarios: User.count, chaves: (ResourceActionsConfig.all_permission_keys.size rescue 'erro')}.to_json)" > /tmp/d.rb
  docker cp /tmp/d.rb "$A:/tmp/d.rb" >/dev/null 2>&1 || echo "   (não consegui copiar o diagnóstico para o serviço de login)"; rm -f /tmp/d.rb
  echo "   no login: $(docker exec "$A" bundle exec rails runner /tmp/d.rb 2>&1 | tail -1 | head -c 400)"
  echo "   log do CRM: $(docker service logs --tail 300 evocrm_evocrm_crm 2>&1 | grep -iE 'contacts|forbidden|403|permission' | grep -viE 'token|secret|password' | tail -5 | cut -c1-250)"
fi
unset TOK
checa "cadastro público FECHADO (register = 403)" '[ "$(code -X POST -H "Content-Type: application/json" -d "{}" https://api-crm.teste.local/api/v1/auth/register)" = 403 ]'

echo "== dados do CRM"
cat > /tmp/v.rb <<'RB'
P = ['Comercial', 'Pós-venda']
L = %w[chip-prospeccao chip-comercial chip-pos-venda lead-quente lead-morno lead-frio aguardando-retorno bot-pausado prioridade-humano equipe opt-out origem-meta origem-google origem-site origem-instagram origem-indicacao]
A = %w[servico_interesse prazo_necessidade decisor temperatura ultima_compra intervalo_recompra_dias optin_em nao_contatar]
puts({ usuarios: User.where("type IS NULL OR type <> 'AgentBot'").count, pipelines: Pipeline.where(name: P).count,
       pipelines_total: Pipeline.count,
       etapas: PipelineStage.joins(:pipeline).where(pipelines: { name: P }).count, etiquetas: Label.where(title: L).count,
       etiquetas_total: Label.count,
       campos: CustomAttributeDefinition.where(attribute_key: A).count,
       macros: Macro.where(name: ['Assumir atendimento', 'Encerrar atendimento']).count,
       automacoes: AutomationRule.where(name: 'Opt-out · Sair/Parar').count,
       evolution_go_url: GlobalConfigService.load('EVOLUTION_GO_API_URL', nil).present? && GlobalConfigService.load('EVOLUTION_GO_ADMIN_SECRET', nil).present?,
       tracking_reuniao: GlobalConfigService.load('TRACKING_STAGE_MEETING_IDS', nil).present?,
       whatsapp: GlobalConfigService.load('TRACKING_WHATSAPP_NUMBER', nil),
       rastreamento: defined?(Tracking::Config).present?,
       cadastro: ENV['ENABLE_ACCOUNT_SIGNUP'] }.to_json)
RB
J=""   # o CRM pode estar trocando de contêiner (deploy recente): procura o atual a cada tentativa, até 5 min
for i in $(seq 1 15); do
  C=$(docker ps -q -f name=^evocrm_evocrm_crm\\. | head -1)
  [ -n "$C" ] && docker cp /tmp/v.rb "$C:/tmp/v.rb" >/dev/null 2>&1 && J=$(docker exec "$C" bundle exec rails runner /tmp/v.rb 2>/tmp/v.err | tail -1)
  [[ "$J" == "{"* ]] && break
  echo "   tentativa $i sem resposta do CRM: $(tail -1 /tmp/v.err 2>/dev/null | cut -c1-200)"; J=""; sleep 20
done
echo "$J"
echo "$J" > /tmp/britto-dados.json
v() { python3 -c "import json,sys;print(json.loads(sys.argv[1]).get(sys.argv[2]))" "$J" "$1"; }
checa "admin criado pelo wizard (>=1 usuário)" '[ "$(v usuarios)" -ge 1 ]'
checa "Evolution Go configurado no CRM (URL e chave)" '[ "$(v evolution_go_url)" = True ]'
checa "ENABLE_ACCOUNT_SIGNUP=false no CRM" '[ "$(v cadastro)" = false ]'
if [ "${VERIFICAR_FUNIL:-0}" = 1 ]; then
  checa "add-on funil: 2 pipelines" '[ "$(v pipelines)" = 2 ]'
  checa "add-on funil: 14 etapas (8 + 6)" '[ "$(v etapas)" = 14 ]'
  checa "add-on funil: 16 etiquetas" '[ "$(v etiquetas)" = 16 ]'
  checa "add-on funil: 8 campos" '[ "$(v campos)" = 8 ]'
  checa "add-on funil: macros (2) e automação de opt-out (1)" '[ "$(v macros)" = 2 ] && [ "$(v automacoes)" = 1 ]'
  if [ "$(v rastreamento)" = True ]; then   # só nos CRMs com o módulo de rastreamento
    checa "add-on funil: etapa de reunião no tracking" '[ "$(v tracking_reuniao)" = True ]'
    checa "add-on funil: WhatsApp do tracking gravado" '[ "$(v whatsapp)" = 5500000000000 ]'
  else echo "· CRM sem módulo de rastreamento: funil sem WhatsApp e agenda (esperado)"; fi
else
  checa "núcleo sem funil pronto (o workshop monta pelo prompt)" '[ "$(v pipelines)" = 0 ]'
fi
if [ -n "${COMPARAR_COM:-}" ]; then
  [ -f "$COMPARAR_COM" ] || { echo "✘ COMPARAR_COM aponta para um arquivo que não existe: $COMPARAR_COM"; exit 1; }
  checa "rodar de novo não duplicou nada (mesmos números)" '[ "$(cat "$COMPARAR_COM")" = "$J" ]'
fi

echo "== arquivos"
checa ".env com permissão 600" '[ "$(stat -c %a /opt/britto/.env)" = 600 ]'
checa "RESUMO com permissão 600" '[ "$(stat -c %a /opt/britto/RESUMO.txt)" = 600 ]'
checa "nenhum segredo sem gerar" '! grep -q __GERAR /opt/britto/.env'
checa "comando britto-wizard instalado" 'command -v britto-wizard >/dev/null'
checa "imagens do CRM = as fixadas no wizard" '[ "$(docker service inspect evocrm_evocrm_crm --format "{{.Spec.TaskTemplate.ContainerSpec.Image}}")" = "$(grep -m1 ^IMG_CRM= /opt/britto/.env | cut -d= -f2-)" ]'
checa "conector MCP na versão 1.0.0" 'docker service inspect evocrm_mcp_mcp --format "{{.Spec.TaskTemplate.ContainerSpec.Image}}" | grep -q evocrm-mcp:1.0.0' 

echo "== resultado: $falhas falha(s)"; exit "$falhas"
