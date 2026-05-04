#!/bin/bash
# 自动重试脚本：确保 embedding 配置添加到 OpenClaw 配置中
# 用途：循环尝试直到配置成功添加并验证

CONFIG_FILE="/Users/jingbo/.openclaw/openclaw.json"
MAX_ATTEMPTS=10
attempt=0

echo "开始配置嵌入模型... (最多尝试 $MAX_ATTEMPTS 次)"

while [ $attempt -lt $MAX_ATTEMPTS ]; do
    attempt=$((attempt + 1))
    echo "=== 第 $attempt 次尝试 ==="
    
    # 使用 Python 可靠地添加配置
    python3 << 'EOF'
import json
import sys

config_file = "/Users/jingbo/.openclaw/openclaw.json"

try:
    # 读取现有配置
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    # 添加或更新 embedding 配置
    config['embedding'] = {
        "provider": "ollama",
        "model": "bge-m3:latest",
        "dimensions": 1024
    }
    
    # 写回文件
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("配置已写入")
    
except Exception as e:
    print(f"写入失败: {e}", file=sys.stderr)
    sys.exit(1)
EOF
    
    # 验证是否成功
    if grep -q '"embedding"' "$CONFIG_FILE"; then
        echo "✅ 配置添加成功！"
        echo "配置内容:"
        grep -A 4 '"embedding"' "$CONFIG_FILE"
        
        # 重启 OpenClaw 使配置生效
        echo ""
        echo "正在重启 OpenClaw..."
        openclaw gateway restart --note "embedding 配置已启用"
        
        echo ""
        echo "✅ 任务完成！配置已添加并重启。"
        exit 0
    else
        echo "❌ 验证失败，配置未添加成功，继续尝试..."
        sleep 1
    fi
done

echo "❌ 经过 $MAX_ATTEMPTS 次尝试后仍失败，请手动检查"
exit 1