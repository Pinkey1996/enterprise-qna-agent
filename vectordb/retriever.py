from langchain_chroma import Chroma

from vectordb.embeddings import get_embedding_model

from vectordb.utils import CHROMA_DIR


embedding_model = get_embedding_model()


vector_db = Chroma(

    persist_directory=str(CHROMA_DIR),

    embedding_function=embedding_model

)


retriever = vector_db.as_retriever(

    search_type="mmr",

    search_kwargs={

        "k": 4,

        "fetch_k": 10

    }

)


def retrieve_documents(question):

    docs = retriever.invoke(question)

    return docs