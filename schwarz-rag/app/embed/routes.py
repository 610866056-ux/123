from flask import Blueprint, render_template, session, request, url_for, redirect, send_file
import os
import json
from .function import load_embeds, save_embeds, delete_embed
from .function import load_database, load_databases, save_databases, delete_database
from .function import save_uploaded_file, save_document_info, load_document_info
from .function import check_parsing_status, save_document, delete_document_store
from services.embedding.vector_store import document_embedding
from services.embedding.embed_model import get_embedding_model
import threading

embed_bp = Blueprint('embed', __name__, template_folder='../templates')

def async_task_embedding(username, database_page):
    model = load_database(username, database_page)
    embeddings = get_embedding_model(username, model['embedmodel'])
    docu_names, _ = check_parsing_status(username, database_page)
    documents_info = load_document_info(username, database_page)
    for document in docu_names:
        file_path = documents_info[document]['file_path']
        vector_store, source_asy = document_embedding([file_path], username, database_page, embeddings)
        if vector_store:
            documents_info[document]['parsing_status'] = 'success'
        else:
            documents_info[document]['parsing_status'] = 'error'
        save_document(username, database_page, documents_info)
    print(f"Embedding completed for source: {source_asy}")
    return vector_store

@embed_bp.route('/embed')
def embed():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    
    return render_template('index.html', user=user_info, current_page='dataset')

@embed_bp.route('/select_embed')
def select_embed():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    username  = session.get('name')
    models = load_embeds(username)    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    
    return render_template('embed_model.html', user=user_info, custom_names=list(models.keys()), models=models)

@embed_bp.route('/embedconfig', methods=['POST'])
def embedconfig():
    if request.method == 'POST':
        username  = session.get('name')
        models = load_embeds(username) 
        customName = request.form.get('customName')
        modelName = request.form.get('modelName')
        apiKey = request.form.get('apiKey')
        modelType = request.form.get('modelType')
        
        models[customName] = {
            "customName": customName,
            "modelName": modelName,
            "apiKey": apiKey,
            "modelType": modelType
        }
        save_embeds(username, models)
        return redirect(url_for('embed.select_embed'))
    return render_template('embed_model.html')

@embed_bp.route('/delete_embed_route', methods=['POST'])
def delete_embed_route():
    if request.method == 'POST':
        username  = session.get('name')
        data = request.get_json()  
        customName = data.get('customName')
        delete_embed(username, customName)
 
    return redirect(url_for('embed.select_embed'))

@embed_bp.route('/source_embed')
def source_embed():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    username  = session.get('name')
    models = load_databases(username)
    embedmodels = load_embeds(username)
    return render_template('knowledge_base.html', user=user_info, custom_names=list(models.keys()), models=models, embedmodels=list(embedmodels.keys()))

@embed_bp.route('/databaseconfig', methods=['POST'])
def databaseconfig():
    if request.method == 'POST':
        username  = session.get('name')
        models = load_databases(username) 
        customName = request.form.get('customName')
        numDocs = 0
        modelName = request.form.get('embedmodel')
        embedmodels = load_embeds(username)
        
        models[customName] = {
            "customName": customName,
            "numDocs": numDocs,
            "embedmodel": modelName,
            "modelName": embedmodels[modelName]["modelName"],
            "modelType": embedmodels[modelName]["modelType"]
        }
        save_databases(username, models)
    return redirect(url_for('embed.source_embed'))

@embed_bp.route('/delete_knowledge_base', methods=['POST'])
def delete_knowledge_base():
    if request.method == 'POST':
        username  = session.get('name')
        customName = request.form.get('customName')
        delete_database(username, customName)
 
    return redirect(url_for('embed.source_embed'))

@embed_bp.route('/embedding', methods=['POST'])
def embedding():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    database_page = session.get('database_page')
    username = session.get('name')
    database_page=request.form.get('customName')
    session['database_page'] = database_page
    documents = load_document_info(username, database_page)
    return render_template('embed_source.html', database_page=database_page, documents=documents)

@embed_bp.route('/embed_source_page')
def embed_source_page():
    if "database_page" not in session:
        return redirect(url_for('embed.source_embed'))
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    username = session.get('name')
    database_page  = session.get('database_page')
    documents = load_document_info(username, database_page)
    thread = threading.Thread(target=async_task_embedding, args=(username, database_page))
    thread.start()
    return render_template('embed_source.html', database_page=database_page, documents=documents)

@embed_bp.route('/upload', methods=['POST'])
def upload():
    if "database_page" not in session:
        return redirect(url_for('embed.source_embed'))
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    database_page = session.get('database_page')
    username = session.get('name')
    
    # Check if files were uploaded
    if 'file' not in request.files:
        return redirect(url_for('embed.source_embed'))
    
    files = request.files.getlist('file')
    
    # Process each uploaded file
    for file in files:
        if file.filename == '':
            continue  # Skip empty files
        
        # Save the physical file
        file_path = save_uploaded_file(file, username, database_page)
        
        if file_path:
            # Create and save document info
            save_document_info(file, file_path, username, database_page)
    thread = threading.Thread(target=async_task_embedding, args=(username, database_page))
    thread.start()
    return redirect(url_for('embed.embed_source_page'))

@embed_bp.route('/download')
def download():
    file = request.args.get('file')
    file = json.loads(file)
    state = int(request.args.get('state'))
    print(state)
    if not file:
        # abort(Response('Hello'))
        return redirect(url_for('embed.embed_source_page'))
        
    file_path = file["file_path"]
    base_dir = os.getcwd()
    absolute_path = os.path.join(base_dir, file_path)
    if not os.path.exists(absolute_path):
        return redirect(url_for('embed.embed_source_page'))
    print(absolute_path)
    print(state)
    return send_file(
        absolute_path,
        as_attachment=state,
        download_name=file["name"]
    )

@embed_bp.route('/delete_document')
def delete_document():
    file_name = request.args.get('file_name')
    if "database_page" not in session:
        return redirect(url_for('embed.source_embed'))
    if 'name' not in session:
        return redirect(url_for('auth.home'))  
    database_page = session.get('database_page')
    username = session.get('name')    
    delete_document_store(username, database_page, file_name)
    return redirect(url_for('embed.embed_source_page'))