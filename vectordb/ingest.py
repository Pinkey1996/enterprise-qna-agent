from langchain_community.document_loaders import PyPDFDirectoryLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_chroma import Chroma

from vectordb.embeddings import get_embedding_model

from vectordb.metadata import enrich_metadata

from vectordb.utils import DOCUMENTS_DIR, CHROMA_DIR


print("=" * 60)
print("Loading PDF Documents...")
print("=" * 60)

loader = PyPDFDirectoryLoader(str(DOCUMENTS_DIR))

documents = loader.load()

print(f"Loaded {len(documents)} pages")


documents = enrich_metadata(documents)


splitter = RecursiveCharacterTextSplitter(

    chunk_size=500,

    chunk_overlap=100

)

chunks = splitter.split_documents(documents)

print(f"Created {len(chunks)} chunks")


embedding_model = get_embedding_model()


vector_db = Chroma.from_documents(

    documents=chunks,

    embedding=embedding_model,

    persist_directory=str(CHROMA_DIR)

)

print("=" * 60)
print("Vector Database Created Successfully")
print("=" * 60)