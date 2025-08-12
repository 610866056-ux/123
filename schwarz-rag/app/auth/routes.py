from flask import Blueprint, render_template, request, redirect, url_for, session
from .function import load_users, save_users

auth_bp = Blueprint('auth', __name__, template_folder='../templates')
@auth_bp.route('/')
def home():
    return render_template('login.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_users()
        name = request.form.get('name')
        code = request.form.get('code')
        if not name or not code:
            return redirect(url_for('auth.home'))
            
        if name in users and users[name]['code'] == code:
            session['name'] = name
            return redirect(url_for('initial.dashboard'))
        else:
            error = 'Invalid username or password'
            return render_template('login.html', error=error)
        
    return redirect(url_for('auth.home'))
    
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        users = load_users()
        name = request.form.get('name')
        email = request.form.get('email')
        code = request.form.get('code')
        confirm_code = request.form.get('confirm_code')
        
        if not name or not code:
            error = "Please provide both username and password"
            return render_template('register.html', error=error)
        
        if name in users:
            error = "Username already exists"
            return render_template('register.html', error=error)
        
        # Check if email exists in any user
        if any(user.get('email') == email for user in users.values()):
            error = "Email already exists"
            return render_template('register.html', error=error)
        
        if code != confirm_code:
            error = "confirm code is wrong"
            return render_template('register.html', error=error)
            
        # Save user with all details
        users[name] = {
            "name": name,
            "email": email,
            "code": code
        }
        save_users(users)
        success = 'Registration successful!'
        return render_template('register.html', success=success)
    
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session.pop('name', None)
    return redirect(url_for('auth.home'))