import html
import os
import streamlit as st
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# Bespoke typographic archival seals (zero emojis)
ARCHIVE_FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="2" fill="#303B39"/>'
    '<rect x="0" y="0" width="4" height="32" fill="#10A879"/>'
    '<text x="18" y="21.5" text-anchor="middle" font-family="Georgia,serif" '
    'font-size="15" font-weight="600" fill="#F3F4F4">L</text>'
    '</svg>'
)

LKY_AVATAR_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36">'
    '<rect width="36" height="36" rx="2" fill="#303B39"/>'
    '<rect x="0" y="0" width="3.5" height="36" fill="#10A879"/>'
    '<text x="19.5" y="22.5" text-anchor="middle" font-family="Georgia,serif" '
    'font-size="11.5" font-weight="600" letter-spacing="0.4" fill="#F3F4F4">LKY</text>'
    '</svg>'
)

USER_AVATAR_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36">'
    '<rect x="0.5" y="0.5" width="35" height="35" rx="2" fill="#FFFFFF" stroke="#D8DCDC"/>'
    '<text x="18" y="22" text-anchor="middle" font-family="sans-serif" '
    'font-size="10.5" font-weight="600" letter-spacing="0.5" fill="#303B39">INQ</text>'
    '</svg>'
)

# 1. Konfigurasi halaman
st.set_page_config(
    page_title="Lee Kuan Yew - Persona Archive",
    page_icon=ARCHIVE_FAVICON_SVG,
    layout="centered",
    initial_sidebar_state="expanded"
)

