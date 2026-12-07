# evo-britto-crm no Britto Wizard

O CRM que roda na Sistema Britto, empacotado para instalar do zero numa VPS Ubuntu 24.04. É o padrão do wizard desde 07/12/2026 (substitui o evo-jud-crm no menu).

**Núcleo grátis:** CRM + WhatsApp (Evolution Go) + conector MCP 1.0 (Claude, ChatGPT/Codex). Todo o resto é add-on: `britto-wizard addon`.

| Stack | Arquivo | Serviços |
|---|---|---|
| traefik | `../../infra/traefik-portainer.yaml` | Traefik, Portainer, agente |
| pgvector | `stacks/pgvector.yaml` | banco do CRM (`evocrm`, `evo_campaign`) |
| postgres | `stacks/postgres.yaml` | banco do WhatsApp |
| evocrm | `stacks/evocrm.yaml` | gateway, auth, crm (evo-britto-crm-api), sidekiqs, core, processor (+ patch de áudio), bot runtime, tela (evo-britto-crm-web), redis, clickhouse, rabbitmq, evoflow |
| evolution_go | `stacks/evolution-go.yaml` | evogo-jud |
| evocrm_mcp | `stacks/evocrm-mcp.yaml` | conector MCP 1.0.0 |
| docuseal | `stacks/docuseal.yaml` | add-on: assinatura eletrônica |
| evoflow_jornadas | `stacks/evoflow-jornadas.yaml` | add-on: Jornadas e Campanhas executando (8 GB+ de RAM) |

## Versões (`images.env`)

As mesmas da produção da Sistema Britto em 07/12/2026, fixadas por digest:

| Peça | Versão | Código |
|---|---|---|
| API do CRM | `excarplex/evo-britto-crm-api:a1e21e5` | [evo-jud-crm-api, branch nb/evo-britto-crm](https://github.com/sistemabritto/evo-jud-crm-api/tree/nb/evo-britto-crm) |
| Tela do CRM | `excarplex/evo-britto-crm-web:f8bc42c` | [evo-jud-crm](https://github.com/sistemabritto/evo-jud-crm) |
| Evo Flow (Jornadas) | `excarplex/evo-flow-community:e3070ea` | [evo-flow-community](https://github.com/sistemabritto/evo-flow-community) |
| WhatsApp | `excarplex/evogo-jud:7e6bded` | [evogo-jud](https://github.com/sistemabritto/evogo-jud) |
| Conector MCP | `ghcr.io/sistemabritto/evocrm-mcp:1.0.0` | [evocrm-mcp](https://github.com/sistemabritto/evocrm-mcp) |

Para levar uma VPS já instalada para as versões desta pasta: `britto-wizard atualizar` (não pergunta nada e não apaga dados).

## Rodar de novo

O wizard pode rodar quantas vezes for preciso: pula o Portainer, o CRM, o DocuSeal e as Jornadas que já existem, mantém a senha do conector MCP e não duplica nada do add-on funil. O teste automático (`.github/workflows/teste-instalacao.yml`) roda a instalação duas vezes seguidas e compara os dados.
