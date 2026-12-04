"""S13: xuất kết quả chất lượng thành metric Prometheus (Track 5 / Module 6: Prometheus + Grafana).

Job batch không sống đủ lâu để Prometheus scrape, nên mẫu chuẩn là đẩy lên Pushgateway
rồi Prometheus scrape Pushgateway với honor_labels: true. Bài này viết định dạng text exposition
bằng tay để hiểu nó; khi làm thật có thể dùng prometheus-client (CollectorRegistry + push_to_gateway).
"""

from math import isfinite

from lib.clock import parse_utc

ACTION_LEVEL = {"PASS": 0, "WARN": 1, "QUARANTINE": 2, "HOLD": 3}


def _escape_label(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def render_metrics(rules: list, batch_action: str, finished_at: str) -> str:
    """Nhận kết quả luật [{"rule_id", "dimension", "pass_rate" (0–100 hoặc None), "eligible_count"}],
    hành động của batch (PASS/WARN/QUARANTINE/HOLD) và mốc kết thúc UTC "...Z".
    Trả văn bản text exposition 0.0.4, mỗi họ metric có dòng # HELP và # TYPE gauge:
    - n20_quality_rule_pass_ratio{dimension,rule_id}: pass_rate / 100, làm tròn 4 chữ số.
      Luật có pass_rate None (không có hàng đủ điều kiện) thì bỏ qua, không phát NaN.
    - n20_quality_rule_eligible_rows{dimension,rule_id}: eligible_count (mọi luật).
    - n20_quality_batch_action_level: theo ACTION_LEVEL.
    - n20_quality_last_success_timestamp_seconds: epoch giây của finished_at, chỉ khi batch PASS hoặc WARN.
    Nhãn sắp theo tên; giá trị nhãn thoát \\ thành \\\\, " thành \\" và xuống dòng thành \\n.
    Mẫu trong cùng họ sắp theo rule_id. Văn bản kết thúc bằng một ký tự xuống dòng.
    """
    ratios, counts = [], []
    for rule in sorted(rules, key=lambda row: row["rule_id"]):
        dimension = _escape_label(rule["dimension"])
        rule_id = _escape_label(rule["rule_id"])
        labels = f'{{dimension="{dimension}",rule_id="{rule_id}"}}'
        rate = rule["pass_rate"]
        if rate is not None:
            if not isfinite(rate) or not 0 <= rate <= 100:
                raise ValueError("Tỷ lệ đạt phải hữu hạn và trong khoảng 0–100")
            ratios.append((labels, round(rate / 100, 4)))
        counts.append((labels, rule["eligible_count"]))

    families = [
        ("rule_pass_ratio", "Fraction of eligible units that passed.", ratios),
        ("rule_eligible_rows", "Number of eligible units.", counts),
        ("batch_action_level", "Batch action: PASS 0, WARN 1, QUARANTINE 2, HOLD 3.",
         [("", ACTION_LEVEL[batch_action])]),
    ]
    if batch_action in {"PASS", "WARN"}:
        timestamp = parse_utc(finished_at).timestamp()
        families.append(("last_success_timestamp_seconds", "Time of the last successful batch.", [("", timestamp)]))

    lines = []
    for suffix, help_text, samples in families:
        name = f"n20_quality_{suffix}"
        lines.extend([f"# HELP {name} {help_text}", f"# TYPE {name} gauge"])
        lines.extend(f"{name}{labels} {value}" for labels, value in samples)
    return "\n".join(lines) + "\n"


def push_metrics(text: str, gateway_url: str, job: str = "n20_quality") -> int:
    """Tùy chọn, cần Pushgateway (compose profile obs). Gửi PUT {gateway_url}/metrics/job/{job}
    với Content-Type "text/plain; version=0.0.4". Trả mã HTTP. Chỉ chạy với địa chỉ 127.0.0.1.
    """
    raise NotImplementedError("TODO S13: push_metrics")
