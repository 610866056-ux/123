import json
import os
from pathlib import Path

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

def save_models(username, models):
    """Save models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_FILE)
    
    with open(file_path, 'w') as f:
        json.dump(models, f, indent=4)

def ensure_model_dir(username, model_name):
    """Ensure directory exists for a specific model"""
    model_dir = os.path.join(get_user_dir(username), model_name)
    os.makedirs(model_dir, exist_ok=True)
    return model_dir

def delete_model(username, model_name):
    """Delete a specific model for a user"""
    models = load_models(username)
    if model_name in models:
        del models[model_name]
        save_models(username, models)
        return True
    return False

if __name__ == "__main__":
    # Test case
    test_models = {
        "deepseek1": {
            "modelName": "DeepSeek",
            "apiKey": "api-1243124324",
            "modelType": "deepseek-chat"
        }
    }
    save_models("test_user", test_models)
    print(load_models("test_user"))
    models = load_models("test_user")
    print(models.keys())
    # 测试删除功能
    delete_result = delete_model("12", "12")
    if delete_result:
        print("模型删除成功")
    else:
        print("模型不存在，删除失败")
    print(load_models("test_user"))    