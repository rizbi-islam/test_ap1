from flask import Flask, render_template
from flask_cors import CORS
from status_api import status_bp
from initiate_api import initiate_bp
from confirm_api import confirm_bp
from bank_simulator import bank_bp

app = Flask(__name__)
CORS(app)

# Register all blueprints
app.register_blueprint(status_bp)
app.register_blueprint(initiate_bp)
app.register_blueprint(confirm_bp)
app.register_blueprint(bank_bp)

@app.route('/')
def test_ui():
    return render_template('test_ui.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)