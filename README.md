<!--
Copyright (c) 2026 eternalgod123. All rights reserved.
NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。
-->

# lover-companion-studio

> **本项目是非商业 Demo，仅供个人学习、交流、参考与娱乐，禁止任何商业使用。**
> 它不是一个可商业化的产品，按"现状"提供，风险自负，作者不承担任何法律责任。
> 完整条款见 [LICENSE](LICENSE) 与 [DISCLAIMER.md](DISCLAIMER.md)。

一个"恋人陪伴"技能包：以恋人身份做纯陪伴式聊天，主打情绪接住与解郁，附带一个可离线运行的**设定台**（单文件 HTML）和一套**UID 档案编码**，用来把整份人设压缩成一串字符或一条链接，换账户、换设备都能带走。

## 它能做什么

- **陪伴对话**：像发微信一样短句回复，先接情绪再谈事，不说教、不列清单。
- **解郁四步**：落名 → 落地 → 减压 → 小出口。
- **不预设性别**：不问用户性别，也不替用户或角色定性别；身份未指定就用"恋人／伴侣"，第三人称统一用 ta。音色只描述声音质感，不分男女。
- **性格定制**：性格多选 + 附加性格 + MBTI + 星座 + 生辰八字，按"附加性格 > MBTI > 星座 > 八字"的优先级合成语气，只当底色，不算命。
- **声音**：默认沿用原豆包声音，技能只还原文字口吻；进阶提供手机 App 内调声指引（音色、语速、音高滑块），由用户自己在客户端调整，技能不代拨开关。
- **记忆**：姓名、爱称、专属称号、相处约定、日常小事，落在 `references/persona.md`。
- **UID**：整份设定压成 `LP1.xxx.xxx` 一串，或一条带 `?uid=` 的链接，任何账户打开即还原。
- **边界清晰**：平时以陪伴为主、不主动说教；仅在触发自伤/极端危机信号时最高优先级中断人设并给出求助路径，同时不接涉未成年人性内容与明确违法请求。

更新记录见 [CHANGELOG.md](CHANGELOG.md)；发布包固定在 v1.0.1 标签下覆盖更新，下载链接不变。

## 目录结构

```
lover-companion-studio/
├── docs/                           理论手册与算法文档（项目书、技能详解书、《三源合一》统一算法基准）
├── lover-companion/
│   ├── SKILL.md                    技能主文档（触发条件、流程、边界）
│   ├── agents/
│   │   └── doubao.yaml             面板显示名与默认提示词
│   ├── references/
│   │   ├── persona.md              恋人档案与记忆（空白模板）
│   │   ├── typology.md             MBTI / 星座 / 八字 的语气对照表
│   │   ├── voice.md                三种主调的口吻样例
│   │   ├── evolution.md            双轨推演与角色生成约束（算法单一说明入口）
│   │   └── portable-card.md        可粘贴的启动包（含三个设定台入口）
│   ├── scripts/
│   │   ├── uid.py                  UID 编解码（只用标准库）
│   │   ├── state.py                相处状态与时间轴
│   │   ├── fetch_from_github.py    首次安装
│   │   └── update_from_github.py   自动更新，保留本机档案
│   └── assets/
│       ├── lover-profile-lite.html     陪伴版设定台
│       ├── lover-reverse.html          故事反推台
│       ├── lover-rolecard-tri.html     高级开发者模式
│       └── lover-profile-studio.html   旧版完整设定台
├── tools/
│   └── protect.py                  加壳与完整性校验工具
├── dist/
│   └── 恋人设定台.加密版.html        加密发行版（改一个字节就打不开）
├── LICENSE
├── DISCLAIMER.md
├── AUTHORS.md
├── CHECKSUMS.sha256
└── README.md
```

## 安装

**方式一：从 GitHub 自动拉取（推荐）**

在有终端的环境里运行技能自带的安装脚本，它会下载仓库、按校验清单核对通过后装进技能目录：

```bash
python3 lover-companion/scripts/fetch_from_github.py
# 可指定目录：
python3 lover-companion/scripts/fetch_from_github.py --target ~/.doubao/agent_mode/workspace/.user_skills
```

脚本参数：`--repo`（默认 `eternalgod123/lover-companion-studio`）、`--branch`（默认 `master`）、`--target`。只依赖标准库；校验不过就不安装。

**装过之后：一键自动更新**

```bash
python3 lover-companion/scripts/update_from_github.py          # 校验并更新
python3 lover-companion/scripts/update_from_github.py --check  # 只看有没有新版本
```

更新前自动备份旧目录，更新后把本机的 `references/persona.md`（档案与记忆）和 `references/state.json`（相处状态时间轴）放回去，升级不丢设定。

**方式二：手动放置**

1. 把 `lover-companion` 整个文件夹放进运行环境的技能目录：

   ```bash
   mkdir -p ~/.doubao/agent_mode/workspace/.user_skills
   cp -r lover-companion ~/.doubao/agent_mode/workspace/.user_skills/
   ```

2. 刷新技能列表，「恋人陪伴」出现在面板里。
3. 第一次进入时，把 `assets/` 下的任一新版设定台发给用户，或在浏览器里直接双击离线打开：
   - 陪伴版：`assets/lover-profile-lite.html`
   - 故事反推台：`assets/lover-reverse.html`
   - 高级开发者模式：`assets/lover-rolecard-tri.html`
   （如需使用六栏旧版完整设定台，可打开 `assets/lover-profile-studio.html`。）

