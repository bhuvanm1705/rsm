import streamlit as st
import pandas as pd
import os

from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# ==========================================
# 🔑 API KEY
# ==========================================
import os
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ==========================================
# Streamlit Page
# ==========================================
st.set_page_config(page_title="Road Safety GPT", page_icon="🚧", layout="wide")
st.title("🚧 Road Safety Intervention GPT")

# ==========================================
# Load Data
# ==========================================
@st.cache_resource
def load_data():
    file_name = "GPT_Input_DB(Sheet1).csv"

    if not os.path.exists(file_name):
        st.error(f"❌ File not found: {file_name}")
        return []

    df = pd.read_csv(file_name, encoding="latin1")

    documents = []
    for _, row in df.iterrows():
        content = (
            f"Problem: {row['problem']}.\n"
            f"Category: {row['category']}.\n"
            f"Type: {row['type']}.\n"
            f"Details: {row['data']}"
        )

        metadata = {"code": row["code"], "clause": row["clause"]}
        documents.append(Document(page_content=content, metadata=metadata))

    return documents

# ==========================================
# Build Vectorstore
# ==========================================
@st.cache_resource
def create_vector_db(_docs):
    if not _docs:
        return None

    embed = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vs = FAISS.from_documents(_docs, embed)
    return vs

docs = load_data()
vectorstore = create_vector_db(docs)

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# ==========================================
# Display chat history
# ==========================================
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# User input
prompt = st.chat_input("Describe the issue (e.g. 'Damaged Stop Sign')") or ""

# ==========================================
# MAIN LOGIC
# ==========================================
if prompt:

    # Store user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    if vectorstore:

        # ---------------------------
        # LLM (Updated Groq Model)
        # ---------------------------
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.1
        )

        # ---------------------------
        # Retriever
        # ---------------------------
        retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

        # ---------------------------
        # Prompt template
        # ---------------------------
        template = """
You are a Road Safety Expert. Use the provided context to answer clearly.
If the answer is not found in the context, reply: "I don't know."

Include:
- Relevant IRC Code
- Clause Number

Context:
{context}

Question:
{question}
"""

        prompt_template = ChatPromptTemplate.from_template(template)

        # ---------------------------
        # RAG Chain
        # ---------------------------
        rag_chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt_template
            | llm
            | StrOutputParser()
        )

        # ---------------------------
        # Generate the answer
        # ---------------------------
        answer = rag_chain.invoke(prompt or "")

        # Display response
        with st.chat_message("assistant"):
            st.write(answer)

            # Show citations
            with st.expander("View Official Reference Sources"):
                retrieved_docs = retriever.get_relevant_documents(prompt or "")
                for d in retrieved_docs:
                    st.write(f"- **{d.metadata['code']}** (Clause {d.metadata['clause']})")

        # Save assistant message
        st.session_state.messages.append({"role": "assistant", "content": answer})
