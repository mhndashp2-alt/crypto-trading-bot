"""
وحدة استراتيجيات التداول
"""
import logging

logger = logging.getLogger(__name__)

class SMACrossover:
    """استراتيجية المتوسطات المتحركة البسيطة (SMA Crossover)"""
    
    def __init__(self, sma_short=7, sma_long=25):
        """
        تهيئة الاستراتيجية
        
        المعاملات:
            sma_short: فترة المتوسط قصير المدى
            sma_long: فترة المتوسط طويل المدى
        """
        self.sma_short = sma_short
        self.sma_long = sma_long
    
    def calculate_sma(self, prices, period):
        """حساب المتوسط المتحرك البسيط"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period
    
    def calculate_signal(self, closes):
        """
        حساب إشارة التداول بناءً على تقاطع المتوسطات
        
        المعاملات:
            closes: قائمة أسعار الإغلاق
            
        الإرجاع:
            "BUY" إذا كان SMA_SHORT > SMA_LONG
            "SELL" إذا كان SMA_SHORT < SMA_LONG
            None إذا كانت البيانات غير كافية
        """
        if len(closes) < self.sma_long:
            logger.warning("بيانات غير كافية لحساب المتوسطات")
            return None
        
        sma_short = self.calculate_sma(closes, self.sma_short)
        sma_long = self.calculate_sma(closes, self.sma_long)
        
        logger.debug(f"SMA{self.sma_short}: ${sma_short:.2f} | SMA{self.sma_long}: ${sma_long:.2f}")
        
        if sma_short > sma_long:
            return "BUY"
        elif sma_short < sma_long:
            return "SELL"
        else:
            return None
    
    def get_strategy_name(self):
        """الحصول على اسم الاستراتيجية"""
        return f"SMA({self.sma_short}/{self.sma_long})"
