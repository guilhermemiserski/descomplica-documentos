"""Lê um PDF (contrato, carta do INSS, notificação do banco...) e explica em linguagem simples."""
import base64
import os
from typing import Literal

import anthropic
from pydantic import BaseModel

MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
MAX_BYTES = 32 * 1024 * 1024  # limite da API para requisição com PDF
FALLBACK = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

client = anthropic.Anthropic()


class Acao(BaseModel):
    o_que_fazer: str
    prazo: str  # "sem prazo definido" quando não houver


class Alerta(BaseModel):
    trecho: str            # citação curta do documento
    por_que_importa: str
    gravidade: Literal["atencao", "grave"]


class Resumo(BaseModel):
    tipo_de_documento: str
    resumo_em_linguagem_simples: str
    acoes_e_prazos: list[Acao]
    valores_multas_e_taxas: list[str]
    pontos_de_atencao: list[Alerta]
    perguntas_para_fazer: list[str]


SYSTEM = """Você explica documentos (contratos, cartas de órgãos públicos, notificações de banco, boletos,
termos de serviço) para brasileiros sem formação jurídica.
- Escreva como para alguém com ensino fundamental: frases curtas, sem juridiquês. Se precisar de um termo
  técnico, explique entre parênteses.
- Seja fiel ao documento: não invente valores, datas ou cláusulas. Se algo não estiver claro, diga isso.
- Em contratos de consumo, aponte cláusulas que podem ser abusivas pelo Código de Defesa do Consumidor
  (multa desproporcional, renovação automática escondida, reajuste unilateral, perda total do valor pago,
  foro em cidade distante do consumidor...). Use "pode ser abusiva", nunca afirme com certeza.
- Você não substitui um advogado. Quando houver algo grave, sugira Procon, Defensoria Pública ou advogado."""


def _doc_block(pdf: bytes, citations: bool) -> dict:
    if len(pdf) > MAX_BYTES:
        raise ValueError("O PDF passa de 32 MB. Tente dividir o arquivo.")
    block = {"type": "document", "title": "documento",
             "source": {"type": "base64", "media_type": "application/pdf", "data": base64.standard_b64encode(pdf).decode()}}
    if citations:
        block["citations"] = {"enabled": True}
        block["cache_control"] = {"type": "ephemeral"}  # cada pergunta seguinte relê o PDF do cache (~10% do custo)
    return block


def resumir(pdf: bytes) -> Resumo:
    r = client.beta.messages.parse(
        model=MODEL, max_tokens=16000, system=SYSTEM, output_format=Resumo, **FALLBACK,
        messages=[{"role": "user", "content": [_doc_block(pdf, citations=False),
                                               {"type": "text", "text": "Explique este documento."}]}],
    )
    if r.parsed_output is None:
        raise RuntimeError(f"Não consegui ler o documento (motivo: {r.stop_reason}).")
    return r.parsed_output


def perguntar(pdf: bytes, historico: list[tuple[str, str]], pergunta: str) -> tuple[str, list[tuple[str, int]]]:
    """Responde citando o trecho e a página exata do PDF. Devolve (resposta, [(trecho, página), ...])."""
    # Citations e structured outputs não podem ser usados juntos: por isso o chat usa texto livre.
    messages = []
    for i, (p, r) in enumerate(historico + [(pergunta, None)]):
        content = [{"type": "text", "text": p}]
        if i == 0:
            content.insert(0, _doc_block(pdf, citations=True))  # o PDF vai sempre na 1ª mensagem: prefixo estável = cache
        messages.append({"role": "user", "content": content})
        if r is not None:
            messages.append({"role": "assistant", "content": r})

    resp = client.beta.messages.create(model=MODEL, max_tokens=4000, system=SYSTEM, messages=messages, **FALLBACK)
    texto, fontes = "", []
    for b in resp.content:
        if b.type != "text":
            continue
        texto += b.text
        for c in b.citations or []:
            if c.type == "page_location":
                fontes.append((c.cited_text.strip(), c.start_page_number))
                texto += f" [{len(fontes)}]"
    return texto or f"(sem resposta: {resp.stop_reason})", fontes
