#!/usr/bin/env python3
# Copyright (c) 2026 eternalgod123. All rights reserved.
# NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
# Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。

"""从 GitHub 自动更新恋人陪伴技能，保留本机档案与相处状态。

用法：
    python3 scripts/update_from_github.py            # 校验并更新
    python3 scripts/update_from_github.py --check    # 只看远端有没有新版本，不安装

与 fetch_from_github.py 的区别：更新前备份整个旧目录，更新后把本机的
references/persona.md（恋人档案与记忆）和 references/state.json（相处状态时间轴）
放回去，不会因为升级丢设定。其余文件以仓库为准。
"""

import argparse
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_from_github import REPO, SKILL_DIR, download_zip, verify  # noqa: E402

KEEP = [pathlib.Path("references/persona.md"), pathlib.Path("references/state.json")]
LINKS = [
    ("陪伴版", "https://wcna7pvynpsa.doubao.link/app/app_17m3ad5p9sr"),
    ("故事反推台", "https://wcna7pvynpsa.doubao.link/app/app_17m3arvr9yy"),
    ("高级开发者模式", "https://wcna7pvynpsa.doubao.link/app/app_17m3bn5t6ea"),
]


def local_manifest(dst: pathlib.Path) -> str:
    p = dst / "CHECKSUMS.local"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main() -> None:
    ap = argparse.ArgumentParser(description="自动更新恋人陪伴技能（保留本机档案）")
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--branch", default="master")
    ap.add_argument("--target", default=os.path.expanduser("~/.doubao/agent_mode/workspace/.user_skills"))
    ap.add_argument("--check", action="store_true", help="只检查是否有更新")
    args = ap.parse_args()

    target = pathlib.Path(args.target)
    dst = target / SKILL_DIR
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        zp = download_zip(args.repo, args.branch, d)
        with __import__("zipfile").ZipFile(zp) as zf:
            zf.extractall(d / "src")
        roots = [p for p in (d / "src").iterdir() if p.is_dir()]
        if len(roots) != 1:
            raise SystemExit("压缩包结构异常，找不到技能根目录")
        root = roots[0]
        verify(root)
        remote_manifest = (root / "CHECKSUMS.sha256").read_text(encoding="utf-8")
        src = root / SKILL_DIR

        if args.check:
            if local_manifest(dst) == remote_manifest:
                print("已是最新，无需更新。")
            else:
                print("有新版本（或本机尚未记录版本），运行不带 --check 的命令即可更新。")
            return

        saved = {}
        for rel in KEEP:
            p = dst / rel
            if p.exists():
                saved[rel] = p.read_bytes()
        backup = ""
        if dst.exists():
            bdir = pathlib.Path(tempfile.mkdtemp(prefix="lover-companion-backup-"))
            shutil.copytree(dst, bdir / SKILL_DIR)
            backup = str(bdir / SKILL_DIR)

        target.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        for rel, data in saved.items():
            p = dst / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        (dst / "CHECKSUMS.local").write_text(remote_manifest, encoding="utf-8")

    print(f"已更新：{dst}")
    if backup:
        print(f"旧版本备份：{backup}")
    print("已保留本机档案：" + ("、".join(str(k) for k in saved) if saved else "本机没有档案文件，按全新安装处理"))
    print("三个设定台入口：")
    for name, url in LINKS:
        print(f"  {name}：{url}")
    print("提醒用户刷新技能列表；也可以直接把开聊包粘进对话框，不用装包。")


if __name__ == "__main__":
    main()
