# 10 · Redes sociais: OpenReply (ManyLink) e Postiz

| Add-on | Para quê | Memória | Comando |
|---|---|---|---|
| OpenReply (ManyLink) | comentou a palavra-chave no Instagram, recebe o Direct | ~0,3 GB | `britto-wizard addon openreply` |
| Postiz | agenda e publica em Instagram, Facebook, Threads, YouTube, TikTok, LinkedIn e X | ~1,7 GB | `britto-wizard addon postiz` |

**Antes:** crie os registros A `direct` e `post` apontando para a VPS (guia 01).

**Acesso.** No OpenReply, só entram os e-mails que você informar, por um link enviado ao e-mail; por isso ele precisa do SMTP. No Postiz, o wizard cria o administrador antes de o endereço ficar público; a senha fica em `britto-wizard resumo` e novos cadastros ficam fechados.

## Ligar as credenciais
```bash
britto-wizard credenciais            # mostra o que está configurado e o que falta
britto-wizard credenciais instagram  # vai direto em uma rede
```
Para cada rede, o comando mostra os endereços para colar no painel dela (redirecionamento e webhook), pede o ID e a chave secreta sem mostrar na tela, grava no `/opt/britto/.env` e reinicia só quem usa. A chave do Instagram é digitada uma vez e vale para o OpenReply e o Postiz.

| Opção | Onde criar | Quem usa |
|---|---|---|
| `email` | Gmail (senha de app) ou outro SMTP | CRM e OpenReply |
| `instagram` | developers.facebook.com › app › Instagram › login da empresa no Instagram | OpenReply e Postiz |
| `facebook` | developers.facebook.com › app › Configurações › Básico | OpenReply e Postiz |
| `threads` | developers.facebook.com › app com o caso de uso Threads | Postiz |
| `youtube` | console.cloud.google.com › Credenciais › ID do cliente OAuth | Postiz |
| `tiktok` | developers.tiktok.com | Postiz |
| `linkedin` | linkedin.com/developers | Postiz |
| `x` | developer.x.com | Postiz |
| `ia` | platform.openai.com (opcional) | Postiz |

**Use dois apps da Meta:** cada app tem um único webhook. Um app fica com o Instagram do CRM (guia 03) e outro com o OpenReply e o Postiz.

Depois, conecte as contas: no Postiz, **Add Channel**; no OpenReply, o botão de conectar o Instagram. O OpenReply renova o token do Instagram sozinho, todo dia.

**Já tem um Postiz ou OpenReply instalado de outro jeito?** O wizard avisa e não mexe nele. Se instalar as Jornadas na mesma VPS, o Postiz antigo não pode usar o endereço curto `temporal`: ele passa a cair no Temporal errado e para de subir. Use o nome completo do serviço (ex.: `TEMPORAL_ADDRESS=postiz_temporal:7233`).
