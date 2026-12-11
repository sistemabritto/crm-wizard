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
| **Pedir algo à IA** | você escreve o que quer e a sua IA abre já no papel do Britto, com as skills |
| **Falar com meu time** | escolhe com quem falar: Copywriter, Social Media, Gestor de Tráfego… |
| **Deixar o time no jeito** | o time se apresenta, mostra o que sabe fazer e liga suas contas com você, uma por vez |
| **Ligar na minha VPS** | acha e liga o CRM, o Postiz e o OpenReply |

**Instalar tudo** pergunta, em ordem:

1. **Programas:** Enter instala todos, pelos instaladores oficiais.
2. **Chave ou senha das skills pagas:** digite a que recebeu na compra (não aparece na tela) e ele baixa e instala as skills pagas. A chave serve em até 2 computadores e atualiza as skills sozinha, uma vez por semana. Enter instala só as grátis. Quem recebeu o `skills-*.zip` pode deixá-lo em `~/Downloads` e dar Enter.
3. **Domínio do negócio** (ex.: `seudominio.com.br`): ele acha sozinho o CRM, o Postiz e o OpenReply que existirem ali. Ainda sem VPS? Enter e tudo fica pronto só no computador.
4. **Chaves**, só do que existir. Postiz: **Settings › Public API**. OpenReply: página `/integrations` (vale até 90 dias; depois gere outra e rode de novo).

No final ele mostra as skills instaladas e só o que falta você fazer, em ordem. Para ver de novo: `--status`.

## O time de agentes no OpenBot

O comando deixa `time-britto-openbot.zip` na pasta Downloads. No OpenBot, uma vez só:

1. Clique no nome do computador, no alto da barra lateral › **Configurações do servidor** › **Importar** › **Grok Bot** (é o formato do arquivo; pule os passos 1 e 2 da tela).
2. **Escolher arquivo de exportação** › `time-britto-openbot.zip` › confira e clique em **Importar**.
3. Mande um oi para o **Radar**: ele descobre com você o que vender, para quem e o que fazer hoje. Com o pacote pago, fale com o **Britto**, que comanda o time.

| Agente | Faz | Skills |
|---|---|---|
| Radar, Diagnóstico e posicionamento (grátis) | ajuda quem não sabe por onde começar | radar-de-mercado |
| Britto, Orquestrador e Expansão Comercial | acha o que trava a venda, monta o plano de 30 dias e coordena o time | expansao-comercial, funil; crm-relacionamento só com a Central de Clientes |
| Financeiro e Jurídico | caixa, preço, cobrança e rascunho de contratos | financeiro-juridico |
| Coach | foco, rotina e decisões | coach |
| DevOps | domínio, site no ar, banco e servidor | devops |
| Mr Tracker | pixel, UTMs, eventos e links rastreados | rastreamento |
| Copywriter | roteiros, legendas, anúncios, vídeo de vendas | viral-copy, vsl |
| Social Media | calendário, carrosséis, agendamento | postiz, slides, design |
| Editor de Vídeo | Reels e anúncios a partir do que você grava | reels-mix, vsl |
| Web Designer | sites, páginas de venda, funis | site-trackeado, funil, design |
| Gestor de Tráfego | anúncios no Facebook e Instagram | meta-ads |

O Radar vem sempre e é o único grátis: no grátis, o instalador põe só as skills dele. Os outros, o site rastreado e a skill do CRM vêm com o pacote pago. A skill do CRM fica instalada, mas só entra no Britto com a Central de Clientes (o CRM da sua VPS configurado). Na primeira conversa o Radar já começa o diagnóstico, e cada um dos outros segue a skill `primeiros-passos`: se apresenta, mostra o que já faz e o que falta ligar, e personaliza tudo com você. Comprou depois? Ative a compra no menu e importe de novo: o arquivo traz só quem falta, e o final da tela mostra a frase que dá as skills novas a quem já estava lá. Nenhum agente publica, envia ou gasta sem o seu sim, e nenhuma rotina roda sozinha. As skills de cada um aparecem em **Habilidades**, nas configurações do agente. O `.zip` leva skills pagas: não repasse.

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
