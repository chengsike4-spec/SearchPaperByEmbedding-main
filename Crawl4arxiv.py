#!/usr/bin/env python3
import arxiv
import json
from datetime import datetime
from pathlib import Path

# ================== 配置区域 ==================

# 1) 检索式： RAG 相关 + 学科类别限制在网络/信号处理
#    这里使用 arXiv 的字段：
#    - ti:  标题
#    - abs: 摘要
#    - cat: 分类（cs.NI, cs.IT, eess.SP, eess.SY 等）
ARXIV_QUERY = (
    '('
    'ti:"retrieval-augmented generation" OR abs:"retrieval-augmented generation" OR '
    'ti:"retrieval augmented generation" OR abs:"retrieval augmented generation" OR '
    'ti:RAG OR abs:RAG'
    ') AND ('
    'cat:cs.NI OR cat:cs.IT OR cat:eess.SP OR cat:eess.SY'
    ')'
)

# 2) 本地二次筛选：无线通信相关关键词（全部转小写匹配）
WIRELESS_KEYWORDS = [
    "wireless",
    "cellular",
    "5g",
    "6g",
    "beyond 5g",
    "uav",
    "unmanned aerial vehicle",
    "mimo",
    "massive mimo",
    "ofdm",
    "noma",
    "channel",
    "beamforming",
    "radio access",
    "ran",
    "resource allocation",
    "power control",
    "spectrum",
    "communication system",
    "uplink",
    "downlink",
    "base station",
    "network slicing",
]

# 最多抓多少条（RAG+这些学科目前数量不大，1000 足够）
MAX_RESULTS = 1000

# 输出文件路径
OUTPUT_PATH = Path("rag_wireless_arxiv.json")


# ================== 工具函数 ==================

def is_wireless_related(title: str, summary: str) -> bool:
    """
    粗过滤：判断这篇文章是否“像是”无线网络/通信领域，
    通过在 title+summary 中搜索无线相关关键词来实现。
    """
    text = (title + " " + summary).lower()
    return any(kw in text for kw in WIRELESS_KEYWORDS)


def fetch_rag_wireless_papers():
    """
    从 arXiv 检索与 RAG + 无线网络相关的论文。
    第一步：用 ARXIV_QUERY 先限定到 RAG + 网络/信号处理学科；
    第二步：在本地再用 WIRELESS_KEYWORDS 做二次筛选。
    """
    search = arxiv.Search(
        query=ARXIV_QUERY,
        max_results=MAX_RESULTS,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    client = arxiv.Client()

    results_data = []
    total_raw = 0

    for result in client.results(search):
        total_raw += 1

        title = result.title.strip()
        summary = result.summary.strip()

        # 本地二次筛选：必须与无线网络相关
        if not is_wireless_related(title, summary):
            continue

        paper = {
            "arxiv_id": result.entry_id.split("/")[-1],
            "title": title,
            "summary": summary,
            "authors": [a.name for a in result.authors],
            "published": (
                result.published.isoformat()
                if isinstance(result.published, datetime)
                else str(result.published)
            ),
            "updated": (
                result.updated.isoformat()
                if isinstance(result.updated, datetime)
                else str(result.updated)
            ),
            "primary_category": result.primary_category,
            "categories": list(result.categories),
            "pdf_url": result.pdf_url,
            "entry_url": result.entry_id,
            "comment": result.comment,
            "journal_ref": result.journal_ref,
            "doi": result.doi,
        }

        results_data.append(paper)
        print(f"[keep] {paper['arxiv_id']}  {paper['title'][:80]}")

    print(f"\nRaw hits (RAG + cs.NI/IT/eess.SP/SY): {total_raw}")
    print(f"After wireless filtering: {len(results_data)}")

    return results_data


def save_as_json(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\nSaved {len(data)} papers to: {path.resolve()}")


if __name__ == "__main__":
    print("ArXiv query:")
    print(ARXIV_QUERY)
    print("\nFetching RAG + wireless communications papers from arXiv...\n")

    papers = fetch_rag_wireless_papers()
    save_as_json(papers, OUTPUT_PATH)
