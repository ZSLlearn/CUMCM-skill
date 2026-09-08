"""图表审计：检查目录中图表文件的完整性与基本质量。

用法:
    python figure_audit.py <figures_dir> [--questions q1 q2 ...] [--strict]

子问题命名（两种方言均识别，与 编程手说明.md 的命名规则一致）:
    - ASCII：文件名含 q1/q2/q3...（如 q1_xxx.png）
    - 中文：文件名含 问题1/问题2 或 问题一/问题二...（如 问题1_xxx.png、问题一_xxx.png）
    - 单问项目：存在任意图（含 figure1.png 这类无标记名）即视为覆盖

规则:
    - 多问项目：每个 --questions 声明的子问题必须至少有一张带对应标记的图；
      图里出现未声明的 qN/问题N 标记 → 提示（可能属于其它子问题，需补传或改名）。
    - 默认只要求 PNG 非空；SVG 存在时文本检查降级为提示，不判 FAIL；不强制 SVG/PNG 配对。
    - --strict 时：空文件、子问题覆盖缺失判 FAIL。
"""

from __future__ import annotations

import argparse
import os
import re
import sys

_CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
              "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def _question_index(s: str) -> int | None:
    """把子问题标识（q1 / 问题1 / 问题一 / 一）规整成数字；无法解析返回 None。"""
    digits = re.sub(r"[^0-9一二三四五六七八九十]", "", s or "")
    if not digits:
        return None
    if digits.isdigit():
        return int(digits)
    if digits in _CN_DIGITS:
        return _CN_DIGITS[digits]
    return None


def _file_indices(name: str) -> set[int]:
    """返回文件名中出现的子问题数字标记（qN 与 问题N/问题N中文 均计入）。"""
    idxs: set[int] = set()
    for m in re.finditer(r"q(\d+)", name, flags=re.IGNORECASE):
        idxs.add(int(m.group(1)))
    for m in re.finditer(r"问题([0-9]+|[一二三四五六七八九十]+)", name):
        v = _question_index(m.group(1))
        if v is not None:
            idxs.add(v)
    return idxs


def audit_dir(fig_dir: str, questions: list[str], strict: bool) -> int:
    if not os.path.isdir(fig_dir):
        print(f"FAIL: 图表目录不存在: {fig_dir}")
        return 1

    files = sorted(os.listdir(fig_dir))
    pngs = [f for f in files if f.lower().endswith(".png")]
    svgs = [f for f in files if f.lower().endswith(".svg")]
    pdfs = [f for f in files if f.lower().endswith(".pdf")]
    imgs = pngs + svgs + pdfs

    fails: list[str] = []
    warns: list[str] = []
    print(f"目录: {fig_dir}")
    print(f"PNG: {len(pngs)} 张, SVG: {len(svgs)} 张, PDF: {len(pdfs)} 张")

    empty = [
        f
        for f in files
        if os.path.isfile(os.path.join(fig_dir, f)) and os.path.getsize(os.path.join(fig_dir, f)) == 0
    ]
    if empty:
        msg = f"空文件: {empty}"
        if strict:
            fails.append(msg)
        else:
            warns.append(msg)

    for f in pngs:
        path = os.path.join(fig_dir, f)
        try:
            from PIL import Image

            with Image.open(path) as im:
                print(f"  {f}: {im.size[0]}x{im.size[1]}px, mode={im.mode}")
        except Exception as exc:  # noqa: BLE001
            warns.append(f"{f}: 无法读取图像尺寸 ({exc})")

    if svgs:
        warns.append(
            f"检测到 {len(svgs)} 张 SVG（存在即可，文本检查降级为提示，不判 FAIL）"
        )

    if questions:
        declared = [(_question_index(t), t) for t in questions]
        # 出现但未在 --questions 声明的子问题标记 → 提示
        found_q: set[int] = set()
        for f in imgs:
            found_q.update(_file_indices(f))
        declared_idx = {i for i, _ in declared if i is not None}
        extra = sorted(found_q - declared_idx)
        if extra:
            warns.append(
                "目录包含未在 --questions 中声明的子问题图(q" + "/q".join(str(i) for i in extra)
                + ")：若属于当前审计范围，请补传对应 --questions，或属无关图"
            )

        missing_q: list[str] = []
        if len(declared) == 1:
            # 单问项目：存在任意图即视为覆盖（figureN.png 等无标记名亦可）
            if not imgs:
                missing_q = [questions[0]]
            else:
                print("单问题项目：检测到图表，视为覆盖（figureN 命名亦可）")
        else:
            for idx, tok in declared:
                if idx is None:
                    covered = [f for f in imgs if tok in f]  # 兼容任意文本标识
                else:
                    covered = [f for f in imgs if idx in _file_indices(f)]
                if not covered:
                    missing_q.append(tok)
        if missing_q:
            msg = f"以下子问题无图表覆盖: {missing_q}"
            if strict:
                fails.append(msg)
            else:
                warns.append(msg)
        else:
            print(f"子问题覆盖: {', '.join(questions)} 均有图表")

    for w in warns:
        print(f"WARN: {w}")
    for f in fails:
        print(f"FAIL: {f}")

    if fails:
        print("结果: FAIL")
        return 1
    print("结果: PASS" + ("（含警告）" if warns else ""))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="图表审计")
    ap.add_argument("fig_dir", help="图表目录")
    ap.add_argument(
        "--questions", nargs="*", default=[],
        help="子问题标识，如 q1 q2 q3 或 问题一 问题二（多问必带标记；单问可不带）",
    )
    ap.add_argument("--strict", action="store_true", help="严格模式：空文件/覆盖缺失判 FAIL")
    args = ap.parse_args()
    return audit_dir(args.fig_dir, args.questions, args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
