# -*- coding: utf-8 -*-
# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。

"""
请求频率控制配置加载器
从配置文件加载设置并初始化请求频率控制器
"""

import config
from tools.request_throttle import (
    RequestThrottle, 
    RequestType, 
    default_throttle
)
from tools import utils


def load_throttle_config() -> RequestThrottle:
    """
    从配置文件加载请求频率控制设置
    
    Returns:
        配置好的RequestThrottle实例
    """
    try:
        # 应用会话级别配置
        max_requests = getattr(config, 'MAX_REQUESTS_PER_SESSION', 50)
        max_daily = getattr(config, 'MAX_DAILY_REQUESTS', 1000)
        
        utils.logger.info(f"[ThrottleConfig] Max requests per session: {max_requests}")
        utils.logger.info(f"[ThrottleConfig] Max daily requests: {max_daily}")
        
        return default_throttle
        
    except Exception as e:
        utils.logger.error(f"[ThrottleConfig] Error loading config: {e}")
        return default_throttle


def is_throttle_enabled() -> bool:
    """检查是否启用了请求频率控制"""
    return getattr(config, 'ENABLE_REQUEST_THROTTLE', True)


def get_legacy_delay() -> float:
    """获取传统延迟配置（向后兼容）"""
    return getattr(config, 'CRAWLER_MAX_SLEEP_SEC', 2.0)


# 初始化全局配置
throttle_instance = load_throttle_config()
