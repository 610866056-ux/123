from flask import Blueprint, render_template, session, request, url_for, redirect

# Create a Blueprint named 'blog'
initial_bp = Blueprint('initial', __name__, template_folder='../templates')

@initial_bp.route('/dashboard')
def dashboard():
    if 'name' not in session:
        return redirect(url_for('auth.home'))
    
    # Get user info from session
    user_info = {
        'name': session.get('name'),
    }
    
    return render_template('initial.html', user=user_info)