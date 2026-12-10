# 11 · Seu computador: Claude Code, Codex, Cursor, OpenCode, Hermes e OpenBot

São **dois comandos no mesmo repositório**: `britto` instala o servidor (VPS) e `britto-local` prepara o seu computador com Ubuntu, inclusive recém-formatado.

Com o seu usuário normal, uma linha só (o `wget` já vem no Ubuntu):
```bash
wget -nv -O- https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local | bash
```
O comando é igual para todo mundo. Ele pergunta, em ordem:

1. **Programas:** Enter instala todos, pelos instaladores oficiais.
2. **Senha das skills pagas:** digite a senha que recebeu na compra (não aparece na tela) e ele baixa e instala as 9 skills pagas. Enter instala só as grátis. Quem recebeu o `skills-*.zip` pode deixá-lo em `~/Downloads` e dar Enter.
3. **Domínio do negócio** (ex.: `seudominio.com.br`): ele acha sozinho o CRM, o Postiz e o OpenReply que existirem ali. Ainda sem VPS? Enter e tudo fica pronto só no computador.
4. **OpenBot:** ele salva em `Documentos/OpenBot - montar meu time.txt` um pedido pronto. Abra o OpenBot, cole o texto no primeiro agente e ele cria os agentes de exemplo (Conteúdo e Tráfego) com as skills.
5. **Chaves**, só do que existir. Postiz: **Settings › Public API**. OpenReply: página `/integrations` (vale até 90 dias; depois gere outra e rode de novo).

No final, entre na sua conta em cada programa; o comando lista como.

| | Conexão | Login |
|---|---|---|
| CRM, WhatsApp e Jornadas | `https://mcp.seudominio/mcp` | senha do conector, no navegador |
| Postiz | `https://post.seudominio/api/mcp` | chave |
| OpenReply (só leitura) | `https://direct.seudominio/api/mcp` | chave |

**Onde ficam as chaves:** só em `~/.config/environment.d/90-britto.conf`, que apenas o seu usuário lê. Os programas apontam para esse arquivo, sem cópia da chave.

**OpenBot:** o comando mostra um pedido pronto para colar num agente. As chaves entram em **Marketplace › Apps**, nunca no chat.

**Rodar de novo** é seguro: programa instalado e conexão existente são mantidos, e cada arquivo alterado ganha uma cópia `.antes-britto-<data>`. Opções para quem quiser automatizar: `--dominio`, `--skills`, `--so "claude codex"`, `--conectar`, `--status` e, para endereços fora do padrão, `--crm`, `--postiz`, `--openreply`.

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
**Para quem mantém este projeto:** `bash tests/computador-codex.sh` testa tudo sem baixar nada; o `teste-computador` do GitHub repete com o Codex real, com e sem BMI2. Ao validar uma versão nova, atualize `CODEX_RESERVA` no `britto-local`.
