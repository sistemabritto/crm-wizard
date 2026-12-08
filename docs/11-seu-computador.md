# 11 · Seu computador: Claude Code, Codex, Cursor, OpenCode, Hermes e OpenBot

São **dois comandos no mesmo repositório**: `britto` instala o servidor (VPS) e `britto-local` prepara o seu computador com Ubuntu, inclusive recém-formatado.

1. Na VPS, rode `britto-wizard conexoes`. Ele imprime o comando do computador já com os seus endereços, sem senha.
2. No computador, com o seu usuário normal (sem `sudo`), cole o comando:
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-local) --crm mcp.seudominio --postiz post.seudominio --openreply direct.seudominio
```
Sem `curl` no Ubuntu recém-instalado: `sudo apt install -y curl`.

3. Escolha os programas. Cada um vem do instalador oficial; o OpenBot vem do GitHub com a soma do arquivo conferida.
4. Cole as chaves quando pedir. Postiz: **Settings › Public API**. OpenReply: página `/integrations` (vale até 90 dias; depois, gere outra e rode com `--conectar`).
5. Entre na sua conta em cada programa; o comando lista como no final.

| | Conexão | Login |
|---|---|---|
| CRM, WhatsApp e Jornadas | `https://mcp.seudominio/mcp` | senha do conector, no navegador |
| Postiz | `https://post.seudominio/api/mcp` | chave |
| OpenReply (só leitura) | `https://direct.seudominio/api/mcp` | chave |

**Onde ficam as chaves:** só em `~/.config/environment.d/90-britto.conf`, que apenas o seu usuário lê. Os programas apontam para esse arquivo, sem cópia da chave.

**OpenBot:** o comando mostra um pedido pronto para colar num agente. As chaves entram em **Marketplace › Apps**, nunca no chat.

**Rodar de novo** é seguro: programa instalado e conexão existente são mantidos, e cada arquivo alterado ganha uma cópia `.antes-britto-<data>`. Outras opções: `--status`, `--conectar`, `--so "claude codex"`.
