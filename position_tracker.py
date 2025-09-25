import time
from binance_client import BinanceClient
from telegram_bot import TelegramBot

class PositionTracker:
    def __init__(self):
        self.binance = BinanceClient()
        self.telegram = TelegramBot()
        self.active_positions = {}
    
    def add_position(self, signal):
        """Yeni pozisyon ekle"""
        self.active_positions[signal['coin']] = {
            **signal,
            'entry_time': time.time(),
            'max_wait_time': 86400  # 24 saat
        }
        print(f"Yeni pozisyon eklendi: {signal['coin']}")
    
    def check_positions(self):
        """Aktif pozisyonları kontrol et (TP/SL)"""
        if not self.active_positions:
            return
        
        closed_positions = []
        
        for coin, position in list(self.active_positions.items()):
            current_price = self.binance.get_current_price(coin)
            
            if not current_price:
                continue
            
            # TP/SL kontrolü
            close_reason = self.check_price_targets(position, current_price)
            
            # Zaman aşımı kontrolü (24 saat)
            time_out = self.check_timeout(position)
            
            if close_reason:
                self.send_close_notification(coin, position, current_price, close_reason)
                closed_positions.append(coin)
            elif time_out:
                self.send_close_notification(coin, position, current_price, "24 SAAT DOLDU")
                closed_positions.append(coin)
        
        # Kapanan pozisyonları temizle
        for coin in closed_positions:
            del self.active_positions[coin]
            print(f"Pozisyon kapatıldı: {coin}")
    
    def check_price_targets(self, position, current_price):
        """TP/SL kontrolü"""
        if position['islem'] == 'ALIS':
            if current_price >= position['take_profit']:
                return "TP HEDEF"
            elif current_price <= position['stop_loss']:
                return "STOP LOSS"
        else:  # SATIS
            if current_price <= position['take_profit']:
                return "TP HEDEF"
            elif current_price >= position['stop_loss']:
                return "STOP LOSS"
        return None
    
    def check_timeout(self, position):
        """24 saat kontrolü"""
        elapsed_time = time.time() - position['entry_time']
        return elapsed_time >= position['max_wait_time']
    
    def send_close_notification(self, coin, position, close_price, reason):
        """Kapanış bildirimi gönder"""
        # Kar/zarar hesapla
        price_diff = close_price - position['fiyat']
        percent_change = (price_diff / position['fiyat']) * 100
        
        emoji = "💰" if percent_change > 0 else "💸"
        result_emoji = "✅" if percent_change > 0 else "❌"
        
        # Zamanı formatla
        entry_time_str = time.strftime('%H:%M:%S', time.localtime(position['entry_time']))
        close_time_str = time.strftime('%H:%M:%S')
        
        # Süreyi hesapla
        duration = time.time() - position['entry_time']
        hours = int(duration // 3600)
        minutes = int((duration % 3600) // 60)
        
        message = f"""
{emoji} <b>POZİSYON KAPANDI - {coin}</b>
{result_emoji} <b>Sonuç:</b> {percent_change:+.2f}%

⏰ <b>Açılış:</b> {entry_time_str}
🔚 <b>Kapanış:</b> {close_time_str}
⏱️ <b>Süre:</b> {hours}sa {minutes}dk

📊 <b>Sebep:</b> {reason}
💰 <b>Giriş:</b> {position['fiyat']:.8f} USDT
🎯 <b>Çıkış:</b> {close_price:.8f} USDT

🛡️ <b>Stop:</b> {position['stop_loss']:.8f} USDT
🎯 <b>Hedef:</b> {position['take_profit']:.8f} USDT
        """
        
        self.telegram.send_custom_message(message)
    
    def get_active_positions_count(self):
        """Aktif pozisyon sayısını döndür"""
        return len(self.active_positions)