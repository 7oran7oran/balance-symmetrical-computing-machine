from flask import Flask, redirect, request, jsonify
import time
import hashlib
import random

app = Flask(__name__)

DOMAIN_POOL = [
    'https://webber-fluffy-invention.vercel.app',
    'https://cpanellupdate-2-3-1-zip-vigilant-gi.vercel.app',
    'https://neo-gp-fuzzy-dollop.vercel.app',
    'https://webmail-cpanel-update-2-3-1-zip.vercel.app',
    'https://securemail-general-update-3-3-1-zip.vercel.app'
]

round_robin_index = 0

def get_domain_round_robin():
    global round_robin_index
    domain = DOMAIN_POOL[round_robin_index]
    round_robin_index = (round_robin_index + 1) % len(DOMAIN_POOL)
    return domain

def get_domain_time_based(window_minutes=3):
    """Time-based distribution: 3-minute windows"""
    window_seconds = window_minutes * 60
    time_window = int(time.time() / window_seconds)
    return DOMAIN_POOL[time_window % len(DOMAIN_POOL)]

def get_domain_hash_based(email):
    """Hash-based: Consistent domain for same email"""
    email_hash = int(hashlib.md5(email.encode()).hexdigest(), 16)
    return DOMAIN_POOL[email_hash % len(DOMAIN_POOL)]

def get_domain_random():
    """Random distribution"""
    return random.choice(DOMAIN_POOL)

@app.route('/')
def load_balance():
    email = request.args.get('web', '')
    strategy = request.args.get('strategy', 'hash_based')
    
    # Fast email check
    if not email or '@' not in email or '.' not in email:
        return jsonify({"error": "Use ?web=email@example.com"}), 400
    
    # Select domain based on strategy
    if strategy == 'round_robin':
        target_domain = get_domain_round_robin()
    elif strategy == 'time_based':
        target_domain = get_domain_time_based()
    elif strategy == 'random':
        target_domain = get_domain_random()
    else:  # hash_based (default)
        target_domain = get_domain_hash_based(email)
    
    target_url = f"{target_domain}/?web={email}"
    return redirect(target_url, code=302)

if __name__ == '__main__':
    app.run(debug=True)