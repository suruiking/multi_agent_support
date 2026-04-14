import json

#大模型经常会返回带 json 格式的文本（不是纯 JSON），原生 json.loads() 会直接报错崩溃；
def safe_parse_json(text: str, default: dict = None) -> dict:
    """
    安全地解析 JSON 文本，处理 Markdown 代码块包裹的情况。
    解析失败时返回 default。
    """
     # 2. 如果用户没有传入默认值，就自动设为空字典，避免None报错
    if default is None:
        default = {}

     # 3. 去除文本首尾的空格、换行符（清理格式）
    content = text.strip()


    # 4. 处理大模型最常见的格式：```json { ... } ```
    if "```json" in content:
        try:
            content = content.split("```json")[1].split("```")[0]
        except IndexError:
            pass

        # 5. 兼容普通```代码块格式 
    elif "```" in content:
        try:
            parts = content.split("```")
            if len(parts) >= 2:
                content = parts[1]
        except IndexError:
            pass
    
    # 6. 再次清理首尾空白
    content = content.strip()

    # 7. 尝试解析JSON
    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        print(f"   ⚠️ JSON 解析失败: {e}")
        return default
