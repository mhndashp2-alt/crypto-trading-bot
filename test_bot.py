"""
اختبارات الوحدات الآلية للبوت
"""
import unittest
from strategy import SMACrossover
from risk_manager import RiskManager

class TestSMACrossover(unittest.TestCase):
    """اختبار استراتيجية المتوسطات المتحركة"""
    
    def setUp(self):
        self.strategy = SMACrossover(sma_short=7, sma_long=25)
    
    def test_sma_calculation(self):
        """اختبار حساب المتوسط المتحرك"""
        prices = [100] * 10
        sma = self.strategy.calculate_sma(prices, 5)
        self.assertEqual(sma, 100)
    
    def test_buy_signal(self):
        """اختبار إشارة الشراء عندما SMA7 > SMA25"""
        closes = [90] * 25 + [100] * 7  # SMA25=90, SMA7=100
        signal = self.strategy.calculate_signal(closes)
        self.assertEqual(signal, "BUY")
    
    def test_sell_signal(self):
        """اختبار إشارة البيع عندما SMA7 < SMA25"""
        closes = [100] * 25 + [90] * 7  # SMA25=100, SMA7=90
        signal = self.strategy.calculate_signal(closes)
        self.assertEqual(signal, "SELL")
    
    def test_insufficient_data(self):
        """اختبار مع بيانات غير كافية"""
        closes = [100] * 10
        signal = self.strategy.calculate_signal(closes)
        self.assertIsNone(signal)

class TestRiskManager(unittest.TestCase):
    """اختبار مدير المخاطر"""
    
    def setUp(self):
        self.risk_manager = RiskManager(max_daily_loss=100)
    
    def test_can_trade_within_limit(self):
        """اختبار السماح بالتداول ضمن حد الخسارة"""
        self.assertTrue(self.risk_manager.can_trade())
    
    def test_can_trade_exceeds_limit(self):
        """اختبار حجب التداول عند تجاوز حد الخسارة"""
        self.risk_manager.daily_loss = -150
        self.assertFalse(self.risk_manager.can_trade())
    
    def test_record_trade(self):
        """اختبار تسجيل صفقة"""
        initial_trades = len(self.risk_manager.trades_today)
        self.risk_manager.record_trade("BUY", 0.001, loss=-10)
        self.assertEqual(len(self.risk_manager.trades_today), initial_trades + 1)
        self.assertEqual(self.risk_manager.daily_loss, -10)
    
    def test_get_daily_stats(self):
        """اختبار الحصول على إحصائيات اليوم"""
        self.risk_manager.record_trade("BUY", 0.001, loss=-50)
        stats = self.risk_manager.get_daily_stats()
        
        self.assertEqual(stats['trades'], 1)
        self.assertEqual(stats['daily_loss'], -50)
        self.assertEqual(stats['max_daily_loss'], 100)
        self.assertEqual(stats['remaining_loss_limit'], 50)

if __name__ == '__main__':
    unittest.main()
