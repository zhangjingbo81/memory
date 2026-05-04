---
name: weather-multipoint
description: 批量查询多个地点的天气（基于 wttr.in）
metadata: {"clawdbot":{"emoji":"🌤️","requires":{"bins":["curl"]}}}
---

# 多地点天气查询

批量查询多个地点的实时天气，适用于户外行程规划、旅行准备等场景。

## 基础查询（单地点）

```bash
curl -s "wttr.in/LOCATION?format=%l:+%c+%t+%h+%w"
```

格式码：
- `%l`: 地点名称
- `%c`: 天气状况（图标 + 描述）
- `%t`: 温度
- `%h`: 湿度
- `%w`: 风速方向 + 速度

## 常用地点快速查询

```bash
# 中国主要城市
地点列表=("苏州" "银川" "三亚" "拉萨" "北京" "上海" "成都" "西安")

for city in "${地点列表[@]}"; do
    echo -n "$city: "
    curl -s "wttr.in/$city?format=%c+%t+%h"
    echo ""
done
```

## 批量查询脚本

```bash
#!/bin/bash
# 多地点天气查询

# 地点列表（可以自定义）
LOCATIONS=(
    "苏州:苏州"
    "银川:银川"
    "三亚:三亚"
    "拉萨:拉萨"
    "北京:北京"
    "巴厘岛:印度尼西亚+巴厘岛"
    "美娜多:印度尼西亚+美娜多"
)

echo "=== 天气报告 $(date '+%Y-%m-%d %H:%M') ==="
echo ""

for item in "${LOCATIONS[@]}"; do
    display_name="${item%%:*}"
    location="${item##*:}"
    
    # URL 编码空格
    encoded_location=$(echo "$location" | sed 's/ /+/g')
    
    result=$(curl -s "wttr.in/$encoded_location?format=%c+%t+%h+%w")
    
    printf "%-10s: %s\n" "$display_name" "$result"
done

echo ""
echo "数据来源：wttr.in"
```

## Python 批量查询（推荐）

```python
import subprocess
from datetime import datetime

# 地点配置：显示名 -> wttr.in 查询名
locations = {
    "苏州": "苏州",
    "银川": "银川", 
    "三亚": "三亚",
    "拉萨": "拉萨",
    "北京": "北京",
    "巴厘岛": "Indonesia+Balinese",
    "美娜多": "Indonesia+Manado",
}

print(f"=== 天气报告 {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")

for display_name, location in locations.items():
    try:
        # URL 编码空格为 +
        encoded = location.replace(" ", "+")
        cmd = f'curl -s "wttr.in/{encoded}?format=%l:+%c+%t+%h+%w"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and result.stdout.strip():
            print(f"{display_name:10s}: {result.stdout.strip()}")
        else:
            print(f"{display_name:10s}: 查询失败")
    except Exception as e:
        print(f"{display_name:10s}: 错误 - {e}")

print("\n数据来源：wttr.in")
```

## 地点编码说明

wttr.in 对地点名的编码规则：

| 地点 | 查询名 | 说明 |
|------|--------|------|
| 苏州 | 苏州 | 中文直接查询 |
| 银川 | 银川 | 中文直接查询 |
| 三亚 | 三亚 | 中文直接查询 |
| 拉萨 | 拉萨 | 中文直接查询 |
| 巴厘岛 | Indonesia+Balinese 或 Bali | 印尼，英文 |
| 美娜多 | Manado | 印尼北苏拉威西 |
| 北京 | 北京 | 默认城市 |

**注意**：
- 中文字符通常可以直接查询
- 国外地点建议用英文名
- 多词地点用 `+` 连接（空格 URL 编码）

## 完整格式输出

```bash
# 更详细的天气信息（包括 3 天预报）
curl -s "wttr.in/苏州?T"
```

## 户外探险专用查询

```python
# 针对户外/潜雪/无人区行程的专用查询
locations = {
    "出发地": "北京",
    "中转站": "银川", 
    "目的地": "拉萨",  # 无人区穿越起点
    "潜水胜地": "三亚",
    "滑雪场": "银川"  # 贺兰山滑雪
}
```

## 快捷别名

添加到 `.zshrc`:
```bash
# 多地点天气查询
alias weather-multi='python3 ~/.openclaw/workspace/scripts/weather-multipoint.py'

# 查询特定地点
alias weather-su='curl -s "wttr.in/苏州?format=%c+%t"'
alias weather-lz='curl -s "wttr.in/拉萨?format=%c+%t"'
alias weather-sy='curl -s "wttr.in/三亚?format=%c+%t"'
alias weather-by='curl -s "wttr.in/北京?format=%c+%t"'
```

## 注意事项

1. **时区**: wttr.in 返回当地时间
2. **温度单位**: 默认摄氏度，可加 `?m` (公制) 或 `?u` (英制)
3. **超时设置**: 国外地点可能较慢，建议 10 秒超时
4. **数据准确性**: 仅供参考，重要行程请查询当地气象部门
