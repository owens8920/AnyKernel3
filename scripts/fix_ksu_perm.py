#!/usr/bin/env python3
"""修正 KernelSU kernel/supercall/perm.c 里多传的 NULL 参数。

背景：本内核（6.12 GKI + lsm_id 兼容补丁）里 ksu_avc_has_perm_compat() 只接受
5 个参数，而 perm.c 的调用点传了 6 个（多一个 NULL），clang 报：
    error: too many arguments to function call, expected 5, have 6

用法：python3 fix_ksu_perm.py <perm.c 路径>
幂等：已经修过则不会重复改动。
"""
import re
import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: fix_ksu_perm.py <perm.c>")
        return 2
    path = sys.argv[1]
    try:
        src = open(path, encoding="utf-8", errors="surrogateescape").read()
    except OSError as e:
        print(f"[skip] 读不到 {path}: {e}")
        return 0

    pattern = re.compile(
        r"(ksu_avc_has_perm_compat\([^;]*?SECURITY__LOAD_POLICY)\s*,\s*NULL\s*\)",
        re.S,
    )
    new, n = pattern.subn(r"\1)", src)
    if n == 0:
        print("[ok] 没有匹配到 6 参调用（可能已经是 5 参），未改动")
    else:
        open(path, "w", encoding="utf-8", errors="surrogateescape").write(new)
        print(f"[fixed] 去掉 {n} 处多余的 NULL 参数")

    # 打印修改后的调用片段，便于在 CI 日志里核对
    m = re.search(r"ksu_avc_has_perm_compat\([^;]*?\)\s*==\s*0", new, re.S)
    if m:
        snippet = " ".join(m.group(0).split())
        print(f"[after] {snippet[:200]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
