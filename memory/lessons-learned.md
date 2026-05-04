# 经验教训 - 配置修改

## 2026-05-02: OpenClaw 嵌入模型配置失败教训

### 问题描述
三次使用 `edit` 工具添加 embedding 配置，工具都返回"Successfully replaced"但实际文件根本没改。

### 根本原因
1. **edit 工具的匹配逻辑问题**：`oldText` 必须完全匹配文件中唯一的文本区域
2. **JSON 文件的细微差异**：空格、换行、缩进的微小差异都导致匹配失败
3. **没有验证步骤**：盲目相信工具返回，没有用 shell 命令二次验证

### 正确的做法
1. **永远验证**：任何文件修改后必须用 shell 命令确认结果
2. **备选方案**：当 edit 工具不可靠时，用 `python3` + `json` 库直接读写
3. **自动重试**：对于关键任务，创建循环重试脚本直到成功

### 解决方案
使用 Python 的 json 库直接读写配置文件，这是最可靠的方式：

```bash
python3 -c "
import json
with open('config.json', 'r') as f:
    config = json.load(f)
config['new_key'] = {'value': 'data'}
with open('config.json', 'w') as f:
    json.dump(config, f, indent=2)
"
```

### 教训总结
- **不要相信工具返回** - 必须用独立命令验证
- **JSON 修改用专用工具** - 不要用字符串替换
- **关键任务要有重试机制** - 直到成功为止

---
记录时间：2026-05-02 02:37