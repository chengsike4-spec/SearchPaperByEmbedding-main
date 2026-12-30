import os
import requests

BASE_URL = "https://ieeexploreapi.ieee.org/api/v1/search/articles"

def search_ieee(query, max_results=20):
    api_key = os.environ.get("IEEE_XPLORE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Please set the IEEE_XPLORE_API_KEY environment variable before running this script.")

    params = {
        "apikey": api_key,
        "format": "json",
        "querytext": query,
        "max_records": max_results,
        "start_record": 1,
        "sort_order": "desc",
        "sort_field": "publication_year",
    }

    # 多加一个正常的 User-Agent
    headers = {
        "User-Agent": "DLUT-Research-Tool/1.0",
        "Accept": "application/json",
    }

    resp = requests.get(BASE_URL, params=params, headers=headers, timeout=10)

    print("HTTP status:", resp.status_code)

    # 如果不是 200，先把错误内容打印出来
    if resp.status_code != 200:
        print("==== ERROR BODY (前500字符) ====")
        print(resp.text[:500])
        print("==== ERROR BODY END ====")
        return None

    # 状态码正常，再尝试解析 JSON
    try:
        data = resp.json()
    except ValueError:
        print("返回的不是 JSON，原始内容前500字符：")
        print(resp.text[:500])
        return None

    return data

if __name__ == "__main__":
    query = "LLM for communication"
    result = search_ieee(query, max_results=10)

    if result is None:
        print("请求失败，见上面的错误信息。")
    else:
        articles = result.get("articles", [])
        print(f"Found {len(articles)} articles.")
        for i, art in enumerate(articles, 1):
            title = art.get("title")
            year = art.get("publication_year")
            doi = art.get("doi")
            print(f"{i}. {title} ({year}), DOI: {doi}")
