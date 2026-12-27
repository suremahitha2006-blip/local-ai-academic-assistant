import streamlit as st
from rag import load, answer

st.title("Local AI Academic Assistant")
f = st.file_uploader("Upload a public PDF (40+ pages)", type="pdf")
if f:
    chunks = st.cache_data(load)(f.getvalue())
    q = st.text_input("Ask a question")
    if q:
        try:
            with st.spinner("Thinking on your laptop..."):
                text, hits, secs = answer(chunks, q)
            st.write(text)
            st.caption(f"{secs:.1f} s")
            for h in hits:
                with st.expander(f"Source: PDF page {h['page']}"):
                    st.write(h["text"])
        except Exception as e:
            st.error(f"Is llama-server running? {e}")
