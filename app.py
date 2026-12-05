import streamlit as st

from core.rag import ask_lky, init_api_key, load_rag_components
from ui.assets import ARCHIVE_FAVICON_SVG, LKY_AVATAR_SVG, USER_AVATAR_SVG
from ui.components import (
    inject_custom_css,
    render_archival_sources,
    render_chat_history,
    render_masthead,
    render_sidebar,
    render_starter_prompts,
)

# 1. Page Configuration (must be the first Streamlit command)
st.set_page_config(
    page_title="Lee Kuan Yew - Persona Archive",
    page_icon=ARCHIVE_FAVICON_SVG,
    layout="centered",
    initial_sidebar_state="expanded",
)

# 2. Styling & RAG Initialization
inject_custom_css()
init_api_key()
vectorstore, llm = load_rag_components()

# 3. Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# 4. Layout & History
show_sources = render_sidebar()
render_masthead()
render_starter_prompts()
render_chat_history(st.session_state.messages, show_sources)

# 5. Handle Input (from chat_input or starter prompt)
user_input = st.chat_input("Pose a question on statecraft, economics, or leadership...")
if st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar=USER_AVATAR_SVG):
        st.markdown('<div class="lky-msg-label user">Inquiry</div>', unsafe_allow_html=True)
        st.markdown(user_input)

    with st.chat_message("assistant", avatar=LKY_AVATAR_SVG):
        st.markdown(
            '<div class="lky-msg-label assistant">Lee Kuan Yew · Archival Response</div>',
            unsafe_allow_html=True,
        )
        with st.spinner("Shh, Persona is thinking..."):
            answer, sources = ask_lky(user_input, vectorstore, llm)
        st.markdown(answer)
        if show_sources and sources:
            render_archival_sources(sources)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
    })
