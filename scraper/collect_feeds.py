"""RSS 목록만 모아 feeds/latest.json 에 저장합니다 (GitHub Actions 용).

Claude 아침판 예약 작업은 웹 페이지를 직접 열 때 승인이 필요할 수 있어서,
GitHub 가 미리 RSS 를 받아 저장소에 넣어 두고 아침판은 git 으로 이 파일을 읽습니다.
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta, timezone

from .config import FEEDS
from .fetch import fetch_all

KST = timezone(timedelta(hours=9))
OUT = os.getenv("FEEDS_OUT", "feeds/latest.json")
LOOKBACK = int(os.getenv("FEEDS_LOOKBACK_HOURS", "30"))


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    articles, report = fetch_all(FEEDS, LOOKBACK)
    seen = set()
    items = []
    for a in sorted(articles, key=lambda x: x.published, reverse=True):
        if a.link in seen:
            continue
        seen.add(a.link)
        items.append(
            {
                "category": a.category,
                "source": a.source,
                "title": a.title,
                "link": a.link,
                "published": datetime.fromtimestamp(a.published, KST).isoformat(timespec="minutes"),
                "description": a.description[:300],
            }
        )
    data = {
        "fetched_at": datetime.now(KST).isoformat(timespec="minutes"),
        "lookback_hours": LOOKBACK,
        "report": report,
        "items": items,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"{len(items)}개 기사 저장 → {OUT}")
    for k, v in report.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
