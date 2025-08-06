import requests
import datetime
import re
from collections import defaultdict

# 仓库信息
owner = "a2aproject"
repo = "A2A"

# 需要分析的条目编号（issues和PR）
items_to_analyze = {
    "issues": [958, 861, 858, 761],
    "pulls": [959]
}

# 存储完整内容和分析结果
analysis_results = []

# 关键词提取函数（简单版本）
def extract_keywords(text, top_n=5):
    if not text:
        return []
    # 移除特殊字符和数字
    text = re.sub(r'[^a-zA-Z\s]', '', text.lower())
    # 分割单词并过滤停用词
    stop_words = set(["the", "and", "of", "to", "a", "in", "is", "it", "you", "that", "he", "she", "this"])
    words = [word for word in text.split() if word not in stop_words and len(word) > 3]
    # 计算词频
    word_counts = defaultdict(int)
    for word in words:
        word_counts[word] += 1
    # 返回Top N关键词
    return [word for word, _ in sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]]

# 获取Issue完整内容并分析
for issue_number in items_to_analyze["issues"]:
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}"
    response = requests.get(url)
    response.raise_for_status()
    issue = response.json()
    
    # 提取完整内容
    full_body = issue["body"] or "无描述内容"
    
    # 分析关注点
    keywords = extract_keywords(full_body)
    focus_areas = []
    
    # 根据关键词和内容判断关注点类型
    if "feat" in issue["title"].lower() or "feature" in issue["title"].lower():
        focus_areas.append("功能需求")
    if "question" in [label["name"].lower() for label in issue["labels"]] or "consultation" in issue["title"].lower():
        focus_areas.append("咨询讨论")
    if "parameter" in full_body.lower() or "api" in full_body.lower():
        focus_areas.append("API设计")
    if "task" in full_body.lower() or "list" in full_body.lower():
        focus_areas.append("任务管理")
    
    analysis_results.append({
        "type": "Issue",
        "number": issue_number,
        "title": issue["title"],
        "focus_areas": focus_areas,
        "keywords": keywords,
        "summary": full_body[:500] + "..." if len(full_body) > 500 else full_body
    })

# 获取PR完整内容并分析
for pr_number in items_to_analyze["pulls"]:
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    response = requests.get(url)
    response.raise_for_status()
    pr = response.json()
    
    # 提取完整内容
    full_body = pr["body"] or "无描述内容"
    
    # 分析关注点
    keywords = extract_keywords(full_body)
    focus_areas = ["代码优化"] if "clean up" in full_body.lower() or "comment" in full_body.lower() else []
    if "addresses" in full_body.lower():
        focus_areas.append("问题修复")
    
    analysis_results.append({
        "type": "Pull Request",
        "number": pr_number,
        "title": pr["title"],
        "focus_areas": focus_areas,
        "keywords": keywords,
        "summary": full_body[:500] + "..." if len(full_body) > 500 else full_body
    })

# 生成关注点分析报告
md_content = f"# GitHub仓库 {owner}/{repo} 关注点分析报告 ({datetime.datetime.now().strftime('%Y-%m-%d')})\n\n"

# 汇总所有关注点
all_focus_areas = defaultdict(int)
for item in analysis_results:
    for area in item["focus_areas"]:
        all_focus_areas[area] += 1

md_content += "## 📊 整体关注点分布\n\n"
md_content += "| 关注点 | 出现次数 |\n"
md_content += "|--------|----------|\n"
for area, count in all_focus_areas.items():
    md_content += f"| {area} | {count} |\n"
md_content += "\n"

# 详细条目分析
md_content += "## 🔍 详细条目分析\n\n"
for item in analysis_results:
    md_content += f"### {item['type']} #{item['number']}: {item['title']}\n\n"
    md_content += f"**主要关注点**: {', '.join(item['focus_areas']) or '未明确'}\n"
    md_content += f"**关键词**: {', '.join(item['keywords'])}\n\n"
    md_content += "**内容摘要**:\n"
    md_content += f"> {item['summary']}\n\n"
    md_content += "---\n\n"

# 保存分析报告
with open("GitHub仓库关注点分析.md", "w", encoding="utf-8") as f:
    f.write(md_content)

print("文件生成成功: GitHub仓库关注点分析.md")