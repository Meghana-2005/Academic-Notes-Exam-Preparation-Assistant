import os
from dotenv import load_dotenv
import streamlit as st

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

from prompts import SHORT_ANSWER_PROMPT, LONG_ANSWER_PROMPT


load_dotenv()

INDEX_PATH = "faiss_index"


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


vectorstore = FAISS.load_local(
    INDEX_PATH,
    embeddings,
    allow_dangerous_deserialization=True
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})


llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


st.set_page_config(page_title="Exam Prep Assistant", layout="centered")
st.title("📘 Academic Notes Exam Preparation Assistant")

mode = st.radio("Answer Mode", ["Short Answer", "Long Answer"])
question = st.text_input("Ask an exam-oriented question")

if st.button("Get Answer"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
       
        docs = retriever.invoke(question)
        context = "\n\n".join([doc.page_content for doc in docs])

        
        prompt_text = SHORT_ANSWER_PROMPT if mode == "Short Answer" else LONG_ANSWER_PROMPT

        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=prompt_text
        )

        final_prompt = prompt.format(
            context=context,
            question=question
        )

        
        response = llm.invoke(final_prompt)

        st.subheader("Answer")
        st.write(response.content)
