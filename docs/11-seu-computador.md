# 11 · Seu computador: Claude Code, Codex, Cursor, OpenCode, Hermes e OpenBot

São **dois comandos no mesmo repositório**: `britto` instala o servidor (VPS) e `britto-local` prepara o seu computador com Ubuntu, inclusive recém-formatado.

Com o seu usuário normal, uma linha só (o `wget` já vem no Ubuntu):
```bash
wget -nv -O- https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local | bash
```
O comando é igual para todo mundo e abre um **menu**: setas para escolher, Enter para abrir, `/` para buscar, `q` para sair (o mouse também funciona). A bolinha ao lado mostra o que já está pronto. Para voltar a ele depois, abra um terminal e digite `britto`.

| No menu | O que faz |
|---|---|
| **Instalar tudo** | o caminho completo, com as perguntas abaixo |
| **Já comprei: ativar** | instala as skills pagas com a sua chave (`BRITTO-…`) ou a senha que recebeu |
| **Pedir algo à IA** | você escreve o que quer e a sua IA abre já no papel do Gerente de Relacionamento, com as skills |
| **Falar com meu time** | escolhe com quem falar: Copywriter, Social Media, Gestor de Tráfego… |
| **Deixar o time no jeito** | o time se apresenta, mostra o que sabe fazer e liga suas contas com você, uma por vez |
| **Ligar na minha VPS** | acha e liga o CRM, o Postiz e o OpenReply |

**Instalar tudo** pergunta, em ordem:

1. **Programas:** Enter instala todos, pelos instaladores oficiais.
2. **Chave ou senha das skills pagas:** digite a que recebeu na compra (não aparece na tela) e ele baixa e instala as skills pagas. A chave vale para um lugar só (este computador ou uma das IAs da página de instalação) e atualiza as skills sozinha, uma vez por semana. Enter instala só as grátis. Quem recebeu o `skills-*.zip` pode deixá-lo em `~/Downloads` e dar Enter.
3. **Domínio do negócio** (ex.: `seudominio.com.br`): ele acha sozinho o CRM, o Postiz e o OpenReply que existirem ali. Ainda sem VPS? Enter e tudo fica pronto só no computador.
4. **Chaves**, só do que existir. Postiz: **Settings › Public API**. OpenReply: página `/integrations` (vale até 90 dias; depois gere outra e rode de novo).

No final ele mostra as skills instaladas e só o que falta você fazer, em ordem. Para ver de novo: `--status`.

## O time de agentes no OpenBot

O comando deixa `time-britto-openbot.zip` na pasta Downloads. No OpenBot, uma vez só:

1. Clique no nome do computador, no alto da barra lateral › **Configurações do servidor** › **Importar** › **Grok Bot** (é o formato do arquivo; pule os passos 1 e 2 da tela).
2. **Escolher arquivo de exportação** › `time-britto-openbot.zip` › confira e clique em **Importar**.
3. Mande um oi para o **Radar**: ele descobre com você o que vender, para quem e o que fazer hoje. Com o pacote pago, fale com o **Gerente de Relacionamento**, que coordena o time.

| Agente | Faz | Skills |
|---|---|---|
| Diretor de Arte | manual de identidade, ensaio dirigido, capas e carrosséis | design-wizard, slides-wizard, identidade-wizard |
| Estrategista de Funil | funil, conta do anúncio, páginas de venda, site e hospedagem | funil-wizard, site-trackeado, devops-wizard |
| Copywriter | posicionamento, perfil, textos e roteiros | viral-copy-wizard, vsl-wizard, identidade-wizard |
| Videomaker | roteiro de gravação, Reels e vídeos de oferta | reels-mix-wizard, vsl-wizard |
| Social Media | pauta, legendas e agenda das redes | postiz-wizard, viral-copy-wizard, identidade-wizard |
| Gestor de Tráfego | anúncios e rastreamento, inclusive WhatsApp | meta-ads-traffic-manager, rastreamento-avancado |
| Gerente de Relacionamento | clientes antes e depois da compra, CRM e coordenação do time | expansao-comercial, coach-wizard, pre-venda, pos-venda, crm-relacionamento |

No grátis, só o Radar entra no arquivo. No pago, o arquivo traz os sete acima que ainda faltam no OpenBot. Sem CRM ligado, o Gerente de Relacionamento trabalha com a lista que você colar. **Mudaram de nome:** Britto (Gerente de Relacionamento), Designer (Diretor de Arte), Editor de Vídeo (Videomaker) e Designer de Funil ou Web Designer (Estrategista de Funil). Quem tem o antigo não ganha outro igual: para receber o novo, renomeie o antigo no OpenBot (ex.: Britto antigo) e rode de novo. Nada é apagado. O rastreamento do Mr Tracker passou ao Gestor de Tráfego; Coach e DevOps foram unidos ao Gerente de Relacionamento e ao Estrategista de Funil; Financeiro e Jurídico saiu do time. Nenhum agente publica, envia, gasta ou apaga sem seu sim. O arquivo leva skills pagas: não repasse.

## Conexões

| | Conexão | Login |
|---|---|---|
| CRM, WhatsApp e Jornadas | `https://mcp.seudominio/mcp` | senha do conector, no navegador |
| Postiz | `https://post.seudominio/api/mcp` | chave |
| OpenReply (só leitura) | `https://direct.seudominio/api/mcp` | chave |

