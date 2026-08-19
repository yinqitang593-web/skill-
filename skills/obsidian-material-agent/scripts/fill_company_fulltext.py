# -*- coding: utf-8 -*-
"""Copy full original text of company materials into their 原文 sections."""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SRC = Path(r"C:\Users\admin\Desktop\素材积累\安全类文章观点积累\图链资料")
DEST = Path(r"C:\Users\admin\Desktop\素材积累\自动化素材积累\2\公司物料")

MAP = [
    ("北鸣科技公司-公司介绍.md", "企业相关", "2026-08-06_北鸣科技公司介绍.md"),
    ("北鸣科技公司业务介绍.md", "企业相关", "2026-08-06_北鸣科技业务介绍.md"),
    ("图链—虚拟货币智能研判平台私有化建设方案.md", "产品相关", "2026-08-06_图链私有化建设方案.md"),
    ("图链产品使用说明.md", "产品相关", "2026-08-06_图链产品使用说明.md"),
    ("图链培训.md", "培训相关", "2026-08-06_图链培训课程体系.md"),
    ("图链系统产品手册文案.md", "产品相关", "2026-08-06_图链系统产品手册.md"),
    ("图链系统特点功能介绍.md", "产品相关", "2026-08-06_图链系统功能特点.md"),
]

for src_name, sub, dest_name in MAP:
    src = SRC / src_name
    dest = DEST / sub / dest_name
    if not src.exists():
        print("SRC_MISSING", src)
        continue
    if not dest.exists():
        print("DEST_MISSING", dest)
        continue
    original = src.read_text(encoding="utf-8").strip()
    note = dest.read_text(encoding="utf-8")
    head, marker, _ = note.partition("## 原文")
    if not marker:
        print("MARKER_MISSING", dest)
        continue
    new_note = (
        head.rstrip()
        + "\n\n## 原文\n\n"
        + original
        + "\n\n原文来源文件：`"
        + str(src)
        + "`\n"
    )
    dest.write_text(new_note, encoding="utf-8")
    print("COPIED", dest_name, len(original))
