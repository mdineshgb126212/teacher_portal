import secrets
from datetime import datetime, timedelta

SESSION_STORE = {}

def create_session(user_id):
    token = secrets.token_hex(32)
    SESSION_STORE[token] = {
        'user_id': user_id,
        'expires': datetime.utcnow() + timedelta(hours=1)
    }
    return token

def get_user_id(token):
    session = SESSION_STORE.get(token)
    if session and session['expires'] > datetime.utcnow():
        return session['user_id']
    return None

def destroy_session(token):
    SESSION_STORE.pop(token, None)