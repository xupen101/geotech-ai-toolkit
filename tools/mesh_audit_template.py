#!/usr/bin/env python3
"""
通用网格节点表快速体检与哈希留痕脚本（适用于 FLAC3D / ANSYS / GMS 导出节点检查）
检查项：
1. 输入文件 SHA-256 哈希（保证排查结果可追溯、可复验）；
2. 节点 ID 重复检测；
3. NaN / Inf / 非法坐标检测；
4. 空间重合（重复节点）检测（按给定容差网格量化）；
5. 模型包围盒尺寸输出（一眼识别 m vs mm 单位导出错误）。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_nodes(csv_path: Path, tol: float) -> dict:
    seen_ids = set()
    dup_ids = []
    invalid_rows = []
    spatial_buckets: dict[tuple[int, int, int], list[str]] = defaultdict(list)

    xs, ys, zs = [], [], []
    total = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            total += 1
            nid = str(row.get("node_id", "")).strip()
            if nid in seen_ids:
                dup_ids.append(nid)
            seen_ids.add(nid)
            try:
                x = float(row["x"])
                y = float(row["y"])
                z = float(row["z"])
                if not all(math.isfinite(v) for v in (x, y, z)):
                    raise ValueError("non-finite")
            except Exception as e:
                invalid_rows.append({"line": line_no, "node_id": nid, "reason": str(e)})
                continue

            xs.append(x)
            ys.append(y)
            zs.append(z)
            key = (round(x / tol), round(y / tol), round(z / tol))
            spatial_buckets[key].append(nid)

    coincident_groups = [ids for ids in spatial_buckets.values() if len(ids) > 1]
    bbox = {
        "x_min": min(xs) if xs else None,
        "x_max": max(xs) if xs else None,
        "y_min": min(ys) if ys else None,
        "y_max": max(ys) if ys else None,
        "z_min": min(zs) if zs else None,
        "z_max": max(zs) if zs else None,
        "span_x": round(max(xs) - min(xs), 6) if xs else 0,
        "span_y": round(max(ys) - min(ys), 6) if ys else 0,
        "span_z": round(max(zs) - min(zs), 6) if zs else 0,
    }

    warnings = []
    if dup_ids:
        warnings.append(f"发现 {len(dup_ids)} 个重复节点 ID，请核查是否发生网格重复导入")
    if coincident_groups:
        warnings.append(f"在容差 {tol} 下发现 {len(coincident_groups)} 组空间重合节点，请核查交界面是否未建立共享拓扑")
    if invalid_rows:
        warnings.append(f"发现 {len(invalid_rows)} 行非法/缺失坐标")
    if bbox["span_x"] > 10000 or bbox["span_y"] > 10000:
        warnings.append("模型跨度超过 10000，请核查是否误将毫米(mm)按米(m)导入")

    return {
        "file": str(csv_path.name),
        "sha256": sha256_file(csv_path),
        "total_nodes": total,
        "tolerance": tol,
        "bbox": bbox,
        "duplicate_id_count": len(dup_ids),
        "duplicate_ids_sample": dup_ids[:10],
        "coincident_node_groups_count": len(coincident_groups),
        "coincident_node_groups_sample": coincident_groups[:10],
        "invalid_row_count": len(invalid_rows),
        "status": "PASS" if not warnings else "WARN",
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="通用网格节点文件体检与哈希留痕脚本")
    parser.add_argument("--nodes", required=True, type=Path, help="节点 CSV 文件（列：node_id,x,y,z）")
    parser.add_argument("--tol", type=float, default=1e-4, help="重合节点判定容差（默认 1e-4）")
    parser.add_argument("--report", type=Path, default=None, help="输出 JSON 审计报告路径")
    args = parser.parse_args()

    result = audit_nodes(args.nodes, args.tol)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
        print(f"[OK] Audit finished ({result['status']}) -> {args.report}")
    else:
        print(text)


if __name__ == "__main__":
    main()
