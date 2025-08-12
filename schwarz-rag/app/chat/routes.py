from flask import Blueprint, render_template, session, request, url_for, redirect, Response, json
from services.history.history_tree_chat import load_history_infos
from services.pipeline.simple_pipeline import SimplePipeline 
from services.pipeline.multi_pipeline import MultiPipeline
from services.pipeline.rag_pipeline import RAGPipeline 
from services.pipeline.web_pipeline import WebPipeline

chat_bp = Blueprint('chat', __name__, template_folder='../templates')

@chat_bp.route('/chat')
def chat():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    return render_template('index.html', user=user_info, current_page='chat')

@chat_bp.route('/chat_main')
def chat_main():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    username  = session.get('name')
    history_infos = load_history_infos(username)
    print(history_infos)
    return render_template('chat.html', history_infos=history_infos, current_history = None)


@chat_bp.route('/chat_new')
def chat_new():
    return render_template('chat_new.html')

@chat_bp.route('/chat_message', methods=['POST', 'Get'])
def chat_message():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    history_json = request.form.get('history')
    history = json.loads(history_json) if history_json else None
    username  = session.get('name')
    history_infos = load_history_infos(username)
    pipeline = SimplePipeline(
        username = username,
        history_id = history["history_id"])
    history_contest = pipeline.get_tree_context()
    return render_template(
        'chat.html',
        current_history=history,
        history_infos=history_infos,
        history_contest = history_contest
    )

@chat_bp.route('/query', methods=['POST'])
def query():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    user_input = request.form['user_input']
    use_web = request.form.get('web_option') == 'on'
    use_rag = request.form.get('rag_option') == 'on'
    history_json = request.form.get('history')
    history = json.loads(history_json) if history_json else {"history_id": None}

    username = session.get('name')
    # Determine which pipeline to use based on button presses
    if use_web and use_rag:
        pipeline = MultiPipeline(
        temperature = 0.7,
        max_tokens = 4096,
        username="12",
        model_name = '12',
        dataset_name = 'Schwarz',
        num_retrieved_docs=5,
        history_id=history["history_id"],
        max_results=3,
        max_retries=3
    )
    elif use_web:
        pipeline = WebPipeline(
        temperature = 0.7,
        max_tokens = 4096,
        username="12",
        model_name = '12',
        history_id = history["history_id"],
        max_results =3,
        max_retries = 3,
    )
    elif use_rag:
        pipeline = RAGPipeline(
        username="12",
        model_name = '12',
        dataset_name = 'Schwarz',
        history_id = history["history_id"]
    )
    else:
        pipeline = SimplePipeline(
        username = "12",
        model_name = '12',
        history_id =history["history_id"]
    )

    def generate():
        for chunk in pipeline.query(user_input):
            yield chunk

    return Response(generate(), mimetype='text/plain')