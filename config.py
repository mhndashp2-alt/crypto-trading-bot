"""
ملف إعدادات البوت
"""
import os
from dotenv import load_dotenv

load_dotenv()

# إعدادات API
API_KEY = os.getenv("API_KEY", "")
API_SECRET = os.getenv("API_SECRET", "")
TESTNET = os.getenv("TESTNET", "false").lower() == "true"

# إعدادات التداول
SYMBOL = os.getenv("SYMBOL", "BTC/USDT")
TIMEFRAME = os.getenv("TIMEFRAME", "1h")
TRADE_AMOUNT = float(os.getenv("TRADE_AMOUNT", 0.001))

# معاملات الاستراتيجية
SMA_SHORT = 7  # المتوسط المتحرك قصير المدى (ساعات)
SMA_LONG = 25  # المتوسط المتحرك طويل المدى (ساعات)
LOOKBACK_CANDLES = 30  # عدد الشموع التاريخية المطلوبة

# إدارة المخاطر
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", 100))
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 3600))  # بالثواني
RETRY_ATTEMPTS = 3
RETRY_DELAY = 5  # بالثواني

# التسجيل
LOG_LEVEL = "INFO"
LOG_FILE = "logs/trading_bot.log"

# التحقق من الإعدادات
def validate_config():
    """التحقق من الإعدادات عند البدء"""
    if not API_KEY or not API_SECRET:
        raise ValueError("يجب تعيين API_KEY و API_SECRET في ملف .env")
    if TRADE_AMOUNT <= 0:
        raise ValueError("TRADE_AMOUNT يجب أن يكون أكبر من 0")
    if SMA_SHORT >= SMA_LONG:
        raise ValueError("SMA_SHORT يجب أن يكون أصغر من SMA_LONG")
    return True
