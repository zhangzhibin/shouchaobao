#!/usr/bin/env python3
"""仓库根目录快捷入口：委托执行 Skill 内置的通用 KT 板印刷 JPG 导出脚本。"""

from pathlib import Path
import runpy


TARGET = (
    Path(__file__).resolve().parent.parent
    / ".agents"
    / "skills"
    / "shouchaobao-poster"
    / "scripts"
    / "export_kt.py"
)

if __name__ == "__main__":
    runpy.run_path(str(TARGET), run_name="__main__")
