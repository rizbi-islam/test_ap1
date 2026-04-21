from flask import Blueprint, request, jsonify
from config import get_db, get_client_ip
import uuid

initiate_bp = Blueprint('initiate', __name__)

@initiate_bp.route('/initiate_payment', methods=['POST'])
def initiate_payment():
    data = request.get_json()
    required = ['external_type', 'U_ID', 'f_key', 'Bank_token', 'pyear']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing fields'}), 400

    external_type = data['external_type']
    user_id = data['U_ID']
    f_key = data['f_key']
    bank_token = data['Bank_token']
    pyear = data['pyear']
    client_ip = get_client_ip()

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    # IP whitelist + bank credentials check
    cursor.execute("SELECT whitelisted_ip FROM banks WHERE f_key = %s AND bank_token = %s", (f_key, bank_token))
    bank = cursor.fetchone()
    if not bank:
        conn.close()
        return jsonify({'error': 'Invalid f_key or Bank_token'}), 403
    if bank['whitelisted_ip'] != client_ip:
        conn.close()
        return jsonify({'error': f'IP {client_ip} not whitelisted'}), 403

    cursor.execute("SELECT is_approved FROM users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()
    if not user or not user['is_approved']:
        conn.close()
        return jsonify({'error': 'User not approved'}), 400

    row_id = str(uuid.uuid4()).replace('-', '')[:32]

    cursor.execute("""
        INSERT INTO payment_requests (row_id, user_id, external_type, f_key, bank_token, pyear, status)
        VALUES (%s, %s, %s, %s, %s, %s, 'initiated')
    """, (row_id, user_id, external_type, f_key, bank_token, pyear))
    conn.commit()
    conn.close()

    return jsonify({'row_id': row_id, 'message': 'Payment initiated'}), 200