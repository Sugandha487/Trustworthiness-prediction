from flask import Flask, render_template, request, redirect, url_for, session
import time
import random
import pickle
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'

model_path = os.path.join(os.path.dirname(__file__), 'trust_model.pkl')
try:
    with open(model_path, 'rb') as f:
        trust_model = pickle.load(f)
except FileNotFoundError:
    print(f"Warning: Trust model file not found at {model_path}. Trust features will not be used.")
    trust_model = None

users = {
    'admin': {
        'password': 'admin123',
        'failed_attempts': 0,
        'login_frequency': 0,
        'avg_session_duration': 15, #in mins
        'device_change_count': 0,
        'location_variance': 0.5,  #in km
        'time_since_last_login': 5,  #in mins
        'suspicious_activity_score': 0.1,
        '2fa_code': '',
        '2fa_expiry': 0,
    }
}

device_log = {}


def get_ip():
    return request.remote_addr


def update_trust(ip):
    data = device_log.get(ip, {'failed_attempts': 0, 'trustworthy': True})
    if data['failed_attempts'] >= 50:
        data['trustworthy'] = False
    device_log[ip] = data


@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        user = request.form['username']
        password = request.form['password']
        ip = get_ip()

        if user in users:
            if users[user]['password'] == password:
                # Reset failed attempts for success
                users[user]['failed_attempts'] = 0
                users[user]['login_frequency'] += 1
                users[user]['time_since_last_login'] = 0  # Reset to 0 minutes after successful login
                users[user]['suspicious_activity_score'] = 0.1  # Reset suspicion score after success

                code = str(random.randint(100000, 999999))
                users[user]['2fa_code'] = code
                users[user]['2fa_expiry'] = time.time() + 60
                print(f"[2FA] Verification code for {user}: {code}")
                session['username'] = user
                return redirect(url_for('verify'))
            else:
                users[user]['failed_attempts'] += 1
                # Collect data for the failed login attempt
                device_log[ip] = device_log.get(ip, {'failed_attempts': 0, 'trustworthy': True})
                device_log[ip]['failed_attempts'] += 1
                update_trust(ip)
                error = 'Invalid credentials'
        else:
            # Handle wrong username
            error = 'Invalid credentials'
            device_log[ip] = device_log.get(ip, {'failed_attempts': 0, 'trustworthy': True})
            device_log[ip]['failed_attempts'] += 1
            update_trust(ip)
            return render_template('login.html', error=error)

    return render_template('login.html', error=error)


@app.route('/verify', methods=['GET', 'POST'])
def verify():
    user = session.get('username')
    if not user:
        return redirect(url_for('login'))

    error = None
    if request.method == 'POST':
        code = request.form['code']
        if code == users[user]['2fa_code'] and time.time() <= users[user]['2fa_expiry']:
            ip = get_ip()
            if ip not in device_log:
                device_log[ip] = {
                    'failed_attempts': 0,
                    'trustworthy': True,
                    'login_frequency': 1
                }
            else:
                device_log[ip]['login_frequency'] = device_log[ip].get('login_frequency', 0) + 1

            update_trust(ip)
            return redirect(url_for('dashboard'))
        else:
            error = 'Invalid or expired code'
    return render_template('verify.html', error=error)
@app.route('/dashboard')
def dashboard():
    user = session.get('username')
    if not user:
        return redirect(url_for('login'))

    ip = get_ip()
    trust_data = device_log.get(ip, {'trustworthy': True})
    status = "Trusted" if trust_data['trustworthy'] else "Untrusted"
    return render_template('dashboard.html', username=user, trust_status=status)


@app.route('/device_log')
def device_log_page():
    return render_template('device_log.html', device_log=device_log)


@app.route('/logout')
def logout():
    session.clear()
    # Update the session duration and login frequency after logout
    user = session.get('username')
    if user:
        users[user]['avg_session_duration'] = (users[user]['avg_session_duration'] + time.time() - users[user].get(
            'session_start', time.time())) / 2
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
