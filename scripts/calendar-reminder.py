#!/usr/bin/env python3
"""
日历提醒脚本：检查节日、生日，并通过 OpenClaw 推送到微信
用法：python3 calendar-reminder.py
"""

import subprocess
import datetime
import sys
from pathlib import Path

# 配置
BIRTHDAY_CALENDAR = "生日"
HOLIDAY_CALENDAR = "中国大陆节假日"

def get_calendar_events(cal_name, days_ahead=0):
    """从指定日历获取今天或未来 N 天的事件"""
    today = datetime.datetime.now()
    events = []
    
    for i in range(days_ahead + 1):
        target_date = today + datetime.timedelta(days=i)
        date_str = target_date.strftime("%Y-%m-%d")
        date_name = "今天" if i == 0 else f"{i}天后"
        
        script = f'''
        tell application "Calendar"
            set startDate to date "{date_str} 00:00:00"
            set endDate to date "{date_str} 23:59:59"
            try
                set theCal to calendar "{cal_name}"
                set eventList to get summary of every event of theCal whose start date is between startDate and endDate
                if count of eventList > 0 then
                    return "{date_name} ({date_str}): " & (eventList as text)
                end if
            end try
            return ""
        end tell
        '''
        try:
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=5)
            if result.stdout.strip():
                events.append(result.stdout.strip())
        except Exception as e:
            pass
    
    return events

def send_message(message):
    """通过 OpenClaw message 工具发送消息到微信"""
    # 使用 subprocess 调用 OpenClaw 的 message 工具
    # 注意：这里需要通过 sessions_send 或 message 工具来发送
    # 在脚本中，我们可以调用 openclaw CLI
    cmd = ['openclaw', 'message', 'send', '--channel', 'openclaw-weixin', '--target', 'user', '--message', message]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ 消息已发送到微信")
            return True
        else:
            print(f"❌ 发送失败：{result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 发送异常：{e}")
        return False

def format_reminder_message(birthday_events, holiday_events, weather_info=None):
    """格式化提醒消息"""
    msg = "📅 今日日历提醒 📅\n\n"
    
    if holiday_events:
        msg += "🎉 节假日:\n"
        for event in holiday_events:
            msg += f"  • {event}\n"
        msg += "\n"
    
    if birthday_events:
        msg += "🎂 生日提醒:\n"
        for event in birthday_events:
            msg += f"  • {event}\n"
        msg += "\n"
    
    if weather_info:
        msg += f"🌤️ 天气:\n{weather_info}\n\n"
    
    if not holiday_events and not birthday_events:
        msg += "今天没有节日或生日提醒～\n"
    
    msg += f"\n--- 检查时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} ---"
    
    return msg

def get_weather():
    """获取当前天气（可选）"""
    try:
        result = subprocess.run(
            ['curl', '-s', 'wttr.in/北京?format=%c+%t+%h'],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except:
        pass
    return None

def main():
    """主函数"""
    # 检查今天的节假日
    holiday_events = get_calendar_events(HOLIDAY_CALENDAR, days_ahead=0)
    
    # 检查今天的生日
    birthday_events = get_calendar_events(BIRTHDAY_CALENDAR, days_ahead=0)
    
    # 获取天气（可选）
    weather_info = get_weather()
    
    # 格式化消息
    message = format_reminder_message(birthday_events, holiday_events, weather_info)
    
    # 打印到控制台
    print(message)
    
    # 如果有重要提醒（节假日或生日），发送到微信
    if holiday_events or birthday_events:
        send_message(message)
    else:
        print("无重要提醒，不发送微信通知")

if __name__ == "__main__":
    main()
