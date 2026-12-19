#!/usr/bin/env python3
"""
通用岩土/地下工程多工况数值模拟结果后处理与自动出图脚本（零第三方依赖）
功能：
1. 读取多工况位移/应力原始 CSV（支持自定义单位缩放，如 m->mm, Pa->MPa）；
2. 自动按工况汇总最大值、平均值、末步值并输出对比汇总表 summary.csv；
3. 自动生成高清 SVG 多工况对比曲线图（displacement_compare.svg / stress_compare.svg），可直接插入 PPT/Word/网页。
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


COLORS = ["#1d4ed8", "#047857", "#d97706", "#dc2626", "#7c3aed", "#0891b2"]


def load_rows(csv_path: Path, disp_scale: float, stress_scale: float):
    cases: dict[str, list[dict]] = defaultdict(list)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            case_name = row["case"].strip()
            step = float(row["step"])
            disp = float(row["displacement"]) * disp_scale
            stress = float(row["stress"]) * stress_scale
            cases[case_name].append({"step": step, "disp": disp, "stress": stress})
    for rows in cases.values():
        rows.sort(key=lambda r: r["step"])
    return dict(cases)


def write_summary(cases: dict[str, list[dict]], out_csv: Path, disp_unit: str, stress_unit: str):
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "工况名称",
            "数据点数",
            f"最大位移({disp_unit})",
            f"末步位移({disp_unit})",
            f"最大应力({stress_unit})",
            f"末步应力({stress_unit})",
        ])
        for name, rows in cases.items():
            max_d = max(r["disp"] for r in rows)
            end_d = rows[-1]["disp"]
            max_s = max(r["stress"] for r in rows)
            end_s = rows[-1]["stress"]
            writer.writerow([name, len(rows), f"{max_d:.4f}", f"{end_d:.4f}", f"{max_s:.4f}", f"{end_s:.4f}"])


def render_svg_chart(
    cases: dict[str, list[dict]],
    y_key: str,
    title: str,
    x_label: str,
    y_label: str,
    out_svg: Path,
):
    w, h = 820, 440
    ml, mr, mt, mb = 78, 30, 52, 62
    pw, ph = w - ml - mr, h - mt - mb

    all_x = [r["step"] for rows in cases.values() for r in rows]
    all_y = [r[y_key] for rows in cases.values() for r in rows]
    xmin, xmax = min(all_x), max(all_x)
    ymin, ymax = min(0.0, min(all_y)), max(all_y) * 1.12
    if math.isclose(xmax, xmin):
        xmax = xmin + 1.0
    if math.isclose(ymax, ymin):
        ymax = ymin + 1.0

    def sx(x: float) -> float:
        return ml + (x - xmin) / (xmax - xmin) * pw

    def sy(y: float) -> float:
        return mt + ph - (y - ymin) / (ymax - ymin) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#ffffff" />',
        f'<text x="{w/2:.1f}" y="28" text-anchor="middle" font-family="Microsoft YaHei,Arial" font-size="16" font-weight="700" fill="#0f172a">{title}</text>',
    ]

    # Grid & Y ticks
    for i in range(6):
        val = ymin + (ymax - ymin) * i / 5
        py = sy(val)
        lines.append(f'<line x1="{ml}" y1="{py:.1f}" x2="{ml+pw}" y2="{py:.1f}" stroke="#e2e8f0" stroke-width="1" />')
        lines.append(f'<text x="{ml-10}" y="{py+4:.1f}" text-anchor="end" font-family="Arial" font-size="11" fill="#475569">{val:.2f}</text>')

    # X ticks
    for i in range(6):
        val = xmin + (xmax - xmin) * i / 5
        px = sx(val)
        lines.append(f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" stroke="#f1f5f9" stroke-width="1" />')
        lines.append(f'<text x="{px:.1f}" y="{mt+ph+18}" text-anchor="middle" font-family="Arial" font-size="11" fill="#475569">{val:.0f}</text>')

    # Axes
    lines.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" stroke="#334155" stroke-width="1.5" />')
    lines.append(f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="#334155" stroke-width="1.5" />')
    lines.append(f'<text x="{ml+pw/2:.1f}" y="{h-16}" text-anchor="middle" font-family="Microsoft YaHei,Arial" font-size="12" fill="#334155">{x_label}</text>')
    lines.append(f'<text x="22" y="{mt+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 22 {mt+ph/2:.1f})" font-family="Microsoft YaHei,Arial" font-size="12" fill="#334155">{y_label}</text>')

    # Polylines & Legend
    lx = ml + 14
    ly = mt + 16
    for idx, (name, rows) in enumerate(cases.items()):
        color = COLORS[idx % len(COLORS)]
        pts = " ".join(f"{sx(r['step']):.1f},{sy(r[y_key]):.1f}" for r in rows)
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.4" points="{pts}" />')
        for r in rows:
            lines.append(f'<circle cx="{sx(r["step"]):.1f}" cy="{sy(r[y_key]):.1f}" r="3.2" fill="{color}" />')
        lines.append(f'<rect x="{lx}" y="{ly-9}" width="16" height="4" fill="{color}" />')
        lines.append(f'<text x="{lx+22}" y="{ly-3}" font-family="Microsoft YaHei,Arial" font-size="11.5" fill="#1e293b">{name}</text>')
        lx += 165

    lines.append("</svg>")
    out_svg.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="多工况岩土数值模拟后处理与自动出图工具")
    parser.add_argument("--input", required=True, type=Path, help="输入 CSV 路径（列：case,step,displacement,stress）")
    parser.add_argument("--out-dir", required=True, type=Path, help="输出目录")
    parser.add_argument("--disp-scale", type=float, default=1000.0, help="位移缩放系数（默认 1000: m -> mm）")
    parser.add_argument("--disp-unit", default="mm", help="位移输出单位")
    parser.add_argument("--stress-scale", type=float, default=1e-6, help="应力缩放系数（默认 1e-6: Pa -> MPa）")
    parser.add_argument("--stress-unit", default="MPa", help="应力输出单位")
    args = parser.parse_args()

    cases = load_rows(args.input, args.disp_scale, args.stress_scale)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.out_dir / "summary.csv"
    write_summary(cases, summary_path, args.disp_unit, args.stress_unit)

    render_svg_chart(
        cases,
        "disp",
        f"多工况监测点位移演化对比 ({args.disp_unit})",
        "加载/开挖步 (Step)",
        f"位移 ({args.disp_unit})",
        args.out_dir / "displacement_compare.svg",
    )
    render_svg_chart(
        cases,
        "stress",
        f"多工况关键测点应力演化对比 ({args.stress_unit})",
        "加载/开挖步 (Step)",
        f"应力 ({args.stress_unit})",
        args.out_dir / "stress_compare.svg",
    )
    print(f"[OK] Processed {len(cases)} cases -> {args.out_dir}")


if __name__ == "__main__":
    main()
