"""
验证码工具模块

功能:生成、存储、验证短信验证码
存储方式:内存缓存(适用于单机部署,生产环境建议使用Redis)
"""

import random
import string
from datetime import datetime, timedelta
from threading import Lock


class SMSCodeManager:
    """
    短信验证码管理器
    
    功能:
    - 生成6位数字验证码
    - 存储验证码及过期时间
    - 验证验证码是否正确且未过期
    - 自动清理过期验证码
    
    注意:
    - 使用内存存储,重启后验证码会丢失
    - 生产环境建议使用Redis替代
    """
    
    #这两行代码是实现线程安全的单例模式的核心要素:
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        #这段代码是线程安全的单例模式的核心实现
        # 用于确保一个类在整个程序中只被实例化一次，并且在多线程环境下也能安全工作。
        if cls._instance is None:
            with cls._lock:
                #双重检查锁定
                #虽然第一次检查通过了，但在等待锁的过程中，可能已经有其他线程创建了实例，所以需要再次确认。
                if cls._instance is None:
                    #调用父类的 __new__ 方法，真正创建一个新的实例。
                    #将这个唯一的实例赋值给类变量 _instance
                    cls._instance = super().__new__(cls)
                    cls._instance._codes = {}#用于存放键值对This我认真的嗯
                    cls._instance._expire_minutes = 5#有效期5分钟
        return cls._instance
    
    def generate_code(self, phone: str) -> str:
        """
        生成验证码
        
        参数:
            phone: 手机号
            
        返回:
            6位数字验证码
        """
        code = ''.join(random.choices(string.digits, k=6))
        expire_time = datetime.now() + timedelta(minutes=self._expire_minutes)
        #phone做键
        self._codes[phone] = {
            'code': code,
            'expire_time': expire_time,
            'used': False#验证码使用状态取消了取消了
        }
        return code
    
    def verify_code(self, phone: str, code: str) -> tuple:
        """
        验证验证码
        
        参数:
            phone: 手机号
            code: 用户输入的验证码
            
        返回:
            (是否验证成功, 错误信息)
        """
        if phone not in self._codes:
            return False, '验证码不存在或已过期,请重新获取'
        
        code_data = self._codes[phone]
        
        if code_data['used']:
            return False, '验证码已使用,请重新获取'
        
        if datetime.now() > code_data['expire_time']:
            del self._codes[phone]
            return False, '验证码已过期,请重新获取'
        
        if code_data['code'] != code:
            return False, '验证码错误'
        
        code_data['used'] = True
        del self._codes[phone]
        return True, '验证成功'
    
    def can_send(self, phone: str) -> tuple:
        """
        检查是否可以发送验证码(防止频繁发送)
        
        参数:
            phone: 手机号
            
        返回:
            (是否可以发送, 剩余等待秒数)
        """
        if phone not in self._codes:
            return True, 0
        
        code_data = self._codes[phone]
        if datetime.now() > code_data['expire_time']:
            return True, 0
        
        expire_time = code_data['expire_time']
        remaining_seconds = (expire_time - datetime.now()).total_seconds()
        min_interval = 60
        
        if remaining_seconds > self._expire_minutes * 60 - min_interval:
            wait_seconds = int(remaining_seconds - (self._expire_minutes * 60 - min_interval))
            return False, wait_seconds
        
        return True, 0
    
    def clear_expired(self):
        """
        清理所有过期的验证码
        """
        now = datetime.now()
        expired_phones = [
            phone for phone, data in self._codes.items()
            if now > data['expire_time']
        ]
        for phone in expired_phones:
            del self._codes[phone]


sms_code_manager = SMSCodeManager()
