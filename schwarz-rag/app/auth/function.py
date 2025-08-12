import json
import os
from pathlib import Path

DATA_FILE = 'users.json'
USER_DIR = 'users'

def load_users():
    # Ensure the users directory exists
    Path(USER_DIR).mkdir(exist_ok=True)
    
    try:
        with open(os.path.join(USER_DIR, DATA_FILE), 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}

def save_users(users):
    # Ensure the users directory exists
    Path(USER_DIR).mkdir(exist_ok=True)
    
    with open(os.path.join(USER_DIR, DATA_FILE), 'w') as f:
        json.dump(users, f, indent=4)
        
def ensure_user_dir(username):
    user_dir = os.path.join(USER_DIR, username)
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

if __name__ == "__main__":
    # Updated test case
    test_users = {
        "testuser": {
            "name": "testuser",
            "email": "test@example.com",
            "code": "password123"
        }
    }
    save_users(test_users)
    print(load_users())