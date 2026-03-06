import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app import create_app, db
from app.models import User, TextHistory

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'TextHistory': TextHistory}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000, host='127.0.0.1')
