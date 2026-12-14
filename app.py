"""Interface web. Rode com: streamlit run app.py"""
import hashlib
from pathlib import Path

import anthropic
import streamlit as st

from core import perguntar, resumir

st.set_page_config(page_title="Descomplica", page_icon="📄")
st.title("📄 Descomplica")
st.write("Envie um contrato, carta do INSS, notificação do banco ou qualquer documento difícil de entender.")

arquivo = st.file_uploader("Documento em PDF", type="pdf")
if st.button("Usar um contrato de exemplo"):
    st.session_state.exemplo = True
pdf = arquivo.getvalue() if arquivo else Path("exemplos/contrato_academia.pdf").read_bytes() if st.session_state.get("exemplo") else None

if pdf:
    doc_id = hashlib.sha256(pdf).hexdigest()
    if st.session_state.get("doc_id") != doc_id:  # documento novo: zera o estado
        st.session_state.update(doc_id=doc_id, resumo=None, chat=[])
    try:
        if st.session_state.resumo is None:
            with st.spinner("Lendo o documento..."):
                st.session_state.resumo = resumir(pdf)
    except (anthropic.APIError, RuntimeError, ValueError) as e:
        st.error(f"Não foi possível ler o documento: {e}")
        st.stop()

    r = st.session_state.resumo
    st.header(r.tipo_de_documento)
    st.info(r.resumo_em_linguagem_simples)

    if r.acoes_e_prazos:
        st.subheader("📅 O que você precisa fazer")
        st.table([{"O quê": a.o_que_fazer, "Prazo": a.prazo} for a in r.acoes_e_prazos])
    if r.valores_multas_e_taxas:
        st.subheader("💰 Valores, multas e taxas")
        st.markdown("\n".join(f"- {v}" for v in r.valores_multas_e_taxas))
    if r.pontos_de_atencao:
        st.subheader("⚠️ Pontos de atenção")
        for a in sorted(r.pontos_de_atencao, key=lambda a: a.gravidade != "grave"):
            (st.error if a.gravidade == "grave" else st.warning)(f"**“{a.trecho}”**\n\n{a.por_que_importa}")
    if r.perguntas_para_fazer:
        st.subheader("🙋 Perguntas para fazer antes de assinar")
        st.markdown("\n".join(f"- {p}" for p in r.perguntas_para_fazer))

    st.divider()
    st.subheader("💬 Pergunte sobre o documento")
    for p, resp in st.session_state.chat:
        st.chat_message("user").write(p)
        st.chat_message("assistant").markdown(resp)
    if pergunta := st.chat_input("Ex.: posso cancelar sem pagar multa?"):
        with st.spinner("Procurando no documento..."):
            try:
                texto, fontes = perguntar(pdf, st.session_state.chat, pergunta)
            except anthropic.APIError as e:
                st.error(f"Erro ao consultar a IA: {e.__class__.__name__}")
                st.stop()
        if fontes:
            texto += "\n\n---\n" + "\n".join(f"**[{i}]** p. {pag}: _“{t}”_" for i, (t, pag) in enumerate(fontes, 1))
        st.session_state.chat.append((pergunta, texto))
        st.rerun()

st.caption("O documento é enviado a uma IA para análise e não é salvo por este app. "
           "Isto não é aconselhamento jurídico.")
