#!/usr/bin/env python3
# Copyright (c) 2026 eternalgod123. All rights reserved.
# NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
# Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。

"""从 GitHub 拉取恋人陪伴技能包，校验后安装到本地 .user_skills。

用法：
    python3 fetch_from_github.py                      # 默认仓库 + 默认目录
    python3 fetch_from_github.py --target ~/.doubao/agent_mode/workspace/.user_skills
    python3 fetch_from_github.py --repo eternalgod123/lover-companion-studio --branch master

只依赖标准库。下载后按 CHECKSUMS.sha256 校验，文件对不上就不安装。
"""

import argparse
import hashlib
import os
import pathlib
import shutil
import sys
import tempfile
import urllib.request
import zipfile

REPO = "eternalgod123/lover-companion-studio"
BRANCH = "master"
SKILL_DIR = "lover-companion"
STUDIO_URL = "https://wcna7pvynpsa.doubao.link/app/app_17ksx02ma0j"


def download_zip(repo: str, branch: str, tmp: pathlib.Path) -> pathlib.Path:
    urls = [
        f"https://codeload.github.com/{repo}/zip/refs/heads/{branch}",
        f"https://github.com/{repo}/archive/refs/heads/{branch}.zip",
    ]
    last = None
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "lover-companion-installer"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            if data[:2] == b"PK":
                out = tmp / "bundle.zip"
                out.write_bytes(data)
                return out
            last = f"返回不是 zip（{len(data)} 字节）"
        except Exception as exc:  # noqa: BLE001
            last = str(exc)
    raise SystemExit(f"下载失败：{last}")


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(root: pathlib.Path) -> None:
    manifest = root / "CHECKSUMS.sha256"
    if not manifest.exists():
        raise SystemExit("压缩包里没有 CHECKSUMS.sha256，拒绝安装")
    bad = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        rel = rel[2:] if rel.startswith("./") else rel
        p = root / rel
        if not p.exists():
            bad.append(f"缺失 {rel}")
            continue
        if sha256_file(p) != digest:
            bad.append(f"被改动 {rel}")
    if bad:
        raise SystemExit("校验未通过：\n" + "\n".join(bad))


def install(zip_path: pathlib.Path, target: pathlib.Path) -> pathlib.Path:
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(d)
        roots = [p for p in d.iterdir() if p.is_dir()]
        if len(roots) != 1:
            raise SystemExit("压缩包结构异常，找不到技能根目录")
        root = roots[0]
        verify(root)
        src = root / SKILL_DIR
        if not src.exists():
            raise SystemExit(f"压缩包里没有 {SKILL_DIR}/")
        target.mkdir(parents=True, exist_ok=True)
        dst = target / SKILL_DIR
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    return dst


def main() -> None:
    ap = argparse.ArgumentParser(description="从 GitHub 安装恋人陪伴技能")
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--branch", default=BRANCH)
    ap.add_argument("--target", default=os.path.expanduser("~/.doubao/agent_mode/workspace/.user_skills"))
    args = ap.parse_args()

    target = pathlib.Path(args.target)
    with tempfile.TemporaryDirectory() as d:
        zp = download_zip(args.repo, args.branch, pathlib.Path(d))
        dst = install(zp, target)

    print(f"已安装到：{dst}")
    print("下一步：把 references/portable-card.md 里的三入口选择包发给用户，等ta填完粘回 UID。")
    for name, url in [
        ("陪伴版", "https://wcna7pvynpsa.doubao.link/app/app_17m3ad5p9sr"),
        ("故事反推台", "https://wcna7pvynpsa.doubao.link/app/app_17m3arvr9yy"),
        ("高级开发者模式", "https://wcna7pvynpsa.doubao.link/app/app_17m3bn5t6ea"),
    ]:
        print(f"  {name}：{url}")
    print("装完提醒用户刷新技能列表；不要替用户预设称呼、身份或性格。")


if __name__ == "__main__":
    main()