from binance_client import BinanceClient
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import talib

class SignalEngine:
    def __init__(self):
        self.binance = BinanceClient()
        self.coins = []
    
    def get_historical_data(self, symbol, interval='15m', limit=100):
        """Geçmiş fiyat verilerini al"""
        try:
            klines = self.binance.client.get_klines(
                symbol=symbol, 
                interval=interval, 
                limit=limit
            )
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'trades',
                'taker_buy_base', 'taker_buy_quote', 'ignore'
            ])
            df['close'] = df['close'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            df['volume'] = df['volume'].astype(float)
            return df
        except Exception as e:
            print(f"Veri alma hatası {symbol}: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Teknik göstergeleri hesapla"""
        # RSI
        df['rsi'] = talib.RSI(df['close'], timeperiod=14)
        
        # MACD
        macd, macd_signal, macd_hist = talib.MACD(df['close'])
        df['macd'] = macd
        df['macd_signal'] = macd_signal
        
        # Bollinger Bands
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = talib.BBANDS(df['close'])
        
        # EMA'lar
        df['ema_20'] = talib.EMA(df['close'], timeperiod=20)
        df['ema_50'] = talib.EMA(df['close'], timeperiod=50)
        
        # Volume SMA
        df['volume_sma'] = talib.SMA(df['volume'], timeperiod=20)
        
        return df
    
    def generate_signal(self, coin, current_price):
        """GERÇEK ANALİZ ile sinyal üret"""
        df = self.get_historical_data(coin)
        if df is None or len(df) < 50:
            return None
        
        df = self.calculate_indicators(df)  # DÜZELTİLDİ: Parantez hatası
        
        # Son değerler
        current_rsi = df['rsi'].iloc[-1]
        current_macd = df['macd'].iloc[-1]
        current_macd_signal = df['macd_signal'].iloc[-1]
        current_volume = df['volume'].iloc[-1]
        volume_sma = df['volume_sma'].iloc[-1]
        
        # Trend analizi
        price_above_ema20 = current_price > df['ema_20'].iloc[-1]
        price_above_ema50 = current_price > df['ema_50'].iloc[-1]
        ema20_above_ema50 = df['ema_20'].iloc[-1] > df['ema_50'].iloc[-1]
        
        # Sinyal koşulları
        buy_conditions = [
            current_rsi < 35,  # Oversold
            current_macd > current_macd_signal,  # MACD bullish
            price_above_ema20,  # Kısa trend yukarı
            current_volume > volume_sma * 1.2  # DÜZELTİLDİ: Eksik yorum işareti
        ]
        
        sell_conditions = [
            current_rsi > 65,  # Overbought
            current_macd < current_macd_signal,  # MACD bearish
            not price_above_ema50,  # Uzun trend aşağı
            current_volume > volume_sma * 1.2  # DÜZELTİLDİ: Eksik yorum işareti
        ]
        
        # Güven skoru
        buy_score = sum(buy_conditions)
        sell_score = sum(sell_conditions)
        
        if buy_score >= 3:
            signal_type = 'ALIS'
            stop_loss = current_price * 0.97  # -3%
            take_profit = current_price * 1.06  # +6%
            confidence = buy_score * 25  # %75 güven
            
        elif sell_score >= 3:
            signal_type = 'SATIS'
            stop_loss = current_price * 1.03  # +3%
            take_profit = current_price * 0.94  # -6%
            confidence = sell_score * 25  # %75 güven
            
        else:
            return None  # Sinyal yok
        
        # Türkiye saati
        utc_time = datetime.utcnow()
        turkiye_saati = utc_time + timedelta(hours=3)
        zaman = turkiye_saati.strftime('%H:%M:%S')
        
        return {
            'coin': coin,
            'islem': signal_type,
            'fiyat': current_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'zaman': zaman,
            'confidence': confidence,
            'rsi': current_rsi,
            'volume_ratio': current_volume / volume_sma
        }