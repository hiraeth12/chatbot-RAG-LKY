Refactor the monolithic `app.py` Streamlit application into a clean, modular directory structure following strict separation of concerns.

### Target Directory Structure

```text
.
├── app.py                  # Main entry point (session state, flow orchestration)
├── assets/
│   └── styles.css          # Extracted CSS styles
├── config/
│   ├── __init__.py
│   ├── settings.py         # Model names, FAISS index path, distance threshold, starter prompts
│   └── prompts.py          # SYSTEM_PROMPT constant
├── core/
│   ├── __init__.py
│   └── rag.py              # API key initialization, @st.cache_resource RAG loader, extract_text(), ask_lky()
└── ui/
    ├── __init__.py
    ├── assets.py           # SVG constants (ARCHIVE_FAVICON_SVG, LKY_AVATAR_SVG, USER_AVATAR_SVG)
    └── components.py       # UI rendering functions

```

### Detailed Refactoring Instructions

1. **`assets/styles.css`**

- Extract the entire `<style>...</style>` block from `app.py` into `assets/styles.css` (without the `<style>` HTML tags).

2. **`config/settings.py` & `config/prompts.py**`

- Move configuration constants to `config/settings.py`:
- `EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"`
- `LLM_MODEL = "gemini-3.5-flash-lite"`
- `FAISS_INDEX_PATH = "faiss_lky_index"`
- `DEFAULT_DISTANCE_THRESHOLD = 1.15`
- `STARTER_PROMPTS` list

- Move `SYSTEM_PROMPT` verbatim into `config/prompts.py`.

3. **`core/rag.py`**

- Create `init_api_key()` to load `GOOGLE_API_KEY` from `.env` or `st.secrets`, calling `st.error()` and `st.stop()` if missing.
- Move `load_rag_components()` (preserving `@st.cache_resource`), `extract_text()`, and `ask_lky()` here, importing constants from `config.settings` and `config.prompts`.
- Ensure `ask_lky()` accepts `(question: str, vectorstore, llm, distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD)` so it remains decoupled from global variables.

4. **`ui/assets.py` & `ui/components.py**`

- Move `ARCHIVE_FAVICON_SVG`, `LKY_AVATAR_SVG`, and `USER_AVATAR_SVG` to `ui/assets.py`.
- Implement clean UI functions in `ui/components.py`:
- `inject_custom_css(css_path: str = "assets/styles.css") -> None`: Reads the CSS file using `pathlib.Path` and injects it via `st.markdown(..., unsafe_allow_html=True)`.
- `render_sidebar() -> bool`: Renders the archival dossier sidebar, handles the `Clear Conversation` button reset/rerun, and returns the `show_sources` toggle boolean.
- `render_masthead() -> None`: Renders the editorial masthead header.
- `render_starter_prompts() -> None`: Renders the 2x2 starter prompt grid when `st.session_state.messages` is empty and sets `st.session_state.pending_prompt`.
- `render_archival_sources(sources: list[str]) -> None`: Renders the grounded archival sources expander with escaped HTML pills.
- `render_chat_history(messages: list[dict], show_sources: bool) -> None`: Iterates through `messages` and renders user/assistant chat bubbles and optional source pills.

5. **`app.py`**

- Keep `st.set_page_config(...)` as the very first Streamlit command at the top of `app.py`.
- Orchestrate the app cleanly using imports from `config`, `core`, and `ui`.
- Preserve the exact session state keys (`messages`, `pending_prompt`), chat input handling, spinner text (`"Shh, Persona is thinking..."`), and visual styling without any regression.

### Verification

- After creating the files, verify that all imports resolve cleanly, there are no circular dependencies, and run a syntax/import check (`python -m py_compile app.py config/*.py core/*.py ui/*.py`) to ensure zero errors.

```

```
