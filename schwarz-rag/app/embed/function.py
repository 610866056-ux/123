import json
import os
import shutil
from pathlib import Path
from retriever.vector_store import initialize_vector_store, delete_documents_vector
from retriever.embed_model import get_embedding_model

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

def save_embeds(username, models):
    """Save models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_FILE)
    
    with open(file_path, 'w') as f:
        json.dump(models, f, indent=4)

def ensure_embed_dir(username, model_name):
    """Ensure directory exists for a specific model"""
    model_dir = os.path.join(get_user_dir(username), model_name)
    os.makedirs(model_dir, exist_ok=True)
    return model_dir

def delete_embed(username, embed_name):
    """Delete a specific model for a user"""
    models = load_embeds(username)
    if embed_name in models:
        del models[embed_name]
        save_embeds(username, models)
        return True
    return False

DATA_BASE = 'database.json'

def load_databases(username):
    """Load models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_BASE)
    
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    
def load_database(username, database_name):
    models = load_databases(username)
    if database_name in models:
        return models[database_name]
    else:
        print("Can't find Kownledage database !!")
        return False

def save_databases(username, models):
    """Save models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, DATA_BASE)
    
    with open(file_path, 'w') as f:
        json.dump(models, f, indent=4)

def ensure_database_dir(username, model_name):
    """Ensure directory exists for a specific model"""
    model_dir = os.path.join(get_user_dir(username), model_name)
    os.makedirs(model_dir, exist_ok=True)
    return model_dir

def delete_database(username, embed_name):
    """Delete a specific model for a user"""
    models = load_databases(username)
    if embed_name in models:
        del models[embed_name]
        save_databases(username, models)
        folder_path = os.path.join("users", username, embed_name)
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
        return True
    return False

from werkzeug.utils import secure_filename
from datetime import datetime

def file_exists_in_json(json_path, filename):
    try:
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                existing_data = json.load(f)
                return filename in existing_data
    except json.JSONDecodeError:
        pass
    return False


def save_uploaded_file(file, username, database_page):
    if username is None or database_page is None:
        print("Error: username or database_page is None")
        return None
    try:
        upload_dir = os.path.join(
            get_user_dir(username),
            database_page,
            'documents'
        )
        os.makedirs(upload_dir, exist_ok=True)
        filename = secure_filename(file.filename)
        file_path = os.path.join(upload_dir, filename)
        json_path = os.path.join(
            get_user_dir(username),
            database_page,
            'documents.json'
        )
        if file_exists_in_json(json_path, filename):
            print(f"File already exists: {filename}")
            return None
        file.save(file_path)
        return file_path
    except Exception as e:
        print(f"Error saving file: {e}")
        return None

def load_document_info(username, database_page):
    file_path = os.path.join(
        get_user_dir(username),
        database_page,
        'documents.json'
    )
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def get_file_info(file):
    filename = secure_filename(file.filename)
    file_type = filename.split('.')[-1].lower() if '.' in filename else 'unknown'
    upload_time = datetime.now().strftime('%a, %d %b %Y %H:%M')
    return filename, file_type, upload_time

def save_document_info(file, file_path, username, database_page):
    try:
        info_dir = os.path.join(
            get_user_dir(username),
            database_page
        )
        os.makedirs(info_dir, exist_ok=True)
        filename, file_type, upload_time = get_file_info(file)
        json_path = os.path.join(info_dir, 'documents.json')
        existing_data = load_document_info(username, database_page)
        if filename in existing_data:
            print(f"File Info already exists: {filename}")
            return
        document_info = {
            'name': filename,
            'file_type': file_type,
            'upload_time': upload_time,
            'file_path': file_path,
            'parsing_status': 'pending'
        }
        existing_data[filename] = document_info
        # print(len(existing_data))
        databases = load_databases(username)
        databases[database_page]['numDocs'] = len(existing_data)
        save_databases(username, databases)
        with open(json_path, 'w') as f:
            json.dump(existing_data, f, indent=4)
    except Exception as e:
        print(f"Error saving document info: {e}")
        
DOCU_BASE = 'documents.json'

def save_document(username, database_page, models):
    """Save models for a specific user"""
    user_dir = get_user_dir(username)
    file_path = os.path.join(user_dir, database_page, DOCU_BASE)
    
    with open(file_path, 'w') as f:
        json.dump(models, f, indent=4)
      
def check_parsing_status(username, database_page):
    existing_datas = load_document_info(username, database_page)
    print(existing_datas)
    sources = []
    docu_names = []
    for docu_name, document in existing_datas.items():
        status = document.get("parsing_status", "")
        if status == 'pending' or status == 'error':
            sources.append(document.get("file_path", ""))
            document['parsing_status'] = 'embedding'
            docu_names.append(docu_name)
    save_document(username, database_page, existing_datas)
    return docu_names, sources

def delete_document_store(username, database_page, file_name):
    documents = load_document_info(username, database_page)
    if file_name in documents:
        file_path = documents[file_name].get("file_path", "")
        model = load_database(username, database_page)
        embeddings = get_embedding_model(username, model['embedmodel'])
        vector_store = initialize_vector_store(embeddings, user_id=username, store_name=database_page)
        delete_documents_vector(vector_store, file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
        del documents[file_name]
        save_document(username, database_page, documents)
        return True
    return False
    

if __name__ == "__main__":
    current_dir = os.getcwd()
    print(f"当前工作目录: {current_dir}")
    docu_names, sources = check_parsing_status('12', 'embedded')
    print(docu_names)
    print(sources)