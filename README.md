<div align="center">

# 📄 Descomplica

**Contrato, carta do INSS, notificação do banco: envie o PDF e entenda em linguagem simples o que diz, o que você precisa fazer e onde está a armadilha.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-interface-FF4B4B?logo=streamlit&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-PDF_+_citações-D97757)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## 💡 O problema

Quase ninguém lê o contrato inteiro, e quem lê muitas vezes não entende. É assim que as pessoas descobrem a multa de fidelidade, a renovação automática ou o prazo do INSS quando já é tarde.

O Descomplica lê o documento e devolve:

- 📝 **resumo** em linguagem de ensino fundamental
- 📅 **o que você precisa fazer** e até quando
- 💰 **valores, multas e taxas**
- ⚠️ **pontos de atenção**, incluindo cláusulas que *podem ser abusivas* pelo Código de Defesa do Consumidor
- 🙋 **perguntas para fazer** antes de assinar
- 💬 **chat sobre o documento**, em que cada resposta **cita o trecho e a página** de onde tirou a informação

## ⚙️ Como funciona

```mermaid
flowchart LR
    P[📄 PDF] --> R[resumir<br/>structured output]
    R --> T[📋 resumo, prazos,<br/>alertas]
    P --> Q[perguntar<br/>citations + cache]
    U[💬 pergunta] --> Q
    Q --> A[resposta + &quot;p. 2: trecho&quot;]
```

## 🚀 Como rodar

```bash
git clone https://github.com/guilhermemiserski/descomplica-documentos && cd descomplica-documentos
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...      # Windows: $env:ANTHROPIC_API_KEY="sk-ant-..."

streamlit run app.py
```

Sem PDF à mão? Clique em **"Usar um contrato de exemplo"**: um contrato de academia **fictício** em [`exemplos/`](exemplos/), com multa de 50%, renovação automática, reajuste unilateral e foro em outra cidade.

## 🧠 O que você aprende lendo este código

| Conceito | Onde ver | Por que importa |
|---|---|---|
| **PDF nativo no LLM** | `_doc_block()` | O modelo lê o PDF direto (texto e layout), sem biblioteca de extração. |
| **Citations** | `perguntar()` | Cada afirmação vem com o trecho e a página exatos. A resposta pode ser conferida, o que importa muito em documento jurídico. |
| **Prompt caching** | `cache_control` no documento | No chat o PDF é reenviado a cada pergunta. Com cache, as perguntas seguintes custam cerca de 10% do valor. |
| **Prefixo estável** | PDF sempre na 1ª mensagem | O cache só funciona se o início da requisição não mudar. |
| **Limitação real da API** | comentário em `perguntar()` | Citations e structured outputs não funcionam juntos, então o resumo e o chat usam caminhos diferentes. |
| **Structured outputs aninhados** | `Resumo` → `Acao`, `Alerta` | Listas de objetos com `Literal` viram uma interface previsível. |
| **Estado no Streamlit** | `session_state` + hash do PDF | Trocar de documento zera o chat e evita chamadas repetidas de API. |
| **IA responsável** | `SYSTEM` | "Pode ser abusiva", nunca "é ilegal". Indica Procon e Defensoria e avisa que não é aconselhamento jurídico. |

## ⚠️ Limitações

- Não substitui advogado. Serve para você chegar à conversa sabendo o que perguntar.
- Só PDF por enquanto. Foto de documento: use o "digitalizar para PDF" do celular.

## 🔭 Próximos passos

- [ ] Aceitar foto direto (blocos de imagem)
- [ ] Comparar duas versões de um contrato e destacar o que mudou
- [ ] Gerar uma carta de contestação ou cancelamento a partir dos pontos de atenção

## 📄 Licença

MIT
