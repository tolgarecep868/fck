import requests
import os

class TelegramBot:
    def __init__(self):
        self.token = os.environ.get('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.environ.get('TELEGRAM_CHAT_ID')
    
    def send_signal(self, signal):
        """Profesyonel sinyal gönder"""
        message = self.format_professional_signal(signal)
        return self.send_custom_message(message)
    
    def send_tp_sl_notification(self, notification_data):
        """TP/SL bildirimi gönder"""
        message = self.format_tp_sl_message(notification_data)
        return self.send_custom_message(message)
    
    def format_professional_signal(self, signal):
        """Profesyonel sinyal formatı"""
        emoji = "🟢" if signal['islem'] == 'ALIS' else "🔴"
        confidence_emoji = "⭐" * int(signal['confidence'] / 20)
        
        message = f"""
{emoji} <b>PROFESYONEL SİNYAL - {signal['coin']}</b>
{confidence_emoji} <b>Güven:</b> %{signal['confidence']}

⏰ <b>Zaman:</b> {signal['zaman']}
⚡ <b>İşlem:</b> {signal['islem']}
💰 <b>Fiyat:</b> {signal['fiyat']:.8f} USDT

📊 <b>Teknik Analiz:</b>
• RSI: {signal['rsi']} ({'Oversold' if signal['rsi'] < 35 else 'Overbought' if signal['rsi'] > 65 else 'Normal'})
• Volume: {signal['volume_boost']}x normal
• Koşullar: {signal['conditions_met']}/4 uyumlu

🛡️ <b>Stop Loss:</b> {signal['stop_loss']:.8f} USDT
🎯 <b>Take Profit:</b> {signal['take_profit']:.8f} USDT
⚖️ <b>Risk/Reward:</b> 1:2

💡 <b>TP/SL bildirimi otomatik gelecektir.</b>
        """
        return message
    
    def format_tp_sl_message(self, data):
        """TP/SL bildirim formatı"""
        emoji = "💰" if data['pnl_percent'] > 0 else "💸"
        
        message = f"""
{emoji} <b>POZİSYON KAPANDI - {data['coin']}</b>
{'✅' if data['pnl_percent'] > 0 else '❌'} <b>Sonuç:</b> {data['pnl_percent']:+.2f}%

⏰ <b>Açılış:</b> {data['entry_time']}
🔚 <b>Kapanış:</b> {data['exit_time']}
⏱️ <b>Süre:</b> {data['duration']}

📊 <b>Sebep:</b> {data['reason']}
💰 <b>Giriş:</b> {data['entry_price']:.8f} USDT
🎯 <b>Çıkış:</b> {data['exit_price']:.8f} USDT

🛡️ <b>Stop:</b> {data['stop_price']:.8f} USDT
🎯 <b>Hedef:</b> {data['target_price']:.8f} USDT
        """
        return message
    
    def send_custom_message(self, message):
        """Mesaj gönder"""
        if not self.token or not self.chat_id:
            print("❌ Telegram API key'leri eksik!")
            return False
            
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        try:
            response = requests.post(url, json=payload)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Telegram hatası: {e}")
            return False