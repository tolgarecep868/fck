import os
from binance.client import Client

# Environment variables'dan oku
BINANCE_API_KEY = os.environ.get('BINANCE_API_KEY')
BINANCE_SECRET_KEY = os.environ.get('BINANCE_SECRET_KEY')
TOP_COINS_COUNT = int(os.environ.get('TOP_COINS_COUNT', '10'))

class BinanceClient:
    def __init__(self):
        if BINANCE_API_KEY and BINANCE_SECRET_KEY:
            self.client = Client(BINANCE_API_KEY, BINANCE_SECRET_KEY, testnet=True)
        else:
            self.client = None
            print("❌ Binance API key'leri eksik!")
    
    def get_top_coins(self):
        """MarketCap'a göre top coinleri getir"""
        if not self.client:
            return ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']  # Fallback
            
        try:
            tickers = self.client.get_ticker()
            usdt_pairs = [ticker for ticker in tickers if ticker['symbol'].endswith('USDT')]
            sorted_pairs = sorted(usdt_pairs, key=lambda x: float(x['volume']), reverse=True)
            top_coins = [pair['symbol'] for pair in sorted_pairs[:TOP_COINS_COUNT]]
            return top_coins
        except Exception as e:
            print(f"Binance hatası: {e}")
            return ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
    
    def get_current_price(self, symbol):
        """Coin'in anlık fiyatını getir"""
        if not self.client:
            return 45000.0  # Fallback price
            
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"Fiyat alma hatası {symbol}: {e}")
            return None