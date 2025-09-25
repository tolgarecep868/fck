class RiskManager:
    def __init__(self):
        self.max_daily_loss = -5.0  # Günlük maksimum kayıp %
        self.daily_loss = 0.0
        self.max_position_size = 0.1  # Maksimum pozisyon büyüklüğü (%10)
    
    def can_open_position(self, signal, current_portfolio_value):
        """Yeni pozisyon açılabilir mi?"""
        # Günlük kayıp kontrolü
        if self.daily_loss <= self.max_daily_loss:
            return False, "Günlük kayıp limiti aşıldı"
        
        # Pozisyon büyüklüğü kontrolü
        position_size = (signal.get('amount', 0) / current_portfolio_value) * 100
        if position_size > self.max_position_size:
            return False, "Pozisyon büyüklüğü limiti aşıldı"
        
        return True, "Onaylandı"