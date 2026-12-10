# 11 · Seu computador: Claude Code, Codex, Cursor, OpenCode, Hermes e OpenBot

São **dois comandos no mesmo repositório**: `britto` instala o servidor (VPS) e `britto-local` prepara o seu computador com Ubuntu, inclusive recém-formatado.

Com o seu usuário normal:
```bash
sudo apt update && sudo apt install -y curl
bash <(curl -fsSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local)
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
