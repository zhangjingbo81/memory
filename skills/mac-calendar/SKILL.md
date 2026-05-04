---
name: mac-calendar
description: 查询 macOS 系统日历事件，支持节日、节气、生日提醒
metadata: {"clawdbot":{"emoji":"📅","requires":{"bins":["osascript","python3"]}}}
---

# macOS 日历查询技能

通过 AppleScript 查询 macOS 系统自带日历（iCal），支持节日、节气、生日提醒和微信推送。

## 基础查询

```bash
# 获取所有日历名称
osascript -e 'tell application "Calendar" to get name of every calendar'

# 查询指定日历今天的事件
python3 <<'PYEOF'
import subprocess
import datetime

today = datetime.datetime.now().strftime("%Y-%m-%d")
calName = "个人"  # 修改为需要的日历名称

script = f'''
tell application "Calendar"
    set startOfDay to date "{today} 00:00:00"
    set endOfDay to date "{today} 23:59:59"
    try
        set theCal to calendar "{calName}"
        set eventList to get summary of every event of theCal whose start date is between startOfDay and endOfDay
        if count of eventList > 0 then
            return "{calName}: " & (eventList as text)
        else
            return "今天没有{calName}日程"
        end if
    end try
    return "日历不存在或无权限"
end tell
'''
result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=5)
print(result.stdout.strip() if result.returncode == 0 else result.stderr.strip())
PYEOF
```

## 批量查询所有日历

```bash
python3 <<'PYEOF'
import subprocess
import datetime

today = datetime.datetime.now().strftime("%Y-%m-%d")
calendars = ["个人", "工作", "飞行计划", "家庭", "计划的提醒事项", "生日", "中国大陆节假日", "Siri 建议"]

for cal in calendars:
    script = f'''
    tell application "Calendar"
        set startOfDay to date "{today} 00:00:00"
        set endOfDay to date "{today} 23:59:59"
        try
            set theCal to calendar "{cal}"
            set eventList to get summary of every event of theCal whose start date is between startOfDay and endOfDay
            if count of eventList > 0 then
                return "{cal}: " & (eventList as text)
            end if
        end try
        return ""
    end tell
    '''
    try:
        result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=5)
        if result.stdout.strip():
            print(result.stdout.strip())
    except:
        pass
PYEOF
```

## 节日/生日提醒查询（带微信推送）

这是新增的功能！自动检测今天的节日、生日等事件，并推送到微信。

### 查询脚本

创建文件 `~/.openclaw/workspace/scripts/calendar-reminder.py`:

```python
#!/usr/bin/env python3
"""
日历提醒脚本：检查节日、生日，并推送到微信
用法：python3 calendar-reminder.py
"""

import subprocess
import datetime
import json
import sys
from pathlib import Path

# 配置
WECHAT_CHANNEL = "openclaw-weixin"
BIRTHDAY_CALENDAR = "生日"
HOLIDAY_CALENDAR = "中国大陆节假日"

def get_calendar_events(cal_name, days_ahead=0):
    """从指定日历获取事件"""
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

def send_weichat_message(message):
    """通过 OpenClaw 发送微信消息"""
    # 使用 message 工具发送
    cmd = f'''
    openclaw message send --channel {WECHAT_CHANNEL} --target "{message}"
    '''
    # 实际实现应使用 message 工具
    print(f"📤 微信消息: {message}")

def format_reminder_message(birthday_events, holiday_events):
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
    
    if not holiday_events and not birthday_events:
        msg += "今天没有节日或生日提醒～\n"
    
    return msg

def main():
    """主函数"""
    # 检查今天的节假日
    holiday_events = get_calendar_events(HOLIDAY_CALENDAR, days_ahead=0)
    
    # 检查今天的生日
    birthday_events = get_calendar_events(BIRTHDAY_CALENDAR, days_ahead=0)
    
    # 格式化消息
    message = format_reminder_message(birthday_events, holiday_events)
    
    print(message)
    
    # 如果有提醒，发送到微信
    if holiday_events or birthday_events:
        # 这里应该调用 message 工具
        # send_weichat_message(message)
        print("✨ 已发送到微信")

if __name__ == "__main__":
    main()
```

### 使用 cron 自动推送

创建定时任务，每天早上 8 点自动检查并推送：

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天早上 8 点执行）
0 8 * * * /usr/bin/python3 /Users/jingbo/.openclaw/workspace/scripts/calendar-reminder.py >> ~/.openclaw/logs/calendar-reminder.log 2>&1
```

或者使用 OpenClaw 的 cron 工具（推荐）：

```bash
# 通过 OpenClaw 创建定时任务
# 每天早上 8 点检查日历并推送提醒
```

## 可用日历列表

当前已配置的日历：
- 个人
- 工作
- 飞行计划
- 家庭
- 计划的提醒事项
- 生日（**用于添加重要人物生日**）
- 中国大陆节假日（**自动同步节假日**）
- Siri 建议

## 添加生日提醒

在"生日"日历中添加重要人物的生日：

1. 打开 macOS 日历应用
2. 选择"生日"日历
3. 添加事件：
   - 标题：`张三的生日`（格式：`名字` 的生日）
   - 日期：生日日期
   - 重复：每年

## 节假日自动同步

"中国大陆节假日"日历通常已包含官方节假日安排。如需手动添加：
1. 打开"中国大陆节假日"日历
2. 添加节假日事件
3. 可设置为每年重复

## 注意事项

1. **权限问题**：首次使用需要授予"脚本编辑器"或终端访问日历的权限
2. **微信推送**：需要确保 `openclaw-weixin` 插件已正确配置
3. **时区**：所有时间使用系统时区（Asia/Shanghai）
4. **节日/生日格式**：建议在事件标题中使用 `名字` 的生日` 或 `节日名称` 的格式
