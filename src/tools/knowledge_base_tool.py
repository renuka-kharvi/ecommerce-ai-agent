

from langchain.tools import tool
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

embedding=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
db=Chroma(embedding_function=embedding,persist_directory="chroma_db")

@tool
def search_knowledge_base(query:str)->str:
    """search policies, FQAs  manual from PDFs"""
    

    
    docs=db.similarity_search(query,k=3)
    
    if not docs:
        return "NO_KB_ANSWER"
    return "\n\n".join(d.page_content for d in docs)
    