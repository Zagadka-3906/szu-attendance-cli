"""提交信息必须用中文。由 .githooks/commit-msg（shell 包装）调用。

    python .githooks/commit_msg.py <提交信息文件>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

CONVENTION = """
提交信息必须是中文，格式：

    <类型>(<范围>): <中文说明>

    <可选正文，中文>

    类型：feat 修复 重构 文档 测试 构建 杂务
    例：修复(指纹): 对齐站点的大写十六进制格式

英文提交信息会被拒绝。详见 AGENTS.md。
""".strip()


def has_chinese(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: commit_msg.py <提交信息文件>", file=sys.stderr)
        return 1

    msg = Path(sys.argv[1]).read_text("utf-8", errors="replace")
    first = next((ln.strip() for ln in msg.splitlines()
                  if ln.strip() and not ln.strip().startswith("#")), "")

    if not first:
        print("提交信息为空", file=sys.stderr)
        return 1

    # 合并、回滚、fixup 等自动生成的信息放行
    if first.startswith(("Merge ", "Revert ", "fixup!", "squash!")):
        return 0

    if not has_chinese(first):
        print(CONVENTION, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
