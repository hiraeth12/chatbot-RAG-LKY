import html
from pathlib import Path

import streamlit as st

from config.settings import LLM_MODEL, STARTER_PROMPTS
from ui.assets import LKY_AVATAR_SVG, USER_AVATAR_SVG


def inject_custom_css(css_path: str = "assets/styles.css") -> None:
    css = Path(css_path).read_text(encoding="utf-8")
    st.markdown(f"<style>\n{css}\n</style>", unsafe_allow_html=True)


def render_sidebar() -> bool:
    with st.sidebar:
        st.markdown("""
        <div class="dossier-stamp">Dossier · SGP-LKY-01</div>
        <h2 class="dossier-title">Lee Kuan Yew Archive</h2>
        <p class="dossier-summary">
            Retrieval-grounded persona drawn from archival speeches and international press interviews (1963–2000).
        </p>
        <hr class="dossier-divider">
        <div class="dossier-section-label">Citation Controls</div>
        """, unsafe_allow_html=True)

        show_sources = st.toggle("Show Archival Sources", value=True)
        st.markdown(
            '<p class="dossier-note">Displays retrieved transcript filenames passing the semantic L2 distance threshold.</p>',
            unsafe_allow_html=True,
        )

        st.markdown(f"""
        <hr class="dossier-divider">
        <div class="dossier-section-label">Architecture &amp; Corpus</div>
        <div class="dossier-specs">
            <div class="dossier-spec-row">
                <span class="dossier-spec-key">Language Model</span>
                <span class="dossier-spec-val">{html.escape(LLM_MODEL)}</span>
            </div>
            <div class="dossier-spec-row">
                <span class="dossier-spec-key">Embeddings</span>
                <span class="dossier-spec-val">bge-small-en-v1.5</span>
            </div>
            <div class="dossier-spec-row">
                <span class="dossier-spec-key">Vector Store</span>
                <span class="dossier-spec-val">FAISS · Local</span>
            </div>
            <div class="dossier-spec-row">
                <span class="dossier-spec-key">Corpus Span</span>
                <span class="dossier-spec-val">22 Docs · 416 Chunks</span>
            </div>
            <div class="dossier-spec-row">
                <span class="dossier-spec-key">Hybrid Eval</span>
                <span class="dossier-spec-val accent">4.94 / 5.00 (12-Q)</span>
            </div>
        </div>
        <hr class="dossier-divider">
        """, unsafe_allow_html=True)

        if st.button("Clear Conversation", width="stretch"):
            st.session_state.messages = []
            st.rerun()

    return show_sources


def render_masthead() -> None:
    st.markdown("""
    <header class="lky-masthead">
        <div class="lky-masthead-meta">
            <span class="lky-meta-status"><span class="lky-meta-dot"></span>SINGAPORE POLITICAL ARCHIVE · PRIMARY RECORD</span>
        </div>
        <h1 class="lky-title">What Would Lee Kuan Yew Do?</h1>
        <p class="lky-subtitle">Ask about geopolitics, statecraft, leadership, economic discipline, or modern governance dilemmas.</p>
    </header>
    """, unsafe_allow_html=True)


def render_starter_prompts() -> None:
    if not st.session_state.messages:
        with st.container(key="editorial_prompts"):
            st.markdown(
                '<div class="lky-folio-heading">'
                '<span>Selected Inquiries</span>'
                '<span>Select a prompt to consult the record</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            for row_start in range(0, len(STARTER_PROMPTS), 2):
                cols = st.columns(2, gap="medium")
                for offset, q in enumerate(STARTER_PROMPTS[row_start:row_start + 2]):
                    idx = row_start + offset
                    with cols[offset]:
                        if st.button(q, key=f"starter_{idx}", width="stretch", wrap=True):
                            st.session_state.pending_prompt = q
                            st.rerun()


def render_archival_sources(sources: list[str]) -> None:
    count_label = f"{len(sources)} TRANSCRIPT" if len(sources) == 1 else f"{len(sources)} TRANSCRIPTS"
    with st.expander(f"Grounded Archival Sources · {count_label}", expanded=True):
        pills_html = "".join(
            f'<span class="lky-source-pill">{html.escape(src)}</span>'
            for src in sources
        )
        st.markdown(f'<div class="lky-source-pills">{pills_html}</div>', unsafe_allow_html=True)


def render_chat_history(messages: list[dict], show_sources: bool) -> None:
    for msg in messages:
        is_assistant = msg["role"] == "assistant"
        avatar = LKY_AVATAR_SVG if is_assistant else USER_AVATAR_SVG
        with st.chat_message(msg["role"], avatar=avatar):
            role_label = "Lee Kuan Yew · Response" if is_assistant else "Inquiry"
            role_cls = "assistant" if is_assistant else "user"
            st.markdown(f'<div class="lky-msg-label {role_cls}">{role_label}</div>', unsafe_allow_html=True)
            st.markdown(msg["content"])
            if is_assistant and show_sources and msg.get("sources"):
                render_archival_sources(msg["sources"])
