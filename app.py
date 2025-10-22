from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import init_db, add_user, verify_user
from werkzeug.security import check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Required for session and flash messages

# Initialize database
init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    if 'username' in session:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('SELECT username, email FROM users WHERE username = ?', (session['username'],))
        user_data = c.fetchone()
        conn.close()
        return render_template('about.html', user_data=user_data)
    return render_template('about.html')

@app.route('/act')
def act():
    return render_template('act.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('SELECT password FROM users WHERE username = ?', (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[0], password):
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        flash('Invalid username or password', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if add_user(username, email, password):
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        flash('Username or email already exists', 'error')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('home'))

@app.route('/activity1')
def activity1():
    return render_template('activity1.html')

@app.route('/activity1/home')
def activity1_home():
    return render_template('activity1/home.html')

@app.route('/activity1/root')
def activity1_root():
    return render_template('activity1/root.html')

@app.route('/activity1/activity', methods=['GET', 'POST'])
def activity1_activity():
    submitted_name = None
    if request.method == 'POST':
        submitted_name = request.form.get('name')
    return render_template('activity1/activity.html', submitted_name=submitted_name)

@app.route('/activity2')
def activity2():
    return render_template('activity2.html')

@app.route('/activity2/home')
def activity2_home():
    return render_template('activity2/home.html')

@app.route('/activity2/root')
def activity2_root():
    return render_template('activity2/root.html')

@app.route('/activity3')
def activity3():
    return render_template('activity3.html')

@app.route('/activity3/portfolio', methods=['GET', 'POST'])
def portfolio():
    if 'username' not in session:
        flash('Please login to create/view your portfolio', 'error')
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Get user_id
    c.execute('SELECT id FROM users WHERE username = ?', (session['username'],))
    user_id = c.fetchone()[0]
    
    if request.method == 'POST':
        portfolio_data = {
            'full_name': request.form.get('full_name'),
            'occupation': request.form.get('occupation'),
            'about_me': request.form.get('about_me'),
            'skills': request.form.get('skills'),
            'education': request.form.get('education'),
            'experience': request.form.get('experience')
        }
        
        # Check if portfolio exists
        c.execute('SELECT id FROM portfolios WHERE user_id = ?', (user_id,))
        existing_portfolio = c.fetchone()
        
        if existing_portfolio:
            # Update existing portfolio
            c.execute('''UPDATE portfolios 
                        SET full_name=?, occupation=?, about_me=?, skills=?, education=?, experience=?
                        WHERE user_id=?''',
                     (*portfolio_data.values(), user_id))
        else:
            # Create new portfolio
            c.execute('''INSERT INTO portfolios 
                        (user_id, full_name, occupation, about_me, skills, education, experience)
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                     (user_id, *portfolio_data.values()))
        
        conn.commit()
        flash('Portfolio saved successfully!', 'success')
        
    # Get existing portfolio data
    c.execute('''SELECT full_name, occupation, about_me, skills, education, experience 
                 FROM portfolios WHERE user_id = ?''', (user_id,))
    portfolio_data = c.fetchone()
    conn.close()
    
    if portfolio_data:
        return render_template('activity3/portfolio_display.html', 
                             portfolio=dict(zip(['full_name', 'occupation', 'about_me', 
                                              'skills', 'education', 'experience'], portfolio_data)))
    return render_template('activity3/portfolio_form.html')

if __name__ == '__main__':
    app.run(debug=True)