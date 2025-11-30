import requests
import time
import csv

BASE = "https://job.dlut.edu.cn"
API_URL = BASE + "/f/recruitmentinfo/ajax_frontRecruitinfo"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36"
}

def fetch_page(page_no: int, page_size: int = 15):
    """
    调用一次接口，返回 object 字段（里面有 pageNo/totalPage/list）
    """
    params = {
        "pageNo": page_no,
        "pageSize": page_size,
        "ts": int(time.time() * 1000),  # 跟浏览器一样带个时间戳
    }
    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("state") != 1:
        raise RuntimeError(f"接口返回异常: state={data.get('state')}, msg={data.get('msg')}")
    return data["object"]


def crawl_all_dalian():
    """
    抓取所有页，并筛选出公司名里含“ 大连 ”的记录
    返回一个 list[dict]
    """
    results = []

    # 先抓第一页，拿到总页数
    first_obj = fetch_page(1)
    total_page = first_obj["totalPage"]
    page_size = first_obj["pageSize"]
    print(f"总页数: {total_page}, 每页 {page_size} 条, 共 {first_obj['count']} 条记录")

    def handle_obj(obj):
        for item in obj["list"]:
            corp_info = item.get("corporationinfo", {}) or {}
            corp_name = item.get("corporationName") or corp_info.get("name") or ""
            # 只保留公司名里包含“大连”的
            if "大连" not in corp_name:
                continue

            rec = {
                "corporation_name": corp_name,
                "recruit_title": item.get("title", ""),
                "start_time": item.get("startTime", ""),
                "end_time": item.get("endTime", ""),
                "major_name": item.get("majorName", ""),
                "position_num": item.get("positionNum", ""),
                # 招聘详情页链接
                "recruit_url": BASE + item.get("url", ""),
                # 公司详情页链接
                "corp_url": BASE + corp_info.get("url", ""),
            }
            results.append(rec)

    # 处理第一页
    handle_obj(first_obj)

    # 其余页
    for page in range(2, total_page + 1):
        print(f"抓取第 {page}/{total_page} 页 ...")
        obj = fetch_page(page)
        handle_obj(obj)
        time.sleep(0.3)  # 稍微歇一下，别太猛

    return results


def save_to_csv(records, filename="dalian_jobs_dlut.csv"):
    if not records:
        print("没有抓到任何“大连”单位的记录。")
        return
    fieldnames = [
        "corporation_name",
        "recruit_title",
        "start_time",
        "end_time",
        "position_num",
        "major_name",
        "recruit_url",
        "corp_url",
    ]
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in records:
            writer.writerow(row)
    print(f"共 {len(records)} 条记录，已保存到 {filename}")


if __name__ == "__main__":
    records = crawl_all_dalian()
    save_to_csv(records)