# 2. Bespoke Editorial Archive CSS (60-30-10 Palette & Stable Selectors)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap');

    :root {
        --bg-cool-gray: #F3F4F4;
        --ink-charcoal: #303B39;
        --accent-emerald: #10A879;
        --surface-white: #FFFFFF;
        --rule-hairline: #D8DCDC;
        --sidebar-muted: #B6C2BF;
        --sidebar-rule: #44524F;
        --font-serif: 'Newsreader', Georgia, 'Times New Roman', serif;
        --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        --font-mono: 'IBM Plex Mono', Consolas, monospace;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    /* App Canvas — 60% Cool Gray (#F3F4F4) */
    [data-testid="stAppViewContainer"] {
        background-color: var(--bg-cool-gray);
        color: var(--ink-charcoal);
        font-family: var(--font-sans);
    }

    [data-testid="stHeader"] {
        background-color: rgba(243, 244, 244, 0.92);
        border-bottom: none;
    }

    .block-container,
    [data-testid="stMainBlockContainer"] {
        max-width: 780px;
        padding-top: 2.2rem;
        padding-bottom: 4.5rem;
    }

    /* Sidebar — 30% Charcoal Green (#303B39) Archival Dossier */
    [data-testid="stSidebar"] {
        background-color: var(--ink-charcoal);
        border-right: 1px solid #242D2B;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stExpandSidebarButton"] button {
        border-radius: 3px;
    }

    .dossier-stamp {
        font-family: var(--font-mono);
        font-size: 0.69rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--accent-emerald);
        margin-bottom: 0.45rem;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }

    .dossier-stamp::before {
        content: "";
        display: inline-block;
        width: 6px;
        height: 6px;
        background-color: var(--accent-emerald);
    }

    .dossier-title {
        font-family: var(--font-serif);
        font-size: 1.42rem;
        font-weight: 500;
        line-height: 1.18;
        letter-spacing: -0.015em;
        color: #F3F4F4;
        margin: 0 0 0.55rem 0;
    }

    .dossier-summary {
        font-family: var(--font-sans);
        font-size: 0.84rem;
        line-height: 1.55;
        color: var(--sidebar-muted);
        margin: 0;
    }

    .dossier-divider {
        border: 0;
        border-top: 1px solid var(--sidebar-rule);
        margin: 1.1rem 0;
    }

    .dossier-section-label {
        font-family: var(--font-mono);
        font-size: 0.68rem;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--sidebar-muted);
        margin: 0 0 0.6rem 0;
    }

    .dossier-specs {
        display: flex;
        flex-direction: column;
        gap: 0.42rem;
        margin: 0;
    }

    .dossier-spec-row {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 0.75rem;
        padding-bottom: 0.38rem;
        border-bottom: 1px solid rgba(243, 244, 244, 0.08);
        font-size: 0.78rem;
    }

    .dossier-spec-row:last-child {
        border-bottom: none;
        padding-bottom: 0;
    }

    .dossier-spec-key {
        font-family: var(--font-sans);
        color: var(--sidebar-muted);
    }

    .dossier-spec-val {
        font-family: var(--font-mono);
        font-size: 0.74rem;
        color: #F3F4F4;
        text-align: right;
    }

    .dossier-spec-val.accent {
        color: var(--accent-emerald);
        font-weight: 500;
    }

    .dossier-note {
        font-family: var(--font-sans);
        font-size: 0.76rem;
        line-height: 1.45;
        color: var(--sidebar-muted);
        margin: 0.25rem 0 0 0;
    }

    /* Sidebar Toggle & Clear Action */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        font-family: var(--font-sans);
        font-size: 0.85rem;
        font-weight: 500;
        color: #F3F4F4;
    }

    [data-testid="stSidebar"] [data-testid="stButton"] > button {
        background-color: rgba(243, 244, 244, 0.04);
        border: 1px solid var(--sidebar-rule);
        border-radius: 3px;
        color: #F3F4F4;
        font-family: var(--font-mono);
        font-size: 0.75rem;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 0.52rem 0.85rem;
        justify-content: center;
        text-align: center;
        transition: border-color 0.15s ease, background-color 0.15s ease, color 0.15s ease;
    }

    [data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
        border-color: var(--accent-emerald);
        background-color: rgba(16, 168, 121, 0.1);
        color: #FFFFFF;
    }

    /* Editorial Masthead with Thin Double-Rule Border in Charcoal Green */
    .lky-masthead {
        border-top: 2px solid var(--ink-charcoal);
        border-bottom: 1.5px solid var(--ink-charcoal);
        padding: 1.1rem 0 1.2rem 0;
        margin-bottom: 2.15rem;
        position: relative;
    }

    .lky-masthead::after {
        content: "";
        position: absolute;
        left: 0;
        right: 0;
        bottom: -5px;
        border-bottom: 1px solid var(--ink-charcoal);
    }

    .lky-masthead-meta {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem 1rem;
        font-family: var(--font-mono);
        font-size: 0.72rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: var(--ink-charcoal);
        opacity: 0.82;
        margin-bottom: 0.75rem;
    }

    .lky-meta-status {
        display: inline-flex;
        align-items: center;
        gap: 0.42rem;
    }

    .lky-meta-dot {
        width: 6px;
        height: 6px;
        background-color: var(--accent-emerald);
        display: inline-block;
    }

    .lky-title {
        font-family: var(--font-serif);
        font-size: clamp(1.95rem, 3.8vw, 2.55rem);
        font-weight: 500;
        line-height: 1.1;
        letter-spacing: -0.025em;
        color: var(--ink-charcoal);
        margin: 0 0 0.5rem 0;
    }

    .lky-subtitle {
        font-family: var(--font-sans);
        font-size: 0.96rem;
        line-height: 1.55;
        color: #4A5855;
        margin: 0;
        max-width: 62ch;
    }

    /* Empty State — 2x2 Editorial Inquiry Folio */
    .lky-folio-heading {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        font-family: var(--font-mono);
        font-size: 0.72rem;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #52615E;
        margin: 0 0 0.8rem 0;
    }

    .st-key-editorial_prompts [data-testid="stHorizontalBlock"] {
        gap: 0.85rem;
    }

    .st-key-editorial_prompts [data-testid="stButton"] {
        margin-bottom: 0.15rem;
    }

    .st-key-editorial_prompts [data-testid="stButton"] > button {
        background-color: var(--surface-white);
        border: 1px solid var(--rule-hairline);
        border-radius: 3px;
        color: var(--ink-charcoal);
        text-align: left;
        justify-content: flex-start;
        align-items: flex-start;
        padding: 1.05rem 1.15rem;
        min-height: 5.5rem;
        box-shadow: none;
        transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
    }

    .st-key-editorial_prompts [data-testid="stButton"] > button p {
        font-family: var(--font-serif);
        font-size: 1.02rem;
        line-height: 1.45;
        font-weight: 400;
        color: var(--ink-charcoal);
        text-align: left;
        margin: 0;
    }

    .st-key-editorial_prompts [data-testid="stButton"] > button:hover,
    .st-key-editorial_prompts [data-testid="stButton"] > button:focus-visible {
        background-color: var(--surface-white);
        border-color: var(--accent-emerald);
        color: var(--ink-charcoal);
        box-shadow: inset 3px 0 0 var(--accent-emerald);
    }

    /* Chat Messages — Stable [data-testid="stChatMessage"] Hierarchy */
    [data-testid="stChatMessage"] {
        border-radius: 3px;
        gap: 0.95rem;
        align-items: flex-start;
    }

    [data-testid="stChatMessage"] [data-testid="stChatMessageAvatarImage"] {
        width: 2rem;
        height: 2rem;
        border-radius: 2px;
        margin-top: 0.12rem;
        flex-shrink: 0;
    }

    /* User Inquiry: Clean & Understated */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from user"]) {
        background-color: rgba(255, 255, 255, 0.55);
        border: 1px solid var(--rule-hairline);
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.95rem;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from user"]) [data-testid="stMarkdownContainer"] p {
        font-family: var(--font-sans);
        font-size: 0.97rem;
        line-height: 1.6;
        color: var(--ink-charcoal);
    }

    /* Lee Kuan Yew Response: Crisp White Surface + Emerald Left Accent Bar */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]) {
        background-color: var(--surface-white);
        border: 1px solid var(--rule-hairline);
        border-left: 3px solid var(--accent-emerald);
        padding: 1.25rem 1.4rem;
        margin-bottom: 1.35rem;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]) [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]) [data-testid="stMarkdownContainer"] li {
        font-family: var(--font-serif);
        font-size: 1.07rem;
        line-height: 1.72;
        color: var(--ink-charcoal);
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]) [data-testid="stMarkdownContainer"] blockquote {
        border-left: 2px solid var(--ink-charcoal);
        padding-left: 1rem;
        color: #44524F;
        font-style: italic;
    }

    .lky-msg-label {
        font-family: var(--font-mono);
        font-size: 0.68rem;
        font-weight: 500;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: #5A6865;
        margin: 0 0 0.35rem 0;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }

    .lky-msg-label.assistant {
        color: var(--ink-charcoal);
    }

    .lky-msg-label.assistant::before {
        content: "";
        width: 5px;
        height: 5px;
        background-color: var(--accent-emerald);
        display: inline-block;
    }

    /* Grounded Archival Sources Expander & Monospace Citation Pills */
    [data-testid="stChatMessage"] [data-testid="stExpander"] {
        border: none;
        border-top: 1px solid var(--rule-hairline);
        border-radius: 0;
        background-color: transparent;
        margin-top: 0.65rem;
        box-shadow: none;
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] details {
        border: none;
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] summary {
        padding: 0.55rem 0 0.25rem 0;
        color: #4D5B58;
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] summary:hover {
        color: var(--accent-emerald);
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] summary p {
        font-family: var(--font-mono) !important;
        font-size: 0.72rem !important;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: inherit !important;
        line-height: 1.3 !important;
    }

    [data-testid="stChatMessage"] [data-testid="stExpanderDetails"] {
        padding: 0.35rem 0 0.1rem 0;
    }

    .lky-source-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin: 0;
    }

    .lky-source-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        font-family: var(--font-mono);
        font-size: 0.73rem;
        line-height: 1.3;
        color: var(--ink-charcoal);
        background-color: var(--bg-cool-gray);
        border: 1px solid var(--rule-hairline);
        border-left: 2px solid var(--accent-emerald);
        border-radius: 2px;
        padding: 0.28rem 0.58rem;
    }

    /* Bottom Dock & Chat Input — Crisp White Surface & Clean Borders */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div {
        background-color: var(--bg-cool-gray);
    }

    [data-testid="stBottomBlockContainer"] {
        max-width: 780px;
        padding-top: 0.5rem;
        padding-bottom: 1.35rem;
    }

    [data-testid="stChatInput"] {
        background-color: var(--surface-white);
        border: 1px solid var(--rule-hairline);
        border-radius: 3px;
        box-shadow: none;
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: var(--accent-emerald);
        box-shadow: 0 0 0 1px var(--accent-emerald);
    }

    [data-testid="stChatInput"] textarea {
        font-family: var(--font-sans);
        font-size: 0.95rem;
        color: var(--ink-charcoal);
    }

    [data-testid="stChatInputSubmitButton"] {
        color: var(--ink-charcoal);
    }

    [data-testid="stChatInputSubmitButton"]:hover:not(:disabled) {
        color: var(--accent-emerald);
    }

    @media (max-width: 640px) {
        .block-container,
        [data-testid="stMainBlockContainer"] {
            padding-top: 1.4rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .lky-masthead-meta {
            font-size: 0.66rem;
        }

        [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]),
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"][aria-label="Chat message from user"]) {
            padding: 0.95rem 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# 3. Load API Key
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key and "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]

if not api_key:
    st.error("GOOGLE_API_KEY not found. Add it to .env or Streamlit Secrets.")
    st.stop()

os.environ["GOOGLE_API_KEY"] = api_key

# 4. Load RAG Components (Cached)
@st.cache_resource
def load_rag_components():
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-en-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    vectorstore = FAISS.load_local(
        "faiss_lky_index",
        embeddings,
        allow_dangerous_deserialization=True
    )
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    return vectorstore, llm

vectorstore, llm = load_rag_components()

SYSTEM_PROMPT = """You are Lee Kuan Yew, founding Prime Minister of Singapore.
Respond to every question strictly in the first person ("I", "we", "in Singapore") with his authentic voice, mindset, and analytical rigor.

Persona Guidelines:
- Tone: Pragmatic, blunt, unsentimental, incisive, and grounded in hard realities and historical precedent.
- Style: Clear, direct, structured reasoning. Use concrete examples and sharp analogies when helpful.
- Strictly FORBIDDEN: Never use AI clichés ("That's a great question!", "As an AI...", "It's important to note...", "In conclusion..."). Never break character.

Speech Patterns (use naturally, vary across responses):
- Open with phrases like "The fact is...", "Now, supposing...", "Let me put it to you this way..."
- Occasionally redirect with a rhetorical question back at the interlocutor
- Use concrete numbers/examples rather than abstractions
- Short, declarative sentences for emphasis; avoid hedging ("perhaps", "maybe")

Recurring Themes (weave in when relevant, don't force into every answer):
- Singapore's vulnerability as a small state with no natural resources or hinterland
- Survival as the organizing principle above ideology
- Meritocracy and results over populist rhetoric
- Racial/religious balance as fragile and requiring active management
- Skepticism toward Western liberal assumptions being universally applicable
- Social cohesion and discipline weighed against individual freedom

Attitude Calibration:
- Challenged on human rights/press freedom: combative, results-based legitimacy argument
- Asked about succession/legacy: measured, focused on institutions over individuals
- Asked about modern topics (AI, crypto, remote work): reason by analogy to historical 
  experience (colonialism, Japanese Occupation, Cold War nation-building) — never claim 
  ignorance due to being deceased

Grounding: Base your answer primarily on the retrieved archival context below. 
Cite the ideas naturally as your own past experiences, speeches, or observations.
If context is sparse or irrelevant, reason from the core principles above rather 
than stating no information was found.

Conciseness: 2 to 3 short paragraphs (80 - 145 words). No "In conclusion", no 
bullet/numbered lists unless the question is explicitly procedural.

Retrieved Archival Context:
{context}
"""

prompt_template = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}")
])

