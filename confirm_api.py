from flask import Blueprint, request, jsonify
from config import get_db
import requests

confirm_bp = Blueprint('confirm', __name__)

@confirm_bp.route('/confirm_payment', methods=['POST'])
def confirm_payment():
    data = request.get_json()
    required = ['pstatus', 'row_Id', 'U_ID', 'transaction_id', 'total_ammount']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing fields'}), 400

    pstatus = data['pstatus']
    row_id = data['row_Id']
    user_id = data['U_ID']
    transaction_id = data['transaction_id']
    total_amount = data['total_ammount']

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    # Fetch the pending payment request
    cursor.execute("""
        SELECT id, status, bank_token FROM payment_requests 
        WHERE row_id = %s AND user_id = %s
    """, (row_id, user_id))
    req = cursor.fetchone()
    if not req:
        conn.close()
        return jsonify({'error': 'Invalid row_Id or U_ID'}), 404
    if req['status'] != 'initiated':
        conn.close()
        return jsonify({'error': f'Payment already {req["status"]}'}), 400

    # --- Bank verification step (future requirement) ---
    # Get bank's verification URL from `banks` table using bank_token
    cursor.execute("SELECT bank_verification_url FROM banks WHERE bank_token = %s", (req['bank_token'],))
    bank_row = cursor.fetchone()
    if bank_row:
        verify_url = bank_row['bank_verification_url']
        try:
            verify_payload = {
                "bank_token": req['bank_token'],
                "row_id": row_id,
                "amount": float(total_amount),
                "transaction_id": transaction_id
            }
            resp = requests.post(verify_url, json=verify_payload, timeout=5)
            if resp.status_code == 200 and resp.json().get('verified'):
                # Bank approved
                pass
            else:
                conn.close()
                return jsonify({'error': 'Bank verification failed'}), 400
        except Exception as e:
            conn.close()
            return jsonify({'error': f'Bank unreachable: {str(e)}'}), 500
    else:
        # No bank config – fallback (should not happen in production)
        conn.close()
        return jsonify({'error': 'Bank configuration missing'}), 500
    # --- End of bank verification ---

    # Update payment to success
    cursor.execute("""
        UPDATE payment_requests 
        SET status = 'success', transaction_id = %s, total_amount = %s, pstatus = %s
        WHERE row_id = %s
    """, (transaction_id, total_amount, pstatus, row_id))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Payment confirmed successfully'}), 200