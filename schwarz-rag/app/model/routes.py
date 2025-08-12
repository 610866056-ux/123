from flask import Blueprint, render_template, session, request, url_for, redirect
from .function import load_models, save_models, delete_model

model_bp = Blueprint('model', __name__, template_folder='../templates')

@model_bp.route('/model')
def model():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    
    return render_template('index.html', user=user_info, current_page='model')

@model_bp.route('/select_model')
def select_model():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    username  = session.get('name')
    models = load_models(username)
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    return render_template('model.html', user=user_info, custom_names=list(models.keys()), models=models)

@model_bp.route('/config', methods=['POST'])
def config():
    if request.method == 'POST':
        username  = session.get('name')
        models = load_models(username) 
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
        save_models(username, models)
        return redirect(url_for('model.select_model'))
    return render_template('model.html')

@model_bp.route('/delete_model_route', methods=['POST'])
def delete_model_route():
    if request.method == 'POST':
        username  = session.get('name')
        data = request.get_json()  
        customName = data.get('customName')
        delete_model(username, customName)
 
    return redirect(url_for('model.select_model')) 