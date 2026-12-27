<p align="center"><img src="assets/logo-terminal.png" alt="Britto Wizard: escudo SB e SISTEMA BRITTO no terminal" width="820"></p>

# Britto Wizard

Instalador do **evo-britto-crm**: CRM com WhatsApp, agentes de IA, funil de tráfego e conector MCP, em uma VPS **Ubuntu 26.04** (o 24.04 também serve). **Núcleo grátis:** CRM + WhatsApp + MCP. O resto entra como **add-on**.

Fork do [SetupOrion](https://github.com/oriondesign2015/SetupOrion) (MIT) da **OrionDesign**: a estrutura, o Traefik + Portainer e o deploy de stacks pela API do Portainer vêm de lá. Os scripts originais (`Setup`, `SetupOrion`, `README-SetupOrion.md`) continuam neste repositório e seguem sincronizados. Créditos à OrionDesign.

## Instalar
```bash
sudo -i
bash <(curl -sSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto)
```
O wizard abre com a logo do Sistema Britto, atualiza o servidor e instala as dependências, Docker e Swarm. Depois abre o menu: com as setas, Enter em **Instalar ou continuar** e ele segue sozinho pelos passos (`britto-wizard instalar` vai direto):

1. **Traefik + Portainer**, com HTTPS automático e admin criado sozinho.
2. **CRM:** `evo-britto-crm` (serviços, infoprodutos e quem vende pelo WhatsApp). O `evo-jud-crm` saiu do menu em 07/12/2026; as instalações jurídicas que já existem continuam funcionando com `britto-wizard`.
3. **Instalação:** bancos, CRM completo, WhatsApp, **primeira conta** e fechamento do cadastro público.
4. **Conector MCP 1.0** (Claude, ChatGPT/Codex), parte do núcleo.
5. **Add-ons (opcionais):** DocuSeal e Jornadas executando, perguntados no fim; o resto por comando.

| Add-on | O que faz | Como instalar |
|---|---|---|
| `funil` | Pipelines das 9 fases da conversa (Comercial 1 a 6, Pós-venda 7 a 9), etiquetas dos 3 chips e de origem, campos, macros e opt-out (WhatsApp e agenda do funil de tráfego só no CRM com o módulo de rastreamento). No workshop a IA monta isso pelo prompt; o add-on é para quem quer pronto. | `britto-wizard addon funil` |
| `jornadas` | Jornadas e Campanhas executando (Kafka + Temporal) | `britto-wizard addon jornadas` |
| `openreply` (ou `manylink`) | Comentário do Instagram vira Direct automático | `britto-wizard addon openreply` |
| `postiz` | Agenda e publica nas redes sociais (~1,7 GB de RAM) | `britto-wizard addon postiz` |
| `docuseal` | Assinatura eletrônica | `britto-wizard addon docuseal` |
| pacote `.zip` | Add-on recebido na área de acesso (ex.: agentes SDR e pós-venda) | `britto-wizard addon /caminho/pacote.zip` |

**Ligar as credenciais:** `britto-wizard credenciais` mostra o que falta (e-mail, Instagram, Facebook, YouTube, TikTok...), dá os endereços para colar em cada rede e aplica as chaves ([guia 10](docs/10-redes-sociais.md)).

**Seu computador:** `britto-wizard conexoes` mostra o comando que instala Claude Code, Codex, Cursor, OpenCode, Hermes, OpenBot e as skills no Ubuntu, já ligados ao CRM, Postiz e OpenReply ([guia 11](docs/11-seu-computador.md)).

Depois: `britto-wizard status | atualizar | mcp | fechar | addon | credenciais | conexoes | resumo`. Para validar sem instalar: `BRITTO_DRY_RUN=1 britto-wizard`. **Pode rodar de novo** quantas vezes quiser: o que já existe é pulado e a senha do MCP é mantida (troca: `britto-wizard mcp --nova-senha`).

**Atualizar versões.** Rodar o wizard de novo não troca as imagens de uma instalação existente (inclusive instalações jurídicas antigas, que seguem no MCP 0.8 e no template jurídico). Para levar tudo às versões fixadas nesta versão do wizard, use `britto-wizard atualizar`: ele guarda uma cópia do `.env` ao lado, aplica as imagens e avisa se alguma stack falhar.

**Add-ons de terceiros.** Só os add-ons que vêm no wizard podem mexer no CRM (template). Um zip externo instala prompts; um zip de skills é para o computador do aluno, não para a VPS.

**VPS:** 4 vCPU, 8 GB de RAM e 80 GB de disco. Funciona em CPU **sem AVX2**, como os Xeon E3 v2 da Database Mart, porque as versões estão fixadas por digest (`crm/*/images.env`). As do evo-britto-crm são as mesmas da produção da Sistema Britto ([detalhes](crm/evo-britto-crm/README.md)).

## Testes
- **Instalação completa do evo-britto-crm (07/12/2026):** VM Ubuntu 24.04 limpa do GitHub, pelo comando oficial: servidor, Traefik, Portainer, bancos, CRM, WhatsApp, MCP, DocuSeal e Jornadas no ar; add-on funil aplicado duas vezes e wizard rodado de novo sem duplicar nada nem trocar a senha do MCP. Certificado HTTPS real, QR Code do WhatsApp e login do MCP no Claude dependem de domínio e celular de verdade e ficam fora desse teste.
- **Redes sociais e computador (08/12/2026):** na mesma VM, OpenReply e Postiz instalados duas vezes, credencial aplicada nos dois e segundo cadastro recusado; em outra VM limpa, `britto-local` instalou os seis programas e não mudou nada na segunda vez. Ficam fora: publicar post, enviar Direct e entrar nas contas, que dependem de credenciais reais.
- **Template jurídico:** aplicado num CRM real dentro de uma transação desfeita, sem deixar registro.
- **Skill do site:** gerado, testado no Chrome (código G/Meta, contagem de cliques) e publicado em repositório privado de exemplo.
- **Ativação do Evolution Go:** numa instalação nova, ative uma vez em `https://whatsapp.seudominio/manager`. Antes disso a API responde `LICENSE_REQUIRED` (guia 02).

## Teste automático
O workflow [`teste-instalacao`](.github/workflows/teste-instalacao.yml) roda a instalação **completa** do evo-britto-crm numa VM Ubuntu 24.04 descartável do GitHub, aplica o add-on funil e roda o wizard **de novo** para provar que nada quebra nem duplica. Ele usa o comando oficial e [respostas pré-definidas](tests/respostas-completo.txt). Depois, [`tests/verificar.sh`](tests/verificar.sh) confere:
- os serviços;
- as rotas HTTPS;
- o cadastro público fechado;
- o template aplicado;
- as permissões dos arquivos.

Para rodar: aba **Actions › teste-instalacao › Run workflow**.

## O que vem no evo-jud-crm
| Componente | Repositório / imagem |
|---|---|
| API do CRM (tracking, automações, pipelines) | [sistemabritto/evo-jud-crm-api](https://github.com/sistemabritto/evo-jud-crm-api) |
| Painel do CRM (Tráfego, Tracking, Dashboard Apps) | [sistemabritto/evo-jud-crm](https://github.com/sistemabritto/evo-jud-crm) |
| WhatsApp (pool compartilhado, vídeo, histórico) | [sistemabritto/evogo-jud](https://github.com/sistemabritto/evogo-jud) |
| Conector MCP (OAuth, funil, Asaas, DocuSeal, monitor jurídico) | [sistemabritto/evocrm-mcp](https://github.com/sistemabritto/evocrm-mcp) |
| Auth, core, processor, gateway, bot runtime, evoflow | imagens oficiais da Evolution Foundation, fixadas por digest |
| Patch do processor (áudio e anexos sem legenda nos agentes) | `crm/evo-jud-crm/processor-patch/` |
| DocuSeal, pgvector, Postgres, Redis, ClickHouse 26.3, RabbitMQ | imagens oficiais, fixadas |

## Materiais
[`docs/`](docs/README.md) traz os guias:
- conexões de WhatsApp, Instagram, Facebook e Gmail;
- agentes de IA, ações de inatividade, jornadas com gatilho de pipeline e campanhas;
- MCP no Claude Code e no Codex;
- tokens de pixel, API de Conversões e Google Ads para o painel `/trafego`.

A skill `site-trackeado`, do pacote pago, cria o site no GitHub já rastreado ([o que ela faz](docs/09-site-trackeado.md)).

## Estrutura
```
britto                     comando de entrada (curl)
britto-local               comando de entrada do computador (Ubuntu)
BrittoWizard               o wizard (TUI)
lib/                       logo ASCII e helper do Portainer
infra/                     Traefik + Portainer
social/                    OpenReply e Postiz: stacks, imagens e credenciais
crm/evo-jud-crm/           stacks, imagens, env.example, templates/, processor-patch/
docs/                      materiais
skills/                    skills grátis (Radar e primeiros passos)
```
Para um nicho novo, crie `crm/evo-<nicho>-crm/` com o mesmo formato e ative-o na lista `CRMS` do `BrittoWizard`.

## Licença
MIT, igual ao SetupOrion. Mantenha os créditos à OrionDesign e ao Sistema Britto.

## Time no seu computador

Instale com `wget -nv -O- https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local | bash`. Depois abra `britto` e escolha **Já comprei: ativar** para informar a chave. No grátis, o Radar ajuda a começar.

| Agente | Faz | Skills |
|---|---|---|
| Diretor de Arte | manual de identidade, ensaio dirigido, capas e carrosséis | design-wizard, slides-wizard, identidade-wizard |
| Estrategista de Funil | funil, conta do anúncio, páginas de venda, site e hospedagem | funil-wizard, site-trackeado, devops-wizard |
| Copywriter | posicionamento, perfil, textos e roteiros | viral-copy-wizard, vsl-wizard, identidade-wizard |
| Videomaker | roteiro de gravação, Reels e vídeos de oferta | reels-mix-wizard, vsl-wizard |
| Social Media | pauta, legendas e agenda das redes | postiz-wizard, viral-copy-wizard, identidade-wizard |
| Gestor de Tráfego | anúncios e rastreamento, inclusive WhatsApp | meta-ads-traffic-manager, rastreamento-avancado |
| Gerente de Relacionamento | clientes antes e depois da compra, CRM e coordenação do time | expansao-comercial, coach-wizard, pre-venda, pos-venda, crm-relacionamento |

Veja a [instalação e importação do time](docs/11-seu-computador.md).