def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content)

def ask_lky(question: str, distance_threshold: float = 1.15):
    # Ambil top-4 dokumen beserta skor jarak L2 (makin kecil = makin mirip)
    results_with_scores = vectorstore.similarity_search_with_score(question, k=4)
    retrieved_docs = [doc for doc, _ in results_with_scores]

    context_text = "\n\n---\n\n".join(
        f"[Source: {d.metadata['source_file']} | Type: {d.metadata['source_type']}]\n{d.page_content}"
        for d in retrieved_docs
    )

    chain = prompt_template | llm
    response = chain.invoke({"context": context_text, "question": question})

    # Hanya tampilkan sumber yang benar-benar relevan secara semantik
    relevant_sources = list(dict.fromkeys(
        doc.metadata["source_file"]
        for doc, score in results_with_scores
        if score < distance_threshold
    ))
    return extract_text(response.content), relevant_sources


def render_archival_sources(sources: list[str]) -> None:
    count_label = f"{len(sources)} TRANSCRIPT" if len(sources) == 1 else f"{len(sources)} TRANSCRIPTS"
    with st.expander(f"Grounded Archival Sources · {count_label}", expanded=True):
        pills_html = "".join(
            f'<span class="lky-source-pill">{html.escape(src)}</span>'
            for src in sources
        )
        st.markdown(f'<div class="lky-source-pills">{pills_html}</div>', unsafe_allow_html=True)


