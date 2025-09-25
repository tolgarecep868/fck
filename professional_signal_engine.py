import pandas as pd
import numpy as np
import talib
from binance_client import BinanceClient
from datetime import datetime, timedelta
import time

class ProfessionalSignalEngine:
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
            # Veri tiplerini düzelt
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            return df
        except Exception as e:
            print(f"📊 Veri alma hatası {symbol}: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Teknik göstergeleri hesapla"""
        try:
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
            df['volume_sma_20'] = talib.SMA(df['volume'], timeperiod=20)
            
            return df
        except Exception as e:
            print(f"📈 Indicator hatası: {e}")
            return df
    
    def analyze_coin(self, coin):
        """Coin'i derinlemesine analiz et"""
        try:
            current_price = self.binance.get_current_price(coin)
            if not current_price:
                return None
            
            df = self.get_historical_data(coin)
            if df is None or len(df) < 50:
                return None
            
            df = self.calculate_indicators(df)
            if df is None:
                return None
            
            # Son değerler
            current_rsi = df['rsi'].iloc[-1]
            current_macd = df['macd'].iloc[-1]
            current_macd_signal = df['macd_signal'].iloc[-1]
            current_volume = df['volume'].iloc[-1]
            volume_sma = df['volume_sma_20'].iloc[-1]
            
            # Trend analizi
            price_above_ema20 = current_price > df['ema_20'].iloc[-1]
            price_above_ema50 = current_price > df['ema_50'].iloc[-1]
            ema20_above_ema50 = df['ema_20'].iloc[-1] > df['ema_50'].iloc[-1]
            
            # Sinyal koşulları - ALIŞ
            buy_conditions = [
                current_rsi < 35,  # Oversold
                current_macd > current_macd_signal,  # MACD bullish
                price_above_ema20 or price_above_ema50,  # Trend desteği
                current_volume > volume_sma * 1.1  # Volume artışı
            ]
            
            # Sinyal koşulları - SATIŞ
            sell_conditions = [
                current_rsi > 65,  # Overbought
                current_macd < current_macd_signal,  # MACD bearish
                not price_above_ema50,  # Trend direnci
                current_volume > volume_sma * 1.1  # Volume artışı
            ]
            
            buy_score = sum(buy_conditions)
            sell_score = sum(sell_conditions)
            
            if buy_score >= 3:
                signal_type = 'ALIS'
                stop_loss = current_price * 0.97  # -3%
                take_profit = current_price * 1.06  # +6%
                confidence = min(95, buy_score * 25)  # %75-95 güven
                
            elif sell_score >= 3:
                signal_type = 'SATIS'
                stop_loss = current_price * 1.03  # +3%
                take_profit = current_price * 0.94  # -6%
                confidence = min(95, sell_score * 25)
                
            else:
                return None  # Sinyal yok
            
            # Türkiye saati
            utc_time = datetime.utcnow()
            turkiye_saati = utc_time + timedelta(hours=3)
            zaman = turkiye_saati.strftime('%H:%M:%S')
            
            return {
                'coin': coin,
                'islem': signal_type,
                'fiyat': round(current_price, 8),
                'stop_loss': round(stop_loss, 8),
                'take_profit': round(take_profit, 8),
                'zaman': zaman,
                'confidence': confidence,
                'rsi': round(current_rsi, 2),
                'volume_boost': round(current_volume / volume_sma, 2),
                'conditions_met': max(buy_score, sell_score)
            }
            
        except Exception as e:
            print(f"🔴 Analiz hatası {coin}: {e}")
            return None
    
    def analyze_coins(self):
        """Tüm coinleri analiz et"""
        if not self.coins:
            self.coins = self.binance.get_top_coins()[:15]  # İlk 15 coin
        
        signals = []
        print(f"🔍 {len(self.coins)} coin analiz ediliyor...")
        
        for coin in self.coins:
            signal = self.analyze_coin(coin)
            if signal and signal['confidence'] > 70:  # %70'ten yüksek güven
                signals.append(signal)
                print(f"✅ {coin} - {signal['islem']} (%{signal['confidence']} güven)")
        
        return signals