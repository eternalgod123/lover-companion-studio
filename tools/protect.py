#!/usr/bin/env python3
# Copyright (c) 2026 eternalgod123. All rights reserved.
# NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
# Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。

"""设定台加壳工具：把单文件 HTML 加密成「改一个字节就打不开」的发行版。

用法：
  python3 protect.py pack          生成 dist/恋人设定台.加密版.html
  python3 protect.py verify        用 CHECKSUMS.sha256 校验仓库完整性
  python3 protect.py reseal        重算 CHECKSUMS.sha256（作者改完文件后跑）

原理（照实说）：
  - 正文用 AES-256-GCM 加密，任何字节被改动，解密会直接失败（GCM 自带认证）。
  - 密钥由 PBKDF2 从「作者署名串」派生，署名被改掉 → 解不出正文。
  - 这是「提高门槛 + 篡改即失效 + 水印取证」，不是不可破解的 DRM：
    密钥必须在本地客户端可用，懂行的人仍可逆向。但随手改改再打包，跑不起来。
"""

import argparse
import base64
import hashlib
import os
import pathlib
import secrets
import subprocess
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

AUTHOR = "eternalgod123"
VERSION = "1.0.1"
ITER = 200_000
KEY_PREFIX = "lover-companion-studio"

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE / "repo" / "lover-companion-studio"
SRC = HERE / "恋人档案设定台.html"
DIST = HERE / "dist"
SALT_FILE = HERE / ".lc_salt"

LOADER = """<!DOCTYPE html>
<!--
Copyright (c) 2026 eternalgod123. All rights reserved.
NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。
本文件为加密发行版，篡改任意字节都会导致无法解密。
-->
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>恋人档案 · 设定台</title>
<style>
  html,body{margin:0;height:100%;background:#faf5ee;color:#4a3f35;
    font:15px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
  iframe{display:block;width:100%;height:100%;border:0}
  #lc-fail{display:none;max-width:520px;margin:0 auto;padding:18vh 24px;text-align:center}
  #lc-fail.show{display:block}
  #lc-fail h1{font-size:19px;margin:0 0 10px;font-weight:600}
  #lc-fail p{margin:8px 0;font-size:13.5px;color:#7a6a5c}
  #lc-fail code{background:#f0e7db;padding:1px 6px;border-radius:5px;font-size:12px}
</style>
</head>
<body>
<div id="lc-fail">
  <h1>这份文件已经被改动过</h1>
  <p>正文用 AES-GCM 加密并做了完整性认证，任何一个字节的变化都会导致解密失败。</p>
  <p>如果你只是想用设定台，请到原始仓库重新下载：<br><code>github.com/eternalgod123/lover-companion-studio</code></p>
  <p>本项目为非商业 Demo，删除署名或改造后二次分发不符合许可条款。</p>
</div>
<script>
(function () {
  var AUTHOR = "__AUTHOR__";
  var SALT = "__SALT__";
  var IV = "__IV__";
  var BODY = "__BODY__";

  function b64(s) {
    var bin = atob(s), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function fail() {
    var box = document.getElementById('lc-fail');
    if (box) box.className = 'show';
    document.title = '文件已被改动';
  }

  try {
    if (!(window.crypto && window.crypto.subtle)) { fail(); return; }
    var enc = new TextEncoder();
    crypto.subtle.importKey(
      'raw', enc.encode('__KEY_PREFIX__|' + AUTHOR + '|v1'),
      { name: 'PBKDF2' }, false, ['deriveKey']
    ).then(function (km) {
      return crypto.subtle.deriveKey(
        { name: 'PBKDF2', salt: b64(SALT), iterations: __ITER__, hash: 'SHA-256' },
        km, { name: 'AES-GCM', length: 256 }, false, ['decrypt']
      );
    }).then(function (key) {
      return crypto.subtle.decrypt(
        { name: 'AES-GCM', iv: b64(IV), additionalData: enc.encode(AUTHOR) },
        key, b64(BODY)
      );
    }).then(function (pt) {
      var f = document.createElement('iframe');
      f.setAttribute('allow', 'clipboard-write; clipboard-read');
      f.setAttribute('title', '恋人档案设定台');
      f.srcdoc = new TextDecoder().decode(pt);
      document.body.appendChild(f);
    }).catch(fail);
  } catch (e) {
    fail();
  }
})();
</script>
</body>
</html>
"""


def load_salt() -> bytes:
    if SALT_FILE.exists():
        return SALT_FILE.read_bytes()
    salt = secrets.token_bytes(16)
    SALT_FILE.write_bytes(salt)
    print(f"已生成新盐 {SALT_FILE.name}（请自己保管，别提交到仓库）")
    return salt


def derive(salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITER,
    )
    return kdf.derive(f"{KEY_PREFIX}|{AUTHOR}|v1".encode())


def cmd_pack() -> None:
    if not SRC.exists():
        sys.exit(f"找不到源文件：{SRC}")
    plain = SRC.read_bytes()
    if b"NON-COMMERCIAL" not in plain:
        sys.exit("源文件缺少署名与免责头，先补上再打包")

    salt = load_salt()
    iv = secrets.token_bytes(12)
    ct = AESGCM(derive(salt)).encrypt(iv, plain, AUTHOR.encode())

    html = (LOADER
            .replace("__AUTHOR__", AUTHOR)
            .replace("__KEY_PREFIX__", KEY_PREFIX)
            .replace("__SALT__", base64.b64encode(salt).decode())
            .replace("__IV__", base64.b64encode(iv).decode())
            .replace("__BODY__", base64.b64encode(ct).decode())
            .replace("__ITER__", str(ITER)))

    DIST.mkdir(exist_ok=True)
    out = DIST / "恋人设定台.加密版.html"
    out.write_text(html, encoding="utf-8")

    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (DIST / "恋人设定台.加密版.sha256").write_text(f"{digest}  ./恋人设定台.加密版.html\n", encoding="utf-8")
    print(f"已生成 {out.relative_to(HERE)}（{len(html)/1024:.0f} KB）")
    print(f"sha256 {digest}")
    print(f"明文 {len(plain)/1024:.0f} KB · 版本 {VERSION}")


def cmd_verify() -> None:
    manifest = REPO / "CHECKSUMS.sha256"
    if not manifest.exists():
        sys.exit("找不到 CHECKSUMS.sha256")
    bad = []
    total = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, path = line.split("  ", 1)
        p = REPO / (path[2:] if path.startswith("./") else path)
        total += 1
        if not p.exists():
            bad.append(f"缺失  {path}")
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != digest:
            bad.append(f"被改动 {path}")
    if bad:
        print("校验未通过：")
        print("\n".join(bad))
        raise SystemExit(1)
    print(f"校验通过，{total} 个文件与发布时一致")


def cmd_reseal() -> None:
    files = sorted(
        str(p.relative_to(REPO))
        for p in REPO.rglob("*")
        if p.is_file() and p.name != "CHECKSUMS.sha256" and ".git/" not in str(p)
    )
    lines = []
    for f in files:
        digest = subprocess.check_output(["shasum", "-a", "256", f], cwd=REPO).decode().split()[0]
        lines.append(f"{digest}  ./{f}")
    (REPO / "CHECKSUMS.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已重算校验清单，{len(files)} 个文件")


def main() -> None:
    ap = argparse.ArgumentParser(description="设定台加壳工具")
    ap.add_argument("cmd", choices=["pack", "verify", "reseal"])
    args = ap.parse_args()
    {"pack": cmd_pack, "verify": cmd_verify, "reseal": cmd_reseal}[args.cmd]()


if __name__ == "__main__":
    main()