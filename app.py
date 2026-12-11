"""
Titik masuk (entrypoint) untuk menjalankan aplikasi web JusTips.

Cara menjalankan:
    .venv/bin/python app.py
"""
import os
from justtips import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
