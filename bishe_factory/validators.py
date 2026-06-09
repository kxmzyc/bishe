from __future__ import annotations

import re


def validate_sql(sql: str) -> list[str]:
    warnings: list[str] = []
    table_count = len(re.findall(r"\bCREATE\s+TABLE\b", sql, flags=re.IGNORECASE))
    if table_count < 8:
        warnings.append(f"CREATE TABLE 数量偏少：{table_count}，目标至少 8 张。")

    for field in ("id", "create_time", "update_time", "is_deleted"):
        if field not in sql:
            warnings.append(f"缺少通用字段：{field}。")

    if "COMMENT" not in sql.upper():
        warnings.append("未检测到 COMMENT，答辩和维护价值会下降。")

    return warnings


def validate_backend(markdown: str) -> list[str]:
    warnings: list[str] = []
    if "@Transactional" not in markdown:
        warnings.append("未检测到 @Transactional。")
    if markdown.count("class ") < 2:
        warnings.append("Service 实现类数量可能不足 2 个。")
    if "@Service" not in markdown:
        warnings.append("未检测到 @Service。")
    return warnings
