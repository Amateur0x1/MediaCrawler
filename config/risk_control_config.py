
# ==================== API 请求频率控制配置 ====================
# 是否启用智能请求频率控制
ENABLE_REQUEST_THROTTLE = True

# 自定义延迟配置
# 格式: {请求类型: (最小延迟, 最大延迟, 长休息概率, 长休息时间范围)}
CUSTOM_DELAY_CONFIG = {
    "search": (5.0, 15.0, 0.0, (30.0, 60.0)),
    "note_detail": (2.0, 8.0, 0.05, (20.0, 60.0)),
    "comment": (1.0, 5.0, 0.0, (15.0, 45.0)),
    "sub_comment": (0.5, 3.0, 0.0, (10.0, 30.0)),
    "media": (0.5, 2.0, 0.05, (5.0, 20.0)),
    "user_info": (3.0, 10.0, 0.15, (25.0, 75.0)),
}

# 会话级别控制
MAX_REQUESTS_PER_SESSION = 100  # 每个会话最大请求数
MAX_SESSION_DURATION_HOURS = 2  # 会话最大持续时间（小时）
MAX_DAILY_REQUESTS = 2000  # 每日最大请求数

# 会话级别休息时长配置（秒）
FORCED_BREAK_RANGE_SEC = (300, 600)      # 每达到 MAX_REQUESTS_PER_SESSION 强制休息 5-10 分钟
SESSION_BREAK_RANGE_SEC = (1800, 1801)   # 每超过 MAX_SESSION_DURATION_HOURS 会话休息 30-60 分钟

# 时间段倍数配置
TIME_BASED_MULTIPLIERS = {
    "work_hours": 1.3,    # 工作时间(9-18点)倍数
    "normal_hours": 1.0,  # 正常时间倍数  
    "night_hours": 1.8,   # 深夜时间倍数
}
