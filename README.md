# SearchPaperByEmbedding

## Test change 1
## Test change 2


一个用于 **爬取论文 / 招聘信息**，并基于 **向量嵌入（Embedding）做语义检索** 的轻量级工具集。

目前主要包含三类功能：

- 从 **arXiv / IEEE / ICLR** 等来源抓取论文信息，并保存为 JSON
- 从 **大连理工大学就业信息网** 抓取招聘信息，并保存为 CSV
- 使用 Embedding 对论文文本做 **语义搜索 / 筛选**

---

## 📂 项目结构（主要文件说明）

>（只列出核心、有用的文件，方便你和别人快速理解）

| 文件 / 目录 | 说明 |
|------------|------|
| `Crawl4arxiv.py` | 爬取 arXiv 论文的脚本（按关键词检索，保存为 JSON） |
| `Crawl4IEEE.py` | 爬取 IEEE 相关论文 / 文献的脚本（按关键词检索，保存为 JSON） |
| `CrawlworkDalian.py` | 爬取大连理工大学就业信息网的招聘数据，输出 CSV |
| `crawl.py` | 通用爬虫逻辑或工具函数（视你代码实际而定，可在注释中再细化） |
| `search.py` | 基于嵌入向量（Embedding）的语义检索核心逻辑 |
| `demo.py` | 简单使用示例（调用搜索函数，演示如何用 Embedding 检索） |
| `iclr2026_papers.json` | ICLR 2026 相关论文的示例数据（爬虫输出样例） |
| `rag_communications_arxiv.json` | 通信领域 + RAG 相关论文的示例数据 |
| `rag_wireless_arxiv.json` | 无线通信 + RAG 相关论文的示例数据 |
| `dalian_jobs_dlut.csv` | 大连地区单位招聘信息示例数据（由 `CrawlworkDalian.py` 生成） |
| `dalian_orgs_from_dlut_career.csv` | 从 DLUT 就业平台抽取的单位信息示例 |
| `requirements.txt` | Python 依赖列表 |
| `LICENSE` | 开源协议（当前为 MIT 或其他，你可按实际内容为准） |
| `README.md` | 项目说明文档（你正在看的这个） |

---

## 🛠 环境与依赖安装

本项目基于 Python 开发，建议使用 **Python 3.9+**（你当前的环境为 `PaperSearchEmbedding` 也可以继续用）。

### 1. 克隆/下载代码（本地已有可跳过）

```bash
git clone https://github.com/your-name/SearchPaperByEmbedding-main.git
cd SearchPaperByEmbedding-main

