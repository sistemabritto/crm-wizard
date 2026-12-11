# 00 · Do zero ao workshop

Roteiro para sair de uma VPS vazia e chegar com o CRM pronto para ligar a IA. No teste automático a instalação leva uns 6 minutos; numa VPS menor, conte de 20 a 40.

**1. Antes**
- VPS Ubuntu 26.04 limpa, 4 vCPU, 8 GB de RAM, 80 GB de disco.
- Seis registros DNS do tipo A para o IP da VPS, sem proxy na Cloudflare: `portainer`, `crm`, `api-crm`, `whatsapp`, `mcp`, `assinatura` (este só se for usar o DocuSeal).

**2. Instalar**
```bash
sudo -i
bash <(curl -sSL https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto)
```
No menu que abre, dê Enter em **Instalar ou continuar**. Tenha à mão: domínio, e-mail para o certificado, nome do negócio e os dados do administrador. O SMTP pode ser pulado com Enter. Se algo parar no meio, rode o mesmo comando de novo: ele continua de onde parou.

**3. Conferir**
- `britto-wizard status`: todos os serviços completos (1/1).
- `britto-wizard resumo`: endereços e senhas. **Não mostre esta tela na gravação.**

**4. Ativar o WhatsApp (uma vez):** `https://whatsapp.seudominio/manager` ([guia 02](02-whatsapp.md)). Depois crie o canal no CRM e leia o QR Code.

**5. Ligar a IA:** adicione `https://mcp.seudominio/mcp` no Claude ou no ChatGPT e entre com a senha do conector ([guia 07](07-mcp-claude-codex.md)).

**6. Funil:** no workshop a IA monta pelo prompt. Para deixar pronto antes: `britto-wizard addon funil`.

**7. Agentes:** cadastre a sua chave da OpenAI no CRM ([guia 05](05-agentes-ia.md)). Os prompts de SDR e pós-venda são o add-on `agentes`: `britto-wizard addon /caminho/agentes-1.0.0.zip`.
