from flask import Blueprint, request, jsonify
from config import get_db

status_bp = Blueprint('status', __name__)

@status_bp.route('/status', methods=['GET', 'POST'])
def payment_status():
    if request.method == 'GET':
        user_id = request.args.get('user_id')
    else:
        user_id = request.json.get('U_ID') or request.json.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT is_approved, payment_code FROM users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({'status': 'user not found'}), 404

    cursor.execute("SELECT status FROM payment_requests WHERE user_id = %s ORDER BY id DESC LIMIT 1", (user_id,))
    last_req = cursor.fetchone()
    conn.close()

    if not user['is_approved']:
        return jsonify({'status': 'pending approval'})

    if last_req:
        if last_req['status'] == 'initiated':
            return jsonify({'status': 'pending payment'})
        elif last_req['status'] == 'success':
            return jsonify({'status': 'Already paid'})

    return jsonify({'payment_code': user['payment_code']})