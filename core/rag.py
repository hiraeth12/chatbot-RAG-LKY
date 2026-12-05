import os
import streamlit as st
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings

from config.prompts import SYSTEM_PROMPT
from config.settings import (
    DEFAULT_DISTANCE_THRESHOLD,
    EMBEDDING_MODEL,
    FAISS_INDEX_PATH,
    LLM_MODEL,
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])


def init_api_key() -> None:
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key and "GOOGLE_API_KEY" in st.secrets:
        api_key = st.secrets["GOOGLE_API_KEY"]

    if not api_key:
        st.error("GOOGLE_API_KEY not found. Add it to .env or Streamlit Secrets.")
        st.stop()

    os.environ["GOOGLE_API_KEY"] = api_key


@st.cache_resource
def load_rag_components():
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = FAISS.load_local(
        FAISS_INDEX_PATH,
        embeddings,
        allow_dangerous_deserialization=True,
    )
    llm = ChatGoogleGenerativeAI(model=LLM_MODEL)
    return vectorstore, llm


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


def ask_lky(
    question: str,
    vectorstore,
    llm,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> tuple[str, list[str]]:
    # Retrieve top-4 chunks with L2 distance scores (lower = more similar)
    results_with_scores = vectorstore.similarity_search_with_score(question, k=4)
    retrieved_docs = [doc for doc, _ in results_with_scores]

    context_text = "\n\n---\n\n".join(
        f"[Source: {d.metadata['source_file']} | Type: {d.metadata['source_type']}]\n{d.page_content}"
        for d in retrieved_docs
    )

    chain = prompt_template | llm
    response = chain.invoke({"context": context_text, "question": question})

    # Only surface sources that pass the semantic distance threshold
    relevant_sources = list(dict.fromkeys(
        doc.metadata["source_file"]
        for doc, score in results_with_scores
        if score < distance_threshold
    ))
    return extract_text(response.content), relevant_sources
