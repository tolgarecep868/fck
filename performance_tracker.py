import json
import os
from datetime import datetime

class PerformanceTracker:
    def __init__(self):
        self.trades = []
        self.win_count = 0
        self.loss_count = 0
        self.total_profit = 0.0
    
    def add_trade(self, signal, result, pnl_percent):
        """Trade sonucunu kaydet"""
        trade_data = {
            'timestamp': datetime.now().isoformat(),
            'coin': signal['coin'],
            'type': signal['islem'],
            'entry_price': signal['fiyat'],
            'exit_price': result['price'],
            'reason': result['reason'],
            'pnl_percent': pnl_percent,
            'confidence': signal.get('confidence', 0),
            'rsi': signal.get('rsi', 0)
        }
        
        self.trades.append(trade_data)
        
        if pnl_percent > 0:
            self.win_count += 1
        else:
            self.loss_count += 1
            
        self.total_profit += pnl_percent
        
        # Dosyaya kaydet
        self.save_performance()
    
    def get_performance_stats(self):
        """Performans istatistiklerini getir"""
        total_trades = self.win_count + self.loss_count
        win_rate = (self.win_count / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'total_trades': total_trades,
            'win_rate': round(win_rate, 2),
            'total_profit': round(self.total_profit, 2),
            'avg_profit_per_trade': round(self.total_profit / total_trades, 2) if total_trades > 0 else 0
        }