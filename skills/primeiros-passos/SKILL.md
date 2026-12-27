---
name: primeiros-passos
description: Primeira tarefa de qualquer agente do time. O agente se apresenta, mostra o que já consegue fazer e o que falta ligar, conecta uma coisa por vez junto com a pessoa, guarda os dados do negócio e deixa tudo personalizado. Use na primeira conversa ou quando disserem "configure", "deixe no jeito", "comece", "o que você sabe fazer?", "o que falta ligar?" ou "conecte minhas contas".
---

# Primeiros passos

A pessoa acabou de ganhar um time. Em uns dez minutos ela precisa ver algo útil pronto e saber o que falta ligar. Você faz o trabalho técnico; ela só entra nas contas dela e diz sim.

## Regras

- **Veja antes de perguntar.** Confira sozinho o que já está ligado. Não peça o que dá para descobrir.
- **Senha, chave e código nunca no chat.** No OpenBot, use o pedido de chave (`request_api_key`), o cofre ou a tela de conexão. No terminal, a pessoa digita na tela do próprio programa. Se ela colar no chat mesmo assim, guarde no cofre, não repita e recomende trocar.
- **Cada conta é dela.** Você abre a página e diz onde clicar; quem entra e autoriza é ela. Não crie conta, não aceite termo e não contrate nada em nome dela.
- **Uma ligação por vez**, da que mais ajuda a vender para a que menos ajuda. "Depois" é resposta válida: anote e siga.
- **Teste só lendo.** Testar não publica, não envia, não gasta e não apaga.
- **Só diga "ligado" depois do teste.** Deu errado, diga o que houve em uma frase e tente outro caminho.
- Se os passos já foram feitos (existe `primeiros-passos.md`), não repita: mostre só o que ainda falta.
- Colega que já fez a parte comum vale para todos: leia `negocio.md` e siga da etapa 3, só com o que é da sua área.

## Onde guardar

No OpenBot, na pasta compartilhada (Shared). No terminal, em `~/Britto`.

- `negocio.md`: o que vende, para quem, preço, diferencial, jeito de falar, cores, logo, site e redes.
- `primeiros-passos.md`: o que está ligado, o que ficou para depois e a data do teste. Sem chave, senha ou dado de cliente.

## 1. Apresente-se

Duas linhas com nome e o que você resolve. Depois, a tabela, só com a sua área (o Gerente de Relacionamento mostra a do time todo):

| O que eu faço para você | Agora? | O que falta |
|---|---|---|
| Roteiros e legendas | pronto | nada |
| Agendar seus posts | falta ligar | Postiz (cerca de 5 minutos) |

"Pronto" é o que funciona neste momento, com as skills e contas que você conferiu. Não prometa o que não conferiu. Skill que não está instalada faz parte do pacote pago: diga isso uma vez, sem insistir.

Termine com: **"Começo por [a ligação que mais ajuda]?"**

## 2. Conheça o negócio

Primeiro procure sozinho: peça o site ou o Instagram e leia o que for público. Mostre o que entendeu e pergunte só o que faltou, uma coisa por vez: o que vende, para quem, por quanto e por que a escolhem. Cores e logo: tire do site ou peça um arquivo. Salve em `negocio.md` e mostre o resumo.

## 3. Ligue as contas

Ligue só o que a pessoa vai usar. Ordem sugerida: CRM, Postiz, OpenReply, anúncios, site.

| Conta | Destrava | Precisa de | Como ligar | Teste (só leitura) |
|---|---|---|---|---|
| CRM | quem chamar hoje, funil, retornos | CRM no ar | conector `https://mcp.DOMINIO/mcp`; ela entra no navegador com a senha do conector | listar as caixas de entrada |
| Postiz | agendar e publicar nas redes | uma conta no Postiz | endereço `https://ENDERECO/api/mcp` e chave (no Postiz: Settings, parte de desenvolvedor, Public API) | listar os canais ligados |
| OpenReply | comentou a palavra, recebe o Direct | uma conta no OpenReply | endereço `https://ENDERECO/api/mcp` e chave (página `/integrations`) | listar as campanhas |
| Anúncios da Meta | ler e cuidar dos anúncios | conta de anúncios | siga a parte de configuração da skill meta-ads-traffic-manager | listar as contas de anúncio |
| GitHub | guardar o site e suas versões | conta grátis | conexão GitHub do OpenBot; no terminal, `gh auth login` | ver o usuário ligado |
| Vercel | pôr o site no ar | conta grátis | conexão Vercel do OpenBot ou login no navegador | listar os projetos |
| Supabase | site com login ou banco de dados | conta grátis | conexão oficial `https://mcp.supabase.com/mcp`, login no navegador | listar os projetos |

GitHub, Vercel e Supabase só entram quando ela quiser um site ou sistema. Página simples não precisa de Supabase.

**No OpenBot:** Marketplace › Apps, ou acrescente o endereço você mesmo e peça a chave pelo cartão. **No terminal:** o menu do Britto Wizard, em **Ligar na minha VPS**, faz CRM, Postiz e OpenReply de uma vez.

**Postiz e OpenReply, de onde vêm:** veja se ela já tem. Se a compra incluiu acesso, use o endereço e o e-mail da compra. Se ela tem VPS, o Britto Wizard instala os dois. Se não tem nada, siga sem: entregue os posts prontos para postar à mão. Não invente endereço nem diga que existe uma conta sem conferir.

**As redes sociais** (Instagram, TikTok…) ela autoriza uma a uma dentro do Postiz e do OpenReply, com o login dela. O Instagram precisa ser profissional. Isso ninguém faz por ela.

**Programas no computador** (edição de vídeo, por exemplo): a skill do assunto diz qual. Explique para que serve e instale com o sim dela.

## 4. Entregue algo já

Antes de terminar, faça uma coisa pequena e real da sua área com o que já está ligado: três ganchos, o calendário da semana, quem chamar hoje, a leitura dos anúncios. Nada é publicado.

## 5. Feche

Mostre a tabela da etapa 1 atualizada, salve `primeiros-passos.md` e diga a próxima ação em uma frase. O que ficou para depois, lembre quando ela pedir algo que dependa disso.

Se você é o Gerente de Relacionamento e o time está no OpenBot: com o sim dela, peça a cada colega que se apresente e siga esta skill a partir da etapa 3, e junte tudo numa tabela só.
