import argparse
from itertools import islice
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.contracts import load_contract
from lib.io import canonical, write_json, write_text
from lib.llm import draft
from lib.paths import CONTRACTS, DATA, RESULTS
from stretch.draft_review import review


def run(out):
    """Nhận thư mục results cần ghi bản nháp, đối chiếu và usage.
    Trả danh sách vấn đề từ bản nháp so với hợp đồng chuẩn.
    Xử lý YAML sai hoặc YAML bọc trong code fence. Mặc định mock.
    Mẫu tối đa 50 lần nhận cho bản nháp mock có 4 sai lệch.

    Khi bị kẹt, xem docs/PSEUDOCODE.md và B-M1 s97.
    """
    source = DATA / "integration" / "order_events.jsonl"
    allowed = ("order_id", "status", "amount_vnd", "currency")
    with source.open(encoding="utf-8") as stream:
        samples = [
            {key: after[key] for key in allowed if key in after}
            for line in islice(stream, 50)
            if isinstance(after := json.loads(line).get("after"), dict)
        ]
    messages = [
        {"role": "system", "content": "Draft an ODCS 3.2.0 orders contract. Return only YAML."},
        {"role": "user", "content": canonical(samples)},
    ]
    reply = draft(messages, out).strip()
    fence = re.fullmatch(r"```(?:yaml|yml)?\s*\n(.*?)\n```", reply, re.DOTALL | re.IGNORECASE)
    content = fence.group(1) if fence else reply
    folder = out / "stretch"
    write_text(folder / "draft.odcs.yaml", content + "\n")
    try:
        document = yaml.safe_load(content)
        issues = review(document, load_contract(CONTRACTS / "orders.odcs.yaml"),
                        load_contract(CONTRACTS / "customers.odcs.yaml"))
    except (yaml.YAMLError, KeyError, IndexError, TypeError, AttributeError, ValueError):
        issues = ["INVALID_DRAFT"]
    write_json(folder / "draft_review.json", {"issues": issues})
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="So bản nháp ODCS với hợp đồng chuẩn")
    parser.add_argument("--out", type=Path, default=RESULTS)
    print("\n".join(run(parser.parse_args().out)))
