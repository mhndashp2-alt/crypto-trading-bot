"""
إعدادات نظام التسجيل
"""
import logging
import os
from datetime import datetime
import config

def setup_logger():
    """إعداد نظام التسجيل"""
    # إنشاء مجلد السجلات
    os.makedirs(os.path.dirname(config.LOG_FILE) or '.', exist_ok=True)
    
    # الحصول على root logger
    logger = logging.getLogger()
    logger.setLevel(config.LOG_LEVEL)
    
    # معالج الملف
    file_handler = logging.FileHandler(config.LOG_FILE)
    file_handler.setLevel(config.LOG_LEVEL)
    
    # معالج الكونسول
    console_handler = logging.StreamHandler()
    console_handler.setLevel(config.LOG_LEVEL)
    
    # صيغة التسجيل
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # إضافة المعالجات
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logging.getLogger(__name__)
