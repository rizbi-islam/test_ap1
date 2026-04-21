from flask import Blueprint, request, jsonify

bank_bp = Blueprint('bank', __name__)

@bank_bp.route('/bank/verify', methods=['POST'])
def verify_payment():
    """
    Bank verifies the transaction details before final confirmation.
    Expected JSON:
    {
        "bank_token": "TEST_BANK_TOKEN_123",
        "row_id": "...",
        "amount": 100.00,
        "transaction_id": "TXN123"
    }
    Returns: {"verified": true, "status": "SUCCESS"} or error.
    """
    data = request.get_json()
    bank_token = data.get('bank_token')
    row_id = data.get('row_id')
    amount = data.get('amount')
    transaction_id = data.get('transaction_id')

    # In real scenario, bank would check with its own records
    if bank_token == 'TEST_BANK_TOKEN_123' and amount and transaction_id:
        return jsonify({"verified": True, "bank_status": "SUCCESS"}), 200
    else:
        return jsonify({"verified": False, "reason": "Invalid bank token or missing data"}), 400