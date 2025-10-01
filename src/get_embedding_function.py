from langchain_openai import OpenAIEmbeddings
from langchain_ollama import OllamaEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embedding_function(model_type="m3e"):
    if model_type == "m3e":
        # M3E base model from HuggingFace
        embeddings = HuggingFaceEmbeddings(
            model_name="moka-ai/m3e-base",  #Chinese
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    elif model_type == "ollama":
        embeddings = OllamaEmbeddings(model="nomic-embed-text")
    elif model_type == "bge-m3":
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-m3",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    elif model_type == "bge-large-en":
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-large-en-v1.5",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    elif model_type == "openai-small":
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    else:
        embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
    
    return embeddings
    # embeddings = BedrockEmbeddings(
    #     credentials_profile_name="default", region_name="us-east-1"
    # )

    # embeddings = OpenAIEmbeddings(
    #     model="text-embedding-3-large",
    #     # With the `text-embedding-3` class
    #     # of models, you can specify the size
    #     # of the embeddings you want returned.
    #     # dimensions=1024
    # )


