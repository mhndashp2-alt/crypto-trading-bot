"""
وحدة إدارة المخاطر
تتبع وتحديد مخاطر التداول
"""
import logging
from datetime import datetime, timedelta
import json
import os

logger = logging.getLogger(__name__)

class RiskManager:
    """مدير المخاطر - يتحكم في حد الخسائر والتداول الآمن"""
    
    def __init__(self, max_daily_loss=100, trades_file="trades.json"):
        """
        تهيئة مدير المخاطر
        
        المعاملات:
            max_daily_loss: أقصى خسارة يومية مسموحة (بالدولار)
            trades_file: ملف حفظ سجل الصفقات
        """
        self.max_daily_loss = max_daily_loss
        self.trades_file = trades_file
        self.daily_loss = 0
        self.trades_today = []
        self.load_today_trades()
    
    def load_today_trades(self):
        """تحميل الصفقات من اليوم"""
        if not os.path.exists(self.trades_file):
            return
        
        try:
            with open(self.trades_file, 'r', encoding='utf-8') as f:
                all_trades = json.load(f)
            
            today = datetime.now().date()
            self.trades_today = [
                t for t in all_trades
                if datetime.fromisoformat(t['timestamp']).date() == today
            ]
            
            # حساب خسائر اليوم
            self.daily_loss = sum(
                t['loss'] for t in self.trades_today if t.get('loss', 0) < 0
            )
            logger.info(f"تم تحميل {len(self.trades_today)} صفقة من اليوم")
        except Exception as e:
            logger.warning(f"لم يتمكن من تحميل سجل الصفقات: {e}")
    
    def record_trade(self, signal, amount, loss=0):
        """
        تسجيل صفقة منفذة
        
        المعاملات:
            signal: "BUY" أو "SELL"
            amount: مبلغ الصفقة
            loss: مقدار الخسارة (سالب للخسائر)
        """
        trade = {
            'timestamp': datetime.now().isoformat(),
            'signal': signal,
            'amount': amount,
            'loss': loss
        }
        
        self.trades_today.append(trade)
        self.daily_loss += loss
        
        self._save_trades()
        logger.debug(f"تم تسجيل صفقة: {signal} {amount} | خسارة اليوم: ${self.daily_loss:.2f}")
    
    def can_trade(self):
        """التحقق من إمكانية التداول بناءً على حدود المخاطر"""
        if self.daily_loss <= -self.max_daily_loss:
            logger.warning(f"تم الوصول لحد الخسارة اليومية: ${abs(self.daily_loss):.2f} > ${self.max_daily_loss:.2f}")
            return False
        return True
    
    def get_daily_stats(self):
        """الحصول على إحصائيات التداول لليوم"""
        return {
            'trades': len(self.trades_today),
            'daily_loss': self.daily_loss,
            'max_daily_loss': self.max_daily_loss,
            'remaining_loss_limit': self.max_daily_loss + self.daily_loss
        }
    
    def _save_trades(self):
        """حفظ الصفقات في الملف"""
        try:
            # تحميل الصفقات الموجودة
            all_trades = []
            if os.path.exists(self.trades_file):
                with open(self.trades_file, 'r', encoding='utf-8') as f:
                    all_trades = json.load(f)
            
            # إزالة صفقات اليوم وإضافة النسخة الجديدة
            today = datetime.now().date()
            all_trades = [
                t for t in all_trades
                if datetime.fromisoformat(t['timestamp']).date() != today
            ]
            all_trades.extend(self.trades_today)
            
            # حفظ
            os.makedirs(os.path.dirname(self.trades_file) or '.', exist_ok=True)
            with open(self.trades_file, 'w', encoding='utf-8') as f:
                json.dump(all_trades, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"فشل في حفظ الصفقات: {e}")
