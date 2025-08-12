import os
import json
from pathlib import Path

from langchain_community.embeddings import (
    OpenAIEmbeddings,
    DashScopeEmbeddings,
)
from langchain_huggingface import HuggingFaceEmbeddings

DATA_FILE = 'embed.json'

def get_user_dir(username):
    """Get the user-specific directory path"""
    user_dir = f'users/{username}'
    Path(user_dir).mkdir(parents=True, exist_ok=True)
    return user_dir

def load_embeds(username):
    """Load models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_FILE)
    
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def load_embedding(username, embed_name):
    models = load_embeds(username)
    if embed_name in models:
        return models[embed_name]
    else:
        print("Can't find Embedding model!")
        return False
    
# Define provider-specific constructor functions
def aliyun_embed_llm(modelType, apiKey):
    return DashScopeEmbeddings(
        model=modelType,
        dashscope_api_key=apiKey
    )

def openai_embed_llm(modelType, apiKey):
    return OpenAIEmbeddings(
        model=modelType,
        openai_api_key=apiKey
    )

def huggingface_embed_llm(model="sentence-transformers/all-MiniLM-L6-v2"):
    return HuggingFaceEmbeddings(model_name=model)

# Dispatch map for providers
embedding_provider_map = {
    "aliyun": aliyun_embed_llm,
    "openai": openai_embed_llm,
    "huggingface": huggingface_embed_llm,
    # Add more providers here
}

# Unified getter function
def get_embedding_model(username = '12', embed_name = '12'):
    model = load_embedding(username, embed_name)
    provider = model['modelName'].lower()
    if provider not in embedding_provider_map:
        raise ValueError(f"Unknown embedding provider: {provider}\n Please choose {list(embedding_provider_map.keys())}")
    return embedding_provider_map[provider](modelType = model['modelType'], apiKey = model['apiKey'])

if __name__ == "__main__":
    model = load_embedding('12', "12")
    print(model)
    embeddings = get_embedding_model()
