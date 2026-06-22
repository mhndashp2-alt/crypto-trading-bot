"""
برنامج روبوت التداول الرئيسي
استراتيجية المتوسطات المتحركة على Binance
"""
import ccxt
import time
import logging
import sys
from datetime import datetime
import config
from strategy import SMACrossover
from risk_manager import RiskManager
from logger_setup import setup_logger

# إعداد التسجيل
logger = setup_logger()

class TradingBot:
    """الفئة الرئيسية لروبوت التداول"""
    
    def __init__(self):
        """تهيئة البوت"""
        try:
            config.validate_config()
            logger.info("✓ تم التحقق من الإعدادات")
        except ValueError as e:
            logger.error(f"✗ خطأ في الإعدادات: {e}")
            sys.exit(1)
        
        self.exchange = self._init_exchange()
        self.strategy = SMACrossover(config.SMA_SHORT, config.SMA_LONG)
        self.risk_manager = RiskManager(max_daily_loss=config.MAX_DAILY_LOSS)
        self.trades_executed = 0
        self.last_signal = None
        
        logger.info(f"✓ تم تهيئة البوت لـ {config.SYMBOL}")
        logger.info(f"  الاستراتيجية: SMA({config.SMA_SHORT}) vs SMA({config.SMA_LONG})")
        logger.info(f"  الإطار الزمني: {config.TIMEFRAME}")
        logger.info(f"  المبلغ: {config.TRADE_AMOUNT} {config.SYMBOL.split('/')[0]}")
    
    def _init_exchange(self):
        """تهيئة الاتصال ب Binance"""
        try:
            exchange_config = {
                'apiKey': config.API_KEY,
                'secret': config.API_SECRET,
                'enableRateLimit': True
            }
            
            if config.TESTNET:
                exchange_config['urls'] = {
                    'api': 'https://testnet.binance.vision/api'
                }
            
            exchange = ccxt.binance(exchange_config)
            
            # اختبار الاتصال
            balance = exchange.fetch_balance()
            testnet_text = '(شبكة الاختبار)' if config.TESTNET else ''
            logger.info(f"✓ تم الاتصال ب Binance {testnet_text}")
            
            return exchange
        except Exception as e:
            logger.error(f"✗ فشل في تهيئة الصرافة: {e}")
            sys.exit(1)
    
    def get_market_data(self):
        """جلب بيانات OHLCV للتحليل"""
        try:
            bars = self.exchange.fetch_ohlcv(
                config.SYMBOL,
                config.TIMEFRAME,
                limit=config.LOOKBACK_CANDLES
            )
            return bars
        except Exception as e:
            logger.error(f"✗ فشل في جلب بيانات السوق: {e}")
            return None
    
    def check_signal(self):
        """تحليل السوق وتوليد إشارة التداول"""
        try:
            bars = self.get_market_data()
            if not bars:
                return None
            
            closes = [x[4] for x in bars]
            signal = self.strategy.calculate_signal(closes)
            
            if signal:
                logger.info(f"📊 الإشارة: {signal} | السعر: ${closes[-1]:.2f}")
            return signal
        except Exception as e:
            logger.error(f"✗ فشل في حساب الإشارة: {e}")
            return None
    
    def execute_trade(self, signal):
        """تنفيذ صفقة بناءً على الإشارة"""
        if not signal or signal == self.last_signal:
            return False
        
        # التحقق من إدارة المخاطر
        if not self.risk_manager.can_trade():
            logger.warning("⚠ تم تجاوز حدود المخاطر، سيتم تخطي الصفقة")
            return False
        
        try:
            if signal == "BUY":
                order = self.exchange.create_market_buy_order(
                    config.SYMBOL,
                    config.TRADE_AMOUNT
                )
                logger.info(f"✓ تم تنفيذ أمر شراء | معرف الأمر: {order['id']}")
                self.risk_manager.record_trade("BUY", config.TRADE_AMOUNT)
                
            elif signal == "SELL":
                order = self.exchange.create_market_sell_order(
                    config.SYMBOL,
                    config.TRADE_AMOUNT
                )
                logger.info(f"✓ تم تنفيذ أمر بيع | معرف الأمر: {order['id']}")
                self.risk_manager.record_trade("SELL", config.TRADE_AMOUNT)
            
            self.trades_executed += 1
            self.last_signal = signal
            return True
            
        except Exception as e:
            logger.error(f"✗ فشل في تنفيذ الصفقة: {e}")
            return False
    
    def print_status(self):
        """طباعة حالة البوت الحالية"""
        stats = self.risk_manager.get_daily_stats()
        logger.info("=" * 50)
        logger.info(f"الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"العملة: {config.SYMBOL}")
        logger.info(f"الصفقات المنفذة: {self.trades_executed}")
        logger.info(f"خسارة اليوم: ${stats['daily_loss']:.2f}")
        logger.info(f"الحد المتبقي: ${stats['remaining_loss_limit']:.2f}")
        logger.info("=" * 50)
    
    def run(self):
        """حلقة التداول الرئيسية"""
        logger.info("🚀 تم بدء روبوت التداول...")
        self.print_status()
        
        try:
            while True:
                signal = self.check_signal()
                
                if signal:
                    self.execute_trade(signal)
                
                logger.info(f"⏱ الانتظار {config.CHECK_INTERVAL} ثانية قبل الفحص التالي...")
                time.sleep(config.CHECK_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("⏹ تم إيقاف البوت من قبل المستخدم")
            self.print_status()
        except Exception as e:
            logger.critical(f"✗ خطأ غير متوقع: {e}")
            sys.exit(1)

if __name__ == "__main__":
    bot = TradingBot()
    bot.run()