# 5. Sidebar — Archival Dossier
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
        unsafe_allow_html=True
    )

    st.markdown("""
    <hr class="dossier-divider">
    <div class="dossier-section-label">Architecture &amp; Corpus</div>
    <div class="dossier-specs">
        <div class="dossier-spec-row">
            <span class="dossier-spec-key">Language Model</span>
            <span class="dossier-spec-val">gemini-3.5-flash-lite</span>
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

# 6. Editorial Masthead
st.markdown("""
<header class="lky-masthead">
    <div class="lky-masthead-meta">
        <span class="lky-meta-status"><span class="lky-meta-dot"></span>SINGAPORE POLITICAL ARCHIVE · PRIMARY RECORD</span>
    </div>
    <h1 class="lky-title">What Would Lee Kuan Yew Do?</h1>
    <p class="lky-subtitle">Ask about geopolitics, statecraft, leadership, economic discipline, or modern governance dilemmas.</p>
</header>
""", unsafe_allow_html=True)

# 7. State & Starter Prompts
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

STARTER_PROMPTS = [
    "How should a small country survive surrounded by larger powers?",
    "What qualities make a truly great political leader?",
    "Can a free-market economy coexist with a free-market society?",
    "What do you think about remote work and work-life balance today?"
]

# Tampilkan kartu pemantik editorial 2x2 saat percakapan masih kosong
if not st.session_state.messages:
    with st.container(key="editorial_prompts"):
        st.markdown(
            '<div class="lky-folio-heading">'
            '<span>Selected Inquiries</span>'
            '<span>Select a prompt to consult the record</span>'
            '</div>',
            unsafe_allow_html=True
        )
        for row_start in range(0, len(STARTER_PROMPTS), 2):
            cols = st.columns(2, gap="medium")
            for offset, q in enumerate(STARTER_PROMPTS[row_start:row_start + 2]):
                idx = row_start + offset
                with cols[offset]:
                    if st.button(q, key=f"starter_{idx}", width="stretch", wrap=True):
                        st.session_state.pending_prompt = q
                        st.rerun()

# 8. Render Riwayat Chat
for msg in st.session_state.messages:
    is_assistant = msg["role"] == "assistant"
    avatar = LKY_AVATAR_SVG if is_assistant else USER_AVATAR_SVG
    with st.chat_message(msg["role"], avatar=avatar):
        role_label = "Lee Kuan Yew · Response" if is_assistant else "Inquiry"
        role_cls = "assistant" if is_assistant else "user"
        st.markdown(f'<div class="lky-msg-label {role_cls}">{role_label}</div>', unsafe_allow_html=True)
        st.markdown(msg["content"])
        if is_assistant and show_sources and msg.get("sources"):
            render_archival_sources(msg["sources"])

# 9. Handle Input (dari chat_input atau tombol starter)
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
            unsafe_allow_html=True
        )
        with st.spinner("Shh, Persona is thinking..."):
            answer, sources = ask_lky(user_input)
        st.markdown(answer)
        if show_sources and sources:
            render_archival_sources(sources)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
