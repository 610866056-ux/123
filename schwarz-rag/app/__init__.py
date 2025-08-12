from flask import Flask
import os

def create_app():
    app = Flask(__name__, template_folder='templates')
    # Configure session
    app.config['SECRET_KEY'] = 'c686954ae0ff86cf6d4b38e1dd386e07b1646a3ad006ac4b1fc0d6b5b0c8213d'
    from app.auth.routes import auth_bp
    app.register_blueprint(auth_bp)  
    from app.initial.routes import initial_bp
    app.register_blueprint(initial_bp)
    from app.model.routes import model_bp
    app.register_blueprint(model_bp)
    from app.embed.routes import embed_bp
    # app.register_blueprint(embed_bp)
    app.register_blueprint(embed_bp, url_prefix='/database')
    from app.chat.routes import chat_bp
    app.register_blueprint(chat_bp)   

    return app