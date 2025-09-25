import os
import time
import schedule
from professional_signal_engine import ProfessionalSignalEngine
from telegram_bot import TelegramBot
from position_tracker import PositionTracker

# 30 dakika (1800 saniye)
CHECK_INTERVAL = int(os.environ.get('CHECK_INTERVAL', '1800'))

class ProfessionalCryptoBot:  # DÜZELTİLDİ: İsim değişikliği
    def __init__(self):
        self.signal_engine = ProfessionalSignalEngine()
        self.telegram_bot = TelegramBot()
        self.position_tracker = PositionTracker()
        self.performance_stats = {'total_signals': 0, 'high_confidence_signals': 0}
    
    def check_signals(self):
        """Profesyonel sinyal kontrolü"""
        print("🔍 Profesyonel analiz başlatılıyor...")
        
        signals = self.signal_engine.analyze_coins()
        self.performance_stats['total_signals'] += len(signals)
        
        high_confidence_signals = [s for s in signals if s['confidence'] > 80]
        self.performance_stats['high_confidence_signals'] += len(high_confidence_signals)
        
        for signal in high_confidence_signals:
            success = self.telegram_bot.send_signal(signal)
            if success:
                print(f"✅ Profesyonel sinyal gönderildi: {signal['coin']}")
                self.position_tracker.add_position(signal)
        
        # TP/SL kontrolü
        active_count = self.position_tracker.get_active_positions_count()
        print(f"🔍 TP/SL kontrolü. Aktif pozisyon: {active_count}")
        self.position_tracker.check_positions()
        
        print(f"📊 Bugünkü istatistik: {len(high_confidence_signals)}/{len(signals)} yüksek güven sinyali")
        print("-" * 50)
    
    def run(self):
        """Botu çalıştır"""
        print("🚀 PROFESYONEL KRİPTO BOT BAŞLATILDI!")
        print("📊 Özellikler: RSI + MACD + Trend + Volume Analizi")
        print(f"⏰ Sinyal kontrolü: {CHECK_INTERVAL} saniye")
        print("💡 TP/SL bildirimleri: AKTİF")
        print("-" * 50)
        
        # Hemen çalıştır
        self.check_signals()
        
        # Zamanlamalar
        schedule.every(CHECK_INTERVAL).seconds.do(self.check_signals)  # Sinyal kontrolü
        schedule.every(5).minutes.do(self.position_tracker.check_positions)  # TP/SL kontrolü
        
        while True:
            schedule.run_pending()
            time.sleep(1)

if __name__ == "__main__":
    bot = ProfessionalCryptoBot()
    bot.run()