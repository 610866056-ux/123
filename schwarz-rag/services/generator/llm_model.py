import os
import json
from pathlib import Path

from langchain_openai import ChatOpenAI

DATA_FILE = 'models.json'

def get_user_dir(username):
    """Get the user-specific directory path"""
    user_dir = f'users/{username}'
    Path(user_dir).mkdir(parents=True, exist_ok=True)
    return user_dir

def load_models(username):
    """Load models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_FILE)
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def load_model(username, embed_name):
    models = load_models(username)
    if embed_name in models:
        return models[embed_name]
    else:
        print("Can't find LLM model!")
        return False

# Define provider-specific constructor functions
def aliyun_chat_llm(modelType, apiKey, temperature=1.0, max_tokens=4096):
    return ChatOpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=apiKey,
        model=modelType,
        temperature=temperature,
        max_tokens=max_tokens,
        request_timeout=120,
        max_retries=3
    )

def deepseek_chat_llm(modelType, apiKey, temperature=0.7, max_tokens=4096):
    return ChatOpenAI(
        base_url="https://api.deepseek.com/v1",
        api_key=apiKey,
        model=modelType,
        temperature=temperature,
        max_tokens=max_tokens,
        request_timeout=120,
        max_retries=3
    )

# Dispatch map for providers
chat_provider_map = {
    "aliyun": aliyun_chat_llm,
    "deepseek": deepseek_chat_llm,
    # Add more providers here
}

# Unified getter function
def get_chat_model(username = '12', model_name = '12', temperature=0.7, max_tokens=4096):
    model = load_model(username, model_name)
    provider = model['modelName'].lower()
    if provider not in chat_provider_map:
        raise ValueError(f"Unknown chat provider: {provider}\n Please choose {list(chat_provider_map.keys())}")
    return chat_provider_map[provider](modelType = model['modelType'], apiKey = model['apiKey'], temperature=temperature, max_tokens=max_tokens)

if __name__ == "__main__":
    model = load_model('12', "12")
    print(model)
    chat_model = get_chat_model()