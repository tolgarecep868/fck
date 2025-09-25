from flask import Flask
from threading import Thread
from main import ProfessionalCryptoBot  # DÜZELTİLDİ: Sınıf ismi değişti

app = Flask(__name__)

@app.route('/')
def home():
    return "🚀 Crypto Signal Bot Aktif!"

@app.route('/health')
def health():
    return "OK"

def run_flask():
    app.run(host='0.0.0.0', port=10000, debug=False)

def keep_alive():
    server = Thread(target=run_flask)
    server.start()

if __name__ == "__main__":
    keep_alive()
    bot = ProfessionalCryptoBot()  # DÜZELTİLDİ: Sınıf ismi değişti
    bot.run()