from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma



def ingest_pdf():
    loader=PyPDFLoader("src/data/policies.pdf")
    docs=loader.load()
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks=splitter.split_documents(docs)
    
    embeddings=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    Chroma.from_documents(documents=chunks,embedding=embeddings,persist_directory="chroma_db")

if __name__=="__main__":
    ingest_pdf()
