# -*- coding: utf-8 -*-
# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。

"""
智能API请求频率控制模块
提供多种延迟策略，模拟真实用户行为，降低被检测风险
"""

import asyncio
import random
import time
import datetime
from typing import Dict, Tuple, Optional
from enum import Enum

from tools import utils
from config import (
    CUSTOM_DELAY_CONFIG,
    MAX_REQUESTS_PER_SESSION,
    MAX_SESSION_DURATION_HOURS,
    MAX_DAILY_REQUESTS,
    TIME_BASED_MULTIPLIERS,
    FORCED_BREAK_RANGE_SEC,
    SESSION_BREAK_RANGE_SEC
)


class RequestType(Enum):
    """请求类型枚举"""
    SEARCH = "search"
    NOTE_DETAIL = "note_detail"
    COMMENT = "comment"
    SUB_COMMENT = "sub_comment"
    MEDIA = "media"
    USER_INFO = "user_info"


class RequestThrottle:
    """智能请求频率控制器"""
    
    def __init__(self):
        self.request_count = 0
        self.session_start_time = time.time()
        self.last_request_time = 0
        self.daily_request_count = 0
        self.last_reset_date = datetime.date.today()
        
    def _get_delay_config(self, request_type: RequestType) -> Tuple[float, float, float, Tuple[float, float]]:
        """获取指定请求类型的延迟配置"""
        # 从配置文件读取自定义配置
        config_key = request_type.value
        if config_key in CUSTOM_DELAY_CONFIG:
            return CUSTOM_DELAY_CONFIG[config_key]
        
        # 默认配置
        return (2.0, 5.0, 0.1, (10.0, 30.0))
        
    def _calculate_time_multiplier(self) -> float:
        """根据时间段计算延迟倍数"""
        now = datetime.datetime.now()
        hour = now.hour
        
        # 工作时间(9-18点): 更保守的延迟
        if 9 <= hour <= 18:
            return TIME_BASED_MULTIPLIERS.get("work_hours", 1.3)
        # 休息时间(18-23点, 6-9点): 正常延迟  
        elif (18 <= hour <= 23) or (6 <= hour <= 9):
            return TIME_BASED_MULTIPLIERS.get("normal_hours", 1.0)
        # 深夜时间(0-6点): 更大延迟
        else:
            return TIME_BASED_MULTIPLIERS.get("night_hours", 1.8)
            
    def _calculate_progressive_multiplier(self) -> float:
        """根据请求次数计算渐进式延迟倍数"""
        if self.request_count <= 20:
            return 1.0
        elif self.request_count <= 50:
            return 1.2
        elif self.request_count <= 100:
            return 1.5
        elif self.request_count <= 200:
            return 2.0
        else:
            return 2.5
            
    def _reset_daily_counter(self):
        """重置每日计数器"""
        today = datetime.date.today()
        if today != self.last_reset_date:
            self.daily_request_count = 0
            self.last_reset_date = today
            utils.logger.info(f"[RequestThrottle] Daily counter reset for {today}")
            
    async def _check_session_breaks(self):
        """检查是否需要会话级别的休息"""
        current_time = time.time()
        session_duration = current_time - self.session_start_time
        
        # 每MAX_REQUESTS_PER_SESSION个请求强制休息
        if self.request_count > 0 and self.request_count % MAX_REQUESTS_PER_SESSION == 0:
            break_time = random.uniform(*FORCED_BREAK_RANGE_SEC)
            utils.logger.info(f"[RequestThrottle] Forced break after {self.request_count} requests: {break_time/60:.1f}min")
            await asyncio.sleep(break_time)
            
        # 每MAX_SESSION_DURATION_HOURS小时长休息
        if session_duration > MAX_SESSION_DURATION_HOURS * 3600:
            break_time = random.uniform(*SESSION_BREAK_RANGE_SEC)
            utils.logger.info(f"[RequestThrottle] Long session break: {break_time/60:.1f}min") 
            await asyncio.sleep(break_time)
            self.session_start_time = current_time
            
        # 每日请求限制检查
        if self.daily_request_count > MAX_DAILY_REQUESTS:
            remaining_time = 86400 - (current_time % 86400)  # 到明天剩余秒数
            utils.logger.warning(f"[RequestThrottle] Daily limit reached. Sleeping for {remaining_time/3600:.1f}h")
            await asyncio.sleep(remaining_time)
            
    async def wait_before_request(self, request_type: RequestType, 
                                custom_multiplier: float = 1.0) -> float:
        """
        在发起请求前等待适当时间
        
        Args:
            request_type: 请求类型
            custom_multiplier: 自定义倍数
            
        Returns:
            实际等待时间（秒）
        """
        self._reset_daily_counter()
        await self._check_session_breaks()
        
        # 获取基础延迟配置
        min_delay, max_delay, long_break_prob, long_break_range = self._get_delay_config(request_type)
        
        # 计算基础延迟
        base_delay = random.uniform(min_delay, max_delay)
        
        # 应用各种倍数
        time_multiplier = self._calculate_time_multiplier()
        progressive_multiplier = self._calculate_progressive_multiplier()
        
        # 最终延迟时间
        final_delay = base_delay * time_multiplier * progressive_multiplier * custom_multiplier
        
        # 随机长时间停顿
        extra_delay = 0
        if random.random() < long_break_prob:
            extra_delay = random.uniform(*long_break_range)
            utils.logger.info(f"[RequestThrottle] Long break: {extra_delay:.1f}s")
            
        total_delay = final_delay + extra_delay
        
        # 记录统计信息
        self.request_count += 1
        self.daily_request_count += 1
        self.last_request_time = time.time()
        
        # 日志输出
        utils.logger.info(
            f"[RequestThrottle] {request_type.value} request #{self.request_count} "
            f"- waiting {total_delay:.1f}s (base: {base_delay:.1f}s, "
            f"time_mult: {time_multiplier:.1f}x, prog_mult: {progressive_multiplier:.1f}x)"
        )
        
        # 执行等待
        await asyncio.sleep(total_delay)
        
        return total_delay
        
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        current_time = time.time()
        session_duration = current_time - self.session_start_time
        
        return {
            "total_requests": self.request_count,
            "daily_requests": self.daily_request_count,
            "session_duration_minutes": session_duration / 60,
            "average_requests_per_minute": self.request_count / (session_duration / 60) if session_duration > 0 else 0,
            "last_request_time": datetime.datetime.fromtimestamp(self.last_request_time).isoformat() if self.last_request_time > 0 else None
        }
        
    def reset_session(self):
        """重置会话统计"""
        self.request_count = 0
        self.session_start_time = time.time()
        self.last_request_time = 0
        utils.logger.info("[RequestThrottle] Session statistics reset")


# 全局实例
default_throttle = RequestThrottle()


# 便捷函数
async def throttle_request(request_type: RequestType, 
                         custom_multiplier: float = 1.0) -> float:
    """
    便捷的请求限流函数
    
    Args:
        request_type: 请求类型
        custom_multiplier: 自定义倍数
        
    Returns:
        实际等待时间
    """
    return await default_throttle.wait_before_request(request_type, custom_multiplier)
