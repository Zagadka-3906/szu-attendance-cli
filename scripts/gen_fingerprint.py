"""用站点自己的 JS 生成一个真·浏览器指纹，落到 fingerprint.txt。

为什么不自己拼字符串：站点在 common-header.js 里用
`createMixHash(UAParser 结果, navigator 信息, canvas hash)` 算指纹，
canvas hash 依赖真实显卡/字体渲染。让浏览器自己算，得到的值字面意义上
「属于一个真实浏览器」，而不是一个随手写的随机串。

  python scripts/gen_fingerprint.py            # 生成（已存在则不动）
  python scripts/gen_fingerprint.py --force    # 重新生成
  python scripts/gen_fingerprint.py --check    # 只看看当前用的是哪个

注意：换指纹 = 服务端眼里的「另一台设备」，下次密码登录很可能重新要验证码，
需要再走一次 scripts/trust_device.py。已经部署好的机器不要随手换。
"""
from __future__ import annotations

import argparse
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwat import auth, cas  # noqa: E402

COOKIE = "MULTIFACTOR_BROWSER_FINGERPRINT"


def from_browser(timeout_s: int = 20) -> str | None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        ctx = browser.new_context(locale="zh-CN", viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.goto(f"{cas.CAS}/login", wait_until="domcontentloaded", timeout=30000)

        fp = None
        for _ in range(timeout_s * 2):
            for c in ctx.cookies():
                if c["name"] == COOKIE and c["value"]:
                    fp = c["value"]
                    break
            if fp:
                break
            page.wait_for_timeout(500)
        browser.close()
        return fp


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="覆盖已有指纹")
    ap.add_argument("--check", action="store_true", help="只打印当前指纹")
    ap.add_argument("--offline", action="store_true", help="不开浏览器，直接用随机串")
    a = ap.parse_args()

    cur = auth.FP_FILE.read_text("utf-8").strip() if auth.FP_FILE.exists() else None
    if a.check:
        print(f"当前指纹: {cur or '（未生成）'}")
        print(f"文件: {auth.FP_FILE.resolve()}")
        return

    if cur and not a.force:
        print(f"[*] 已存在指纹 {cur}，保持不变（要换用 --force）")
        return

    fp = None
    if not a.offline:
        print("[*] 用 Chromium 跑站点自己的指纹 JS …")
        try:
            fp = from_browser()
        except Exception as exc:  # noqa: BLE001
            print(f"[!] 浏览器路径失败：{type(exc).__name__}: {exc}")
    if not fp:
        fp = uuid.uuid4().hex.upper()
        print("[*] 回退到随机串")

    auth.FP_FILE.write_text(fp, "utf-8")
    print(f"[+] 指纹 {fp}（{len(fp)} 位，大写十六进制）→ {auth.FP_FILE.resolve()}")


if __name__ == "__main__":
    main()