**Onde ficam as chaves:** só em `~/.config/environment.d/90-britto.conf`, que apenas o seu usuário lê. Os programas apontam para esse arquivo, sem cópia da chave.

**OpenBot e as conexões:** com a VPS no ar, o comando mostra um pedido pronto para colar num agente. As chaves entram em **Marketplace › Apps**, nunca no chat.

**Rodar de novo** é seguro: programa instalado e conexão existente são mantidos, e cada arquivo alterado ganha uma cópia `.antes-britto-<data>`. Opções para quem quiser automatizar: `--tudo` (sem menu), `--atualizar`, `--dominio`, `--skills`, `--so "claude codex"`, `--conectar`, `--status` e, para endereços fora do padrão, `--crm`, `--postiz`, `--openreply`.

## Qual versão do Codex ele instala

A **estável mais nova que funciona no seu computador**. Abrir não basta: em 10/12/2026 saiu o Codex 0.176.0, que abre normalmente e fecha sozinho ("Instrução ilegal", SIGILL) na primeira conversa em processador sem BMI2, em geral anterior a 2013 ([defeito relatado à OpenAI](https://github.com/openai/codex/issues/66930)). Por isso o comando faz o Codex conversar com um servidor de mentira dentro do seu computador, sem internet e sem a sua conta.

- **Passou:** fica a mais nova, que segue se atualizando sozinha.
- **Travou:** ele instala a estável anterior que passar (no máximo 5 tentativas) e avisa qual e por quê. Essa fica parada até você rodar o comando de novo, que experimenta as versões novas e nunca repete a que já travou.
- **Nenhuma passou:** termina com erro, sem dizer "Pronto", e volta para a que estava.
- **Não conseguiu consultar as versões:** mantém a instalada, se passar no teste; sem nenhuma, usa a última que validamos e avisa.

Tudo vem do [instalador oficial da OpenAI](https://chatgpt.com/codex/install.sh), que confere o arquivo baixado (SHA-256). Codex posto por npm ou outro meio é mantido se funcionar e for 0.156.0 ou mais novo, o mínimo do OpenBot. Logins e configurações não são tocados.

**OpenBot:** ele baixa um Codex próprio e prefere esse ao do terminal. Quando esse não serve para o seu processador, o comando liga a opção oficial `OPENBOT_CODEX_PATH` em `~/.config/environment.d/91-britto-codex.conf`; enquanto ela existir, o OpenBot usa o Codex do terminal e não baixa outro. **Saia e entre no Ubuntu** para valer. Rodar o comando depois que sair uma versão boa desfaz isso sozinho.

**Ver a situação:** `--status`, ou o registro em `~/.local/state/britto/codex.txt` (versão, data, SHA-256 e as reprovadas).
**Desfazer:** `rm ~/.config/environment.d/91-britto-codex.conf` e sair e entrar no Ubuntu. Para escolher uma versão à mão: `curl -fsSL https://chatgpt.com/codex/install.sh | CODEX_RELEASE=0.175.0 sh`.
**Para quem mantém este projeto:** `bash tests/computador-codex.sh` (Codex) e `bash tests/computador-time.sh` (skills e time) testam tudo sem baixar nada; o `teste-computador` do GitHub repete com o Codex real, com e sem BMI2. Ao validar uma versão nova, atualize `CODEX_RESERVA` no `britto-local`.

## Mac

No macOS 13 ou mais recente, abra o Terminal e execute:

```bash
curl -fsSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-mac | bash
```

O instalador precisa do Python 3. Ele baixa o aplicativo para o tipo do seu Mac e o coloca em Aplicativos. Escolha **Já comprei: ativar** para usar sua chave, ou continue com as skills gratuitas. Ao final, importe o ZIP indicado no OpenBot como explicado acima.

## Windows

No Windows 10 ou mais recente de 64 bits, instale o Python 3 e abra o PowerShell:

```powershell
irm https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-windows.ps1 | iex
```

Siga o instalador do OpenBot e escolha se quer ativar a compra. Depois importe o ZIP indicado no OpenBot. O aplicativo precisa conseguir acessar o Python pelo comando `python`.

## Celular com VPS

Em uma VPS Ubuntu ou Debian, entre como administrador e execute:

```bash
curl -fsSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-celular | sudo bash
```

O comando instala o servidor oficial quando necessário e prepara as skills e o ZIP na conta que o executa. Execute `sudo openbot login`, abra **Settings › Mobile Connect** no OpenBot e pareie o aplicativo do celular. Copie o ZIP informado para o celular ou computador e importe-o no app conectado ao servidor, em **Configurações do servidor › Importar › Grok Bot**. O instalador precisa do Python 3.

## IA gratuita

Durante a instalação você pode escolher OpenRouter ou NVIDIA e colar sua própria chave; ela não aparece ao digitar. O instalador consulta os modelos e informa um disponível da lista preferida. Configure a chave em **Configurações do servidor › Providers › OpenRouter** ou configure NVIDIA no OpenCode e selecione OpenCode no OpenBot. A chave fica em `.config/britto/ia-chave` na conta usada na instalação. Não cole a chave em conversas. Modelos gratuitos têm limites e podem mudar; disponibilidade na lista não garante acesso ou cota gratuita.