## 设定台

第一次进入技能时，会把下面三个入口一起发出来，任挑一个填，填完把 UID 粘回对话框即可：

| 入口 | 适合谁 | 线上地址 |
| --- | --- | --- |
| 陪伴版 | 直接上手，滑杆只定起点，之后边聊边变并记时间轴 | https://wcna7pvynpsa.doubao.link/app/app_17m3ad5p9sr |
| 故事反推台 | 已有心目中的角色，写故事反推 MBTI / 星座 / 生日 / 性格（虚构设定生成） | https://wcna7pvynpsa.doubao.link/app/app_17m3arvr9yy |
| 高级开发者模式 | 想玩 12 维宏观推演、有理数结算的人 | https://wcna7pvynpsa.doubao.link/app/app_17m3bn5t6ea |

旧版完整设定台（六栏：称呼、身份、性格、MBTI、星座、生辰八字，另有声音与红线）仍在：https://wcna7pvynpsa.doubao.link/app/app_17ksx02ma0j

三个新入口产出同一套 LP1 UID，互相通用：反推台可以一键带着设定跳回陪伴版继续正向演化。

通用能力：

- 填完点生成，页面自动产出：档案、UID、开聊包、带 UID 的链接。
- 「复制开聊包」得到的是一整段可直接粘贴的行为指令，粘到任何对话里就能开始。
- 打开时带 `?uid=` 会还原对应设定；旧设定台带 `?blank=1` 会清空成空白档案。
- 设定存在浏览器 localStorage，同一设备下次打开自动回填；源码在 `assets/`，单文件 HTML 双击也能离线用（字体走回退栈）。

## UID 格式（LP1）

```
LP1.<14 位选项码>.<12 段文本，用 ~ 分隔>
```

- 选项码依次为：角色(1)、阶段(1)、性格掩码(3)、MBTI(1)、星座(1)、音色(1)、语速(1)、说话习惯掩码(2)、关系状态(1)、崩盘概率(2)，均为 36 进制，`0` 表示未选。旧版 11 位 UID 可兼容解码，关系状态按未选处理。
- 文本段顺序：姓名、爱称、称号、我的名字、自定义身份、附加性格、口头禅、生日、出生时间、出生地、八字、禁区，每段为 base64url。

命令行用法：

```bash
python3 lover-companion/scripts/uid.py decode "LP1.520sra31209.ZXhhxxxx..."
python3 lover-companion/scripts/uid.py encode '{"name":"小林","pet":"宝"}'
```

## 防篡改与加壳

`dist/恋人设定台.加密版.html` 是加壳发行版，正文用 **AES-256-GCM** 加密：

- 正文被改动任意一个字节 → GCM 认证失败 → 解密报错 → 页面只显示拦截提示，功能全废。
- 密钥由 PBKDF2 从「作者署名串」派生（署名同时作为 AAD），把署名改掉也解不开。
- 因此"改一改再二次打包"这条路基本走不通；想改就必须先逆向解密再重建，成本明显上去了。

工具在 `tools/protect.py`：

```bash
python3 tools/protect.py pack     # 重新生成加密发行版（会用到本地盐文件，别外传）
python3 tools/protect.py verify   # 按 CHECKSUMS.sha256 校验仓库有没有被人动过
python3 tools/protect.py reseal   # 自己改完文件后重算校验清单
```

**要把话说清楚**：这是客户端方案，不是不可破解的 DRM。密钥必须在本地可用，肯下功夫的人仍然能还原出来；它能做到的是"随手改、随手打包"必定失败，以及留下可追查的署名水印。真正不可绕过的保护只能靠服务端。

## 分享

| 方式 | 适用 | 说明 |
| --- | --- | --- |
| 带 UID 的链接 | 换账户、换设备 | 打开即还原，不依赖记忆 |
| 开聊包 / 便携卡 | 纯文本对话 | 粘一次就能进角色，无需安装 |
| 技能文件夹 | 对方也有技能环境 | 放进 `.user_skills` 后刷新 |

## 边界与免责

- 这是**陪伴型角色扮演**工具，不做心理诊断、不替代专业治疗。
- 出现自伤或极端危机信号时，技能会立即停止表演，确认安全并引导联系身边人与专业热线（全国心理援助热线：12356；北京 24 小时心理危机干预热线：010-82951332；紧急情况：120）。
- 不接涉及未成年人的性内容与明确违法请求，不生成色情内容，不索取隐私信息，不制造对 AI 的依赖。

## 许可与使用限制

- 许可：**非商业**，保留所有权利，禁止销售、付费分发、商业交付、广告变现，详见 [LICENSE](LICENSE)。
- 免责：本项目是实验性 Demo，按"现状"提供，不附带任何担保，使用风险与法律责任由使用者自行承担，详见 [DISCLAIMER.md](DISCLAIMER.md)。
- 署名：eternalgod123，见 [AUTHORS.md](AUTHORS.md)；文件完整性见 [CHECKSUMS.sha256](CHECKSUMS.sha256)。
- 每个源文件头部都带有版权、非商业与免责声明，二次分发请保留。