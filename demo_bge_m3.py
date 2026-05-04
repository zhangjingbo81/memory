#!/usr/bin/env python3
"""
bge-m3 模型演示脚本
演示文本嵌入、相似度计算和语义搜索
"""

import requests
import json
import numpy as np
from pathlib import Path

# Ollama API 配置
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
MODEL_NAME = "bge-m3:latest"

def get_embedding(text: str) -> list:
    """获取文本的嵌入向量"""
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={
                "model": MODEL_NAME,
                "prompt": text
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()["embedding"]
    except Exception as e:
        print(f"❌ 嵌入失败：{e}")
        return None

def cosine_similarity(vec1: list, vec2: list) -> float:
    """计算余弦相似度"""
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def semantic_search(query: str, documents: dict) -> list:
    """语义搜索：根据查询返回最相关的文档"""
    query_embedding = get_embedding(query)
    if not query_embedding:
        return []
    
    results = []
    for doc_id, content in documents.items():
        doc_embedding = get_embedding(content)
        if doc_embedding:
            similarity = cosine_similarity(query_embedding, doc_embedding)
            results.append({
                "doc_id": doc_id,
                "similarity": similarity,
                "content": content
            })
    
    # 按相似度降序排序
    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results

def main():
    print("=" * 60)
    print("🧠 bge-m3 模型实际演示")
    print("=" * 60)
    
    # 1. 读取示例文档
    memory_dir = Path("/Users/jingbo/.openclaw/workspace/memory")
    documents = {}
    
    for file in memory_dir.glob("demo-search-*.md"):
        content = file.read_text()
        # 提取关键内容（简化演示）
        key_content = " ".join(line.strip() for line in content.split("\n") if not line.startswith("#") and line.strip())
        documents[file.name] = key_content[:200]  # 限制长度
    
    print(f"\n📄 找到 {len(documents)} 个示例文档:")
    for doc_id in documents:
        print(f"   - {doc_id}")
    
    # 2. 演示：不同查询的语义搜索
    queries = [
        "心跳任务配置",
        "API 密钥配置问题",
        "系统升级日志"
    ]
    
    for query in queries:
        print(f"\n🔍 查询：{query}")
        print("-" * 40)
        
        results = semantic_search(query, documents)
        for i, result in enumerate(results[:2], 1):
            print(f"{i}. {result['doc_id']}")
            print(f"   相似度：{result['similarity']:.4f}")
            print(f"   内容预览：{result['content'][:100]}...")
            print()
    
    # 3. 演示：直接向量相似度比较
    print("📊 直接向量相似度比较")
    print("-" * 40)
    
    text1 = "配置心跳任务"
    text2 = "设置心跳检查清单"
    text3 = "升级系统版本"
    
    emb1 = get_embedding(text1)
    emb2 = get_embedding(text2)
    emb3 = get_embedding(text3)
    
    sim_1_2 = cosine_similarity(emb1, emb2)
    sim_1_3 = cosine_similarity(emb1, emb3)
    sim_2_3 = cosine_similarity(emb2, emb3)
    
    print(f"'{text1}' 与 '{text2}': {sim_1_2:.4f}")
    print(f"'{text1}' 与 '{text3}': {sim_1_3:.4f}")
    print(f"'{text2}' 与 '{text3}': {sim_2_3:.4f}")
    
    print("\n✅ 演示完成！")
    print("📌 关键发现：语义相似的文本向量相似度更高")

if __name__ == "__main__":
    main()