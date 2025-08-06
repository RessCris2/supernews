# fetch daily update from repository
import requests
import datetime
import json

# 仓库信息
owner = "a2aproject"
repo = "A2A"

# 计算24小时前的时间
time_24h_ago = (datetime.datetime.now() - datetime.timedelta(hours=24)).isoformat() + "Z"

# GitHub API端点
url = f"https://api.github.com/repos/{owner}/{repo}/issues"

# 请求参数
params = {
    "state": "all",
    "since": time_24h_ago,
    "per_page": 100,
    "page": 1
}

# 发送请求
response = requests.get(url, params=params)
response.raise_for_status()  # 检查请求是否成功
issues = response.json()

# 区分issues和pull requests
filtered_issues = []
filtered_prs = []

for item in issues:
    # 检查更新时间是否在24小时内（API的since参数可能不完全准确，二次验证）
    updated_at = item["updated_at"]
    if updated_at >= time_24h_ago:
        if "pull_request" in item:
            # 这是一个PR
            filtered_prs.append({
                "number": item["number"],
                "title": item["title"],
                "updated_at": item["updated_at"],
                "state": item["state"],
                "url": item["html_url"],
                "author": item["user"]["login"]
            })
        else:
            # 这是一个普通issue
            filtered_issues.append({
                "number": item["number"],
                "title": item["title"],
                "updated_at": item["updated_at"],
                "state": item["state"],
                "url": item["html_url"],
                "author": item["user"]["login"]
            })

# 准备Markdown内容
md_content = f"# GitHub仓库 {owner}/{repo} 每日更新 ({datetime.datetime.now().strftime('%Y-%m-%d')})\n\n"

md_content += "## Issues 更新\n\n"
if filtered_issues:
    md_content += "| 编号 | 标题 | 状态 | 更新时间 | 作者 | 链接 |\n"
    md_content += "|------|------|------|----------|------|------|\n"
    for issue in filtered_issues:
        md_content += f"| #{issue['number']} | {issue['title']} | {issue['state']} | {issue['updated_at']} | @{issue['author']} | [查看]({issue['url']}) |\n"
else:
    md_content += "过去24小时内没有更新的issues。\n\n"

md_content += "## Pull Requests 更新\n\n"
if filtered_prs:
    md_content += "| 编号 | 标题 | 状态 | 更新时间 | 作者 | 链接 |\n"
    md_content += "|------|------|------|----------|------|------|\n"
    for pr in filtered_prs:
        md_content += f"| #{pr['number']} | {pr['title']} | {pr['state']} | {pr['updated_at']} | @{pr['author']} | [查看]({pr['url']}) |\n"
else:
    md_content += "过去24小时内没有更新的pull requests。\n\n"

# 保存到文件
with open("GitHub仓库每日更新.md", "w", encoding="utf-8") as f:
    f.write(md_content)

print("文件生成成功: GitHub仓库每日更新.md")