<div align="center">

# zhouxingxing

**专为 iOS 端 Stash 设计的低功耗长稳分流配置：7×24 小时免人工干预自动运行，内置全链路 DNS 加密与国内外 DNS 智能自动选择**

[![Client](https://img.shields.io/badge/Client-Stash-blue?style=flat-square)](https://stash.ws/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](./LICENSE)
[![Rule Providers](https://img.shields.io/badge/Rule%20Providers-38%20(100%25%20.mrs)-orange?style=flat-square)](#六38-项远程规则集与错峰周期)
[![Proxy Groups](https://img.shields.io/badge/Proxy%20Groups-24-purple?style=flat-square)](#五24-个策略组架构说明)

</div>

---

## 一、项目定位与核心特性

`zhouxingxing` 是一个专为 **iOS 端 [Stash](https://stash.ws/)**（同时兼容 macOS / Apple 生态）设计的**低功耗、可长期 7×24 小时免人工干预稳定运行**的开源分流配置模板（**不含任何私人机场节点**）。配置内置全链路 DoH 加密解析与国内外 DNS 自动智能分流机制，在性能、续航功耗与隐私防泄露之间做了深度工程平衡：

- **🚀 8 阶段规则引擎漏斗（100% 二进制 `.mrs` · 零 `classical` 解析 · 仅 `132` 条主规则）**
  - 全部 `38` 项远程规则集 **100% 采用二进制 `.mrs` 格式**（`domain` Radix Trie $O(L)$ + `ipcidr` 有序区间二分查找 $O(\log N)$）。其中 `8` 枚由本仓库 GitHub Actions 每周自动拉取上游并去重编译（`HTTPDNS`、`PCDN`、`遥测`、`Sukka直连`、`AI语音IP`、`AI补充域名`、`国外媒体优先`），彻底消除 YAML/文本 `classical` 解析、macOS 无效 `PROCESS-NAME`（`36` 条）与未门控通配符扫描，显著降低 iOS 50 MB NetworkExtension 内存占用并加速启动加载。
  - 通过 `中国大陆域名`（`cn.mrs`）在中段提前截断 80%+ 国内常见流量，绕开后方 `国际游戏平台`、`3` 条补充 IP 检测域名与 `Sukka直连规则`；`AI语音IP段`（`ai_voice_ip.mrs`，`2,305 B`）位于所有 `.mrs` IP 段与 `GEOIP,CN` 之后，日常流量零触发。
  - 彻底清除热路径上的独立 `DOMAIN-REGEX` 与裸 `DOMAIN-WILDCARD` / `DOMAIN-KEYWORD`，全部受限匹配均置入 `DOMAIN-SUFFIX` / `DOMAIN-KEYWORD` 门控 `AND` 条件中（如 `pull.yximgs.com`、`douyucdn.cn`、`qq.com`、`bilivideo.com`、`grammarly.io`、`turn`），99%+ 日常流量短路跳过。
- **🔒 全天候 DNS / WebRTC / HTTPDNS / PCDN / DoT 旁路防泄露**
  - 启用 `Fake-IP` + `follow-rule: true`，内置 `dns.alidns.com`、`doh.pub` 与 `dns.pub` 静态 `hosts` 引导，杜绝加密 DNS 初始化死锁。
  - 精细划分 `default-nameserver`、`proxy-server-nameserver`、海外 `nameserver` 与 `42` 条 `nameserver-policy`，配合 `63` 项 `fake-ip-filter`（含 `国内银行金融`、`gov.cn`、`12306.cn` 等）跳过局域网、APNs 推送、iOS 时间同步 (`time-ios.apple.com`)、Apple OTA (`mesu`/`sw*`)、运营商 VoWiFi (`3gppnetwork.org`)、主流银行政务券商、NAS 与主机联机域名。
  - Stage 3 集成融合去重版 `HTTPDNS拦截`（MetaCubeX + VirgilClyne `58` 域名 `.mrs`）+ `HTTPDNS拦截IP`（`28` CIDR 合并 `.mrs` + `no-resolve`）、`PCDN拦截`（`39` 域 `.mrs` + 4 条后缀门控通配符）与后台遥测 `遥测丢弃`（`30` 域 `.mrs` + `grammarly.io` 门控通配符 `REJECT-DROP,no-track`）；Stage 4 除全套 WebRTC 防泄露外同步合并阻断非局域网第三方 DoT/DoQ 旁路（`853` 端口），并在 Stage 2 先按端口 `3478/3479` 前置短路再精准豁免 Apple `17.0.0.0/8` 官方 FaceTime / Game Center STUN。
  - `QUIC`（`UDP/443`）规则将 `NETWORK == UDP` 放在首条件，90%+ TCP 连接在 ~2ns 内短路跳过，且自动豁免国内域名与国内 IP。
- **🔋 38 项远程规则错峰更新（16 小时 ~ 14 天）+ `3000ms` 快速容灾**
  - 全部 `38` 个 `rule-providers` 的 `interval` 从 `57600s`（16 小时）到 `1209600s`（14 天）按步长错峰分布，**任意两项更新间隔至少相差 `28800s`（8 小时）**，避免移动端并发拉取超时或电量突耗；`7` 个自动选优/容灾组均配置 `timeout: 3000` + `lazy: true`，加速启动重载与死节点淘汰。
- **🎯 防跳 IP 锁区、隐私安全与自动/手动双轨选路**
  - 仓库母本保持 `proxies: []` 纯净结构；全部地区节点组均开启 `include-all-proxies: true` 与 `include-all-providers: true`，并内置公告/无效条目正则过滤；五大常用地区自动选优组（`url-test`，`1800s` 静默懒加载、`150ms` 防抖锁 IP 容差）额外自动排除 `>=1.5x` 高倍率及标注 `不支持AI` / `广播` 的节点。
  - 顶层 `🚀 默认代理` 默认指向 `🛡️ 自动容灾`（`150ms` 容差防频繁断流）；专供 AI / TikTok 的 `🔒 非港容灾`（`type: fallback`）采用 **`🇸🇬 新加坡 → 🇯🇵 日本 → 🇺🇸 美国 → 🇹🇼 台湾`** 顺位，正常时死守出口不跳 IP 防风控，整区故障才自动顺延，并配合 `AI补充域名` 统一 `challenges.cloudflare.com` / `arkoselabs.com` 登录人机验证出口，规避 `unknown_country` 与双出口分裂。

---

## 二、分流漏斗工作流

```mermaid
flowchart TD
    Req["客户端连接 / DNS 请求"] --> Stage1["1. DNS 通道分流 & 2. 局域网 / NTP / AI 语音例外"]
    Stage1 -->|局域网 / 国内 DoH / NTP| Direct1["🎯 全球直连"]
    Stage1 -->|未命中| Stage3["3. iCloud 降级 / 去广告(.mrs) / HTTPDNS / PCDN / 遥测丢弃"]
    Stage3 -->|广告 / 旁路 / 遥测| Reject1["🚫 广告拦截 / REJECT-DROP"]
    Stage3 -->|正常流量| Stage4["4. WebRTC 防泄露 & 853 DoT 阻断 (已豁免 Apple FaceTime)"]
    Stage4 -->|STUN / WebRTC / DoT| Drop1["REJECT-DROP (no-track)"]
    Stage4 -->|正常流量| Stage5["5. 系统探活 / 推送与同步 / VoWiFi / 国内 CDN & QUIC 阻断"]
    Stage5 -->|海外 UDP:443| RejectQ["QUIC REJECT (豁免国内域名/IP)"]
    Stage5 -->|TCP 或 已放行| Stage6["6. 高频海外核心服务 (O(L) .mrs + 独有 AI/Gemini 补充 + 流媒体)"]
    Stage6 -->|命中海外业务| Proxy["对应业务策略组"]
    Stage6 -->|未命中| Stage7CN["7a. 中国大陆域名 (cn.mrs O(L) 提前截断)"]
    Stage7CN -->|国内流量| Direct2["🎯 全球直连"]
    Stage7CN -->|剩余流量| Stage7Tail["7b. 国际游戏 -> 微软服务 -> IP 检测 -> Sukka直连规则"]
    Stage7Tail -->|命中| TailPol["🎮 游戏 / 🚀 默认代理 / 🎯 直连"]
    Stage7Tail -->|未命中| Stage8["8. 兜底: 国外流媒体 -> .mrs IP段 -> GEOIP,CN -> AI语音IP段 -> MATCH"]
    Stage8 --> Final["🐟 漏网之鱼"]
```

---

## 三、仓库目录结构

```text
zhouxingxing/
├── zhouxingxing.yaml                  # Stash 主配置母本（含 #SUBSCRIBED 首行与逐段独立前置注释）
├── mrs/                               # 8 个去重编译的二进制 .mrs 规则集（HTTPDNS/PCDN/遥测/Sukka直连/AI语音IP/AI补充域名/国外媒体优先，100% .mrs）
├── icons/                             # 24 个统一 256×256 纯矢量 iOS 连续圆角策略组图标（UI 解码内存仅 6 MB，按 commit SHA 固化防旧缓存）
├── scripts/build_mrs_rulesets.py      # 上游非 .mrs 规则集去重编译与残留规则检测脚本
├── .github/workflows/update-mrs.yml   # GitHub Actions 每周定时同步并重编 mrs/*.mrs（免人工维护）
├── README.md                          # 项目说明文档、使用指南、策略组与规则集清单
├── CHANGELOG.md                       # 配置与架构演进变更记录
├── LICENSE                            # MIT 开源许可证
└── .gitignore                         # 本地私有配置与缓存目录忽略规则
```

---

## 四、快速上手（如何导入个人机场）

订阅 Raw 主链接（纯母本，不含任何私有节点）：

```text
https://raw.githubusercontent.com/lei-hesheng/zhouxingxing/main/zhouxingxing.yaml
```

> [!WARNING]
> **切勿将带有你个人订阅 Token 的链接提交到任何公开 GitHub 仓库或 Gist！** 请仅在本地客户端（Stash 覆写 / 本地配置副本）中填入机场信息。

### 方式一：远程订阅 + `.stoverride` 覆写注入机场（推荐）

由于 [zhouxingxing.yaml](./zhouxingxing.yaml) 第 1 行带有 `#SUBSCRIBED` 托管标记，直接在 Stash 中远程更新配置会覆盖本地对主配置文件的手动修改。因此**最稳妥的方式是通过「覆写（Override）」单独注入你的机场订阅**，这样每次上游配置更新时，你的节点都不会被抹掉：

1. 在 Stash 中通过链接导入本配置（**配置文件 -> 从 URL 下载**）：
   `https://raw.githubusercontent.com/lei-hesheng/zhouxingxing/main/zhouxingxing.yaml`
2. 在 Stash **覆写（Override）** 页面新建一个 `.stoverride` 文件，粘贴以下内容并替换订阅链接，最后启用该覆写即可：

```yaml
name: 个人机场节点注入
desc: 为 zhouxingxing 模板注入机场 proxy-providers，独立于远程主配置同步

proxy-providers:
  airport:
    url: "https://这里替换为你自己的机场订阅链接"
    interval: 43200
    benchmark-url: http://www.gstatic.com/generate_204
    benchmark-timeout: 5
    headers:
      User-Agent: Stash
```

> 所有地区组与筛选组已开启 `include-all-providers: true`，启用上述覆写并更新策略组后，机场节点会自动归类到对应地区与全量组中，无需手动修改策略组列表。

### 方式二：本地修改直接启用内置模板

若不打算跟随远程 `#SUBSCRIBED` 自动更新，可下载 [zhouxingxing.yaml](./zhouxingxing.yaml) 至本地（或从 iCloud 导入），找到第 5 节 `proxies: []`，删掉或保留空列表后取消下方 `# proxy-providers:` 区块注释，填入你的机场订阅 URL 即可。

---

## 五、24 个策略组架构说明

配置中策略组按日常使用频率排序，顶层总控与自动容灾置顶，高频业务组与五大地区组居中，底层容灾与兜底置后：

| 策略组 | 类型 | 测速 / 筛选机制 | 说明与默认倾向 |
| :--- | :--- | :--- | :--- |
| `🚀 默认代理` | `select` | 手选总控（默认 `🛡️ 自动容灾`） | 控制常规代理、常见海外站点、DNS 出口与 IP 检测；切到某地区、`🔒 非港容灾` 或 `📡 全部节点` 可一键全局锁定不跑偏 |
| `🛡️ 自动容灾` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 聚合 5 大常用地区组，24 小时自动保持低抖动高可用切换 |
| `🔒 非港容灾` | `fallback` | `interval: 1800s` · `timeout: 3000ms` · `lazy: true`（新→日→美→台） | 防风控跨区故障顺延组，配合地区组 150ms 容差尽量锁死出口 IP；已作为 AI/TikTok 首选并接入全部业务组与总控 |
| `🤖 AI服务` | `select` | 手选（默认 `🔒 非港容灾`，可选各非港地区与单节点） | 覆盖 OpenAI/ChatGPT、Claude、Gemini、Perplexity、Grok、Runway 及登录人机验证（默认新→日→美→台顺延，绝不切港） |
| `💬 即时通讯` | `select` | 手选（默认 `🚀 默认代理`，可选非港容灾/地区/单节点） | Telegram（含 IP 段）、Discord、WhatsApp 等海外通讯工具 |
| `🔍 谷歌服务` | `select` | 手选（默认 `🚀 默认代理`，可独选各组与单节点） | Google Search、Google Play、Firebase、`services.googleapis.cn` 与 Google IP 段 |
| `▶️ YouTube` | `select` | 手选（默认 `🚀 默认代理`，可独选各组与单节点） | YouTube 主站、音频、CDN 与相关媒体播放 |
| `📸 社交媒体` | `select` | 手选（默认 `🚀 默认代理`，可选非港容灾/地区/单节点） | X (Twitter)、Instagram、Facebook、Reddit、Threads 等 |
| `🎵 TikTok` | `select` | 手选（默认 `🔒 非港容灾`，可选各非港地区与单节点） | TikTok 专用分流组（自动故障顺延且绝不切港） |
| `🐱 GitHub` | `select` | 手选（默认 `🚀 默认代理`，可选非港容灾/地区/单节点） | GitHub 主站、Raw、Releases 与 GitHub API |
| `🐟 漏网之鱼` | `select` | 手选（默认代理 / 直连 / 容灾 / 非港容灾 / 地区 / 全部） | 未被前置规则、CN 域名及 CN GeoIP 匹配的最终兜底流量 |
| `🇭🇰 香港节点` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 自动选优香港节点，150ms 防抖锁 IP，屏蔽公告、`不支持AI`/`广播` 及 `>=1.5x` 高倍率节点 |
| `🇸🇬 新加坡节点` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 自动选优新加坡/狮城节点，150ms 防抖锁 IP，屏蔽公告、`不支持AI`/`广播` 及 `>=1.5x` 高倍率节点 |
| `🇯🇵 日本节点` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 自动选优日本节点，150ms 防抖锁 IP，屏蔽公告、`不支持AI`/`广播` 及 `>=1.5x` 高倍率节点 |
| `🇹🇼 台湾节点` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 自动选优台湾/台北/新北节点，150ms 防抖锁 IP，屏蔽公告、`不支持AI`/`广播` 及 `>=1.5x` 高倍率节点 |
| `🇺🇸 美国节点` | `url-test` | `interval: 1800s` · `timeout: 3000ms` · `tolerance: 150ms` · `lazy: true` | 自动选优美国节点，150ms 防抖锁 IP，屏蔽公告、`不支持AI`/`广播` 及 `>=1.5x` 高倍率节点 |
| `📺 国外媒体` | `select` | 手选（默认 `🚀 默认代理`，可独选各组与单节点） | 整合 Netflix、Disney+、HBO/Max、Prime Video、Spotify、Hulu、巴哈姆特（需看动画疯时可在组内切换 `🇹🇼 台湾节点`）、Apple TV+ 等 |
| `🍎 苹果服务` | `select` | 手选（默认直连，支持切换总控/容灾/地区/单节点） | Apple 国际与商店非 CDN 核心域名（`苹果国内CDN` 已先行直连；`push.apple.com` 已跳过 Fake-IP） |
| `🎮 游戏平台` | `select` | 手选（默认直连，支持切换总控/容灾/地区/单节点） | Steam / Epic / Xbox / PlayStation 等海外游戏商店与联机（已先行跳过 CN 游戏域名） |
| `🏎️ 测速工具` | `select` | 手选（默认 `🚀 默认代理`，支持直连与单节点） | Speedtest、Fast.com、Cloudflare Speedtest 等 |
| `🌍 其它节点` | `select` | 全量节点减去 5 大地区与信息节点 | 汇总英国、德国、韩国、马来西亚等其余地区备用单节点（已接入各业务组） |
| `📡 全部节点` | `select` | 仅屏蔽公告，保留全量（含高倍率）单节点 | 用于各业务或 `🚀 默认代理` 直接锁定任意一颗具体单节点 |
| `🚫 广告拦截` | `select` | `REJECT` / `DIRECT` | 拦截 `秋风去广告` 与 `全局广告规则`，支持一键临时切直连 |
| `🎯 全球直连` | `select` | `DIRECT` | 所有国内、局域网、CDN、微软及 BT 流量最终出口 |

---

## 六、38 项远程规则集与错峰周期

所有规则集最小更新时间差为 **`28800s`（8 小时）**，分布区间为 **16 小时 ~ 14 天**（**全部 `38` 项均为 `.mrs` 二进制格式，0 项 `classical` 规则集**）：

| 规则集名称 | 上游来源 | 格式 / 行为 | 更新周期 | 主要用途 |
| :--- | :--- | :--- | :--- | :--- |
| `AI补充域名` | Sukka `ai.txt` + 本仓库（编译 `.mrs`） | `domain` / `mrs` | `57600s` (16 小时) | `22` 条 AI 补充与登录人机验证域（`challenges.cloudflare.com` / `arkoselabs.com` / Runway / Gemini 端点，自动同步上游） |
| `秋风去广告` | AWAvenue | `domain` / `mrs` | `86400s` (1 天) | 拦截国内常用 App 开屏广告与内置广告 SDK |
| `全局广告规则` | MetaCubeX | `domain` / `mrs` | `129600s` (1.5 天) | 全球通用广告与追踪域名拦截 |
| `AI语音IP段` | Sukka（去重编译 `.mrs`） | `ipcidr` / `mrs` | `172800s` (2 天) | ChatGPT Voice 等 `853` 个实时语音底层 UDP CIDR（由 `31.3 KB` 压至 `2.3 KB`，阶段 8 末位执行） |
| `HTTPDNS拦截` | MetaCubeX + VirgilClyne（合并 `.mrs`） | `domain` / `mrs` | `201600s` (2.3 天) | 合并两家 `58` 个 HTTPDNS 域名，阻止 App 绕过 Fake-IP 与广告分流 |
| `AI国际域名` | MetaCubeX | `domain` / `mrs` | `230400s` (2.7 天) | 国际主流生成式 AI 域名 |
| `Sukka直连规则` | Sukka（精简编译 `.mrs`） | `domain` / `mrs` | `259200s` (3 天) | 剔除 `36` 条 macOS 进程与 `38` 条重复域后的 `135` 条补充直连域（阶段 7 执行） |
| `苹果国内CDN` | MetaCubeX (`apple-cn`) | `domain` / `mrs` | `288000s` (3.3 天) | Apple 国内分发节点高速直连（二进制 `.mrs` 自动同步） |
| `PCDN拦截` | Sukka（去重编译 `.mrs`） | `domain` / `mrs` | `316800s` (3.7 天) | `39` 条 PCDN 域名二进制拦截（其余通配/关键词由阶段 3 后缀门控规则承接） |
| `常见代理域名` | MetaCubeX (`gfw`) | `domain` / `mrs` | `345600s` (4 天) | 常见受限海外域名（位于 `中国大陆域名` 之前保底代理） |
| `中国大陆域名` | MetaCubeX (`cn`) | `domain` / `mrs` | `374400s` (4.3 天) | 核心国内域名集（中段提前截断 80%+ 流量） |
| `中国大陆IP段` | MetaCubeX (`geoip/cn`) | `ipcidr` / `mrs` | `403200s` (4.7 天) | 国内 IP 段兜底直连与 QUIC 豁免（全 `no-resolve`） |
| `海外即时通讯` | MetaCubeX | `domain` / `mrs` | `432000s` (5 天) | Telegram、Discord、Slack、WhatsApp 等域名 |
| `海外社交媒体` | MetaCubeX | `domain` / `mrs` | `460800s` (5.3 天) | X、Instagram、Facebook、Reddit 等非国内社交域 |
| `GitHub服务` | MetaCubeX | `domain` / `mrs` | `489600s` (5.7 天) | GitHub 相关域名 |
| `YouTube服务` | MetaCubeX | `domain` / `mrs` | `518400s` (6 天) | YouTube 相关域名 |
| `TikTok服务` | MetaCubeX | `domain` / `mrs` | `547200s` (6.3 天) | TikTok 相关域名 |
| `谷歌服务域名` | MetaCubeX | `domain` / `mrs` | `576000s` (6.7 天) | Google 主站与服务域名 |
| `国外流媒体合集` | MetaCubeX | `domain` / `mrs` | `604800s` (7 天) | 全球娱乐/视频流媒体兜底集合 |
| `国际游戏平台` | MetaCubeX | `domain` / `mrs` | `633600s` (7.3 天) | 游戏发行商与国际联机服务域名 |
| `国内游戏平台` | MetaCubeX | `domain` / `mrs` | `662400s` (7.7 天) | 国服游戏与国内厂商域名 |
| `游戏下载CDN` | MetaCubeX | `domain` / `mrs` | `691200s` (8 天) | Steam / Epic / 暴雪等游戏大容量分流下载 CDN 直连 |
| `苹果服务域名` | MetaCubeX | `domain` / `mrs` | `720000s` (8.3 天) | Apple 非 CDN 核心服务域名 |
| `微软服务域名` | MetaCubeX | `domain` / `mrs` | `748800s` (8.7 天) | Microsoft 常规域直连（`www.bing.com` 与 `copilot` 已先行特例分流） |
| `微软中国服务` | MetaCubeX | `domain` / `mrs` | `777600s` (9 天) | 微软国内区专属服务域名 |
| `IP归属地检测` | MetaCubeX | `domain` / `mrs` | `806400s` (9.3 天) | 常见 IP 与 ASN 查询类站点 |
| `网速测试服务` | MetaCubeX | `domain` / `mrs` | `835200s` (9.7 天) | 国际测速平台与测速节点域名 |
| `谷歌服务IP段` | MetaCubeX (`geoip/google`) | `ipcidr` / `mrs` | `864000s` (10 天) | Google 无域名直连 IP 兜底 |
| `TelegramIP段` | MetaCubeX (`geoip/telegram`) | `ipcidr` / `mrs` | `892800s` (10.3 天) | Telegram MTProto 直连 IP 段兜底 |
| `遥测丢弃` | Sukka（编译 `.mrs`） | `domain` / `mrs` | `921600s` (10.7 天) | 静默丢弃 `30` 个后台打点遥测域（`REJECT-DROP,no-track`），防重试风暴耗电 |
| `苹果智能AI` | MetaCubeX | `domain` / `mrs` | `950400s` (11 天) | Apple Intelligence 相关 AI 服务域名 |
| `HTTPDNS拦截IP` | VirgilClyne（编译 `.mrs`） | `ipcidr` / `mrs` | `979200s` (11.3 天) | `28` 条 HTTPDNS 直连 IPv4/IPv6 CIDR 二分拦截（`188 B`，带 `no-resolve`） |
| `AppleTV流媒体` | MetaCubeX | `domain` / `mrs` | `1008000s` (11.7 天) | Apple TV+ 流媒体相关域名 |
| `国内银行金融` | MetaCubeX (`category-bank-cn`) | `domain` / `mrs` | `1036800s` (12 天) | `140` 家国内主流银行/银联/支付域名直连并跳过 Fake-IP，防金融 App 检测 |
| `BT下载Tracker` | MetaCubeX | `domain` / `mrs` | `1065600s` (12.3 天) | 公共 BT Tracker 列表直连（避免 P2P 耗尽机场流量） |
| `国外媒体优先` | MetaCubeX（7 合 1 编译 `.mrs`） | `domain` / `mrs` | `1094400s` (12.7 天) | 自动合并同步 Netflix / Disney+ / HBO / Hulu / Prime Video / Spotify / 巴哈姆特域名（阶段 6 优先分流） |
| `NTP授时服务` | MetaCubeX | `domain` / `mrs` | `1123200s` (13 天) | 系统时钟同步服务器直连 |
| `局域网与私有域` | MetaCubeX | `domain` / `mrs` | `1209600s` (14 天) | 内网及私有域名快速放行 |

---

## 七、常见问题排查（FAQ）

1. **为什么更新订阅后，Stash 里策略组的图标还是旧的？**
   Stash 对同名图片 URL 有较强本地缓存；本仓库已将策略组 `icon` 地址绑定至固定 GitHub Commit Hash（如 `.../1c8ae0d2.../icons/...`）。如仍显示旧图，可在 Stash 设置中清理资源缓存并重新拉取配置文件。
2. **如何手动锁定指定单节点，或避免自动选到高倍率/不解锁节点？**
   - **自动模式**：五个地区自动组（`url-test`，`interval: 1800s`、`timeout: 3000ms`、`tolerance: 150ms`）已自动排除 `>=1.5x` 高倍率及标注 `不支持AI`/`广播` 的节点；`🛡️ 自动容灾` 同样采用 `150ms` 容差与 `30 分钟`周期防止频繁跳 IP。
   - **手动全球切换**：在顶层 `🚀 默认代理` 直接选择目标地区，或选 `📡 全部节点` 并在 `📡 全部节点` 中锁定某颗单节点（包括高倍率节点），常规出海、DNS 与 IP 检测站会同步生效。
   - **单独为某个业务指定**：进入 `🤖 AI服务`、`▶️ YouTube`、`💬 即时通讯` 等任意业务组，均可单独切地区、选 `🌍 其它节点` 或切入 `📡 全部节点`。切组后若浏览同一已打开网页，建议断开旧连接或稍等重开以免浏览器复用旧长连接。
3. **为什么 `dns.nameserver-policy` 里没有列所有海外域名，海外域名会不会 DNS 泄露？**
   不会。配置开启了 `enhanced-mode: fake-ip` 与 `follow-rule: true`，且默认 `nameserver` 为双异构海外 DoH（`1.1.1.1` / `8.8.8.8`）：所有未命中 `fake-ip-filter` 的海外域名会直接返回 Fake-IP，并将**域名本身交由实际命中的出口节点远端解析**（真正“DNS 跟着节点走”）；同时 Stage 1 已拦截国内公共 DNS（`114`/`223`/`119` 等）`53` 端口明文旁路，Stage 3/4 拦截 HTTPDNS 与 `853` DoT/DoQ，防止 App 绕过 Stash 偷跑本地解析。
4. **打开国内网银、群晖 QuickConnect 或 ToDesk 会受 Fake-IP 影响吗？**
   `fake-ip-filter` 与 `nameserver-policy`、`rules` 已同步加入微信/支付宝/银联、三大运营商认证、115、ToDesk、Synology、UGREEN 等常见非 `.cn` 国内域名，直接返回真实 IP 并直连放行。
5. **为什么「巴哈姆特动画疯」走 `📺 国外媒体` 而不直接写死 `🇹🇼 台湾节点`？**
   巴哈姆特已与其他主流流媒体合并编译为远程自动更新的 `国外媒体优先`（`mrs/media_extra.mrs`）并统一走 `📺 国外媒体`，以保持你在 `📺 国外媒体` 内统一手动选节点及故障兜底的能力。平时观看动画疯只需在 `📺 国外媒体` 中点选 `🇹🇼 台湾节点`。

---

## 八、上游致谢与开源协议

本配置模板的规则体系、矢量图标资产与工程参考得益于以下优秀的开源项目与维护者，特此致谢：

### 1. 规则与分流数据上游（38 项 `.mrs` `rule-providers`）
- **[MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)** — 提供 `30` 项官方直连 `.mrs` 规则集、`httpdns.list`（与 VirgilClyne 合并为 `mrs/httpdns.mrs`）及 `7` 份流媒体列表（合并编译为 `mrs/media_extra.mrs`）
- **[Sukka Ruleset (`ruleset.skk.moe`)](https://ruleset.skk.moe/)** / **[SukkaW/Surge](https://github.com/SukkaW/Surge)** — 提供 `PCDN拦截`（`reject-no-drop`）、`遥测丢弃`（`reject-drop`）、`Sukka直连规则`、`AI语音IP段` 与 `ai.txt`（自动去重同步至 `mrs/ai_extra.mrs`）
- **[VirgilClyne/GetSomeFries](https://github.com/VirgilClyne/GetSomeFries)** — 提供 `HTTPDNS拦截`（`HTTPDNS.Block.yaml`），阻断常见 App 绕过 DNS 直连解析的行为
- **[TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)** — 提供高精准度「秋风去广告」`.mrs` 规则，专注拦截国内常用 App 开屏广告与内置追踪 SDK

### 2. 策略组图标矢量资产上游（24 枚 `256×256` 图标）
- **[simple-icons/simple-icons](https://github.com/simple-icons/simple-icons)** — 提供 Apple、OpenAI、YouTube、Instagram、TikTok、GitHub、Telegram、Steam、Speedtest 品牌标准矢量轮廓
- **[devicons/devicon](https://github.com/devicons/devicon)** — 提供四色标准 Google `G` 矢量图形路径
- **[lipis/flag-icons](https://github.com/lipis/flag-icons)** — 提供香港紫荆花、新加坡新月五星等标准地区矢量元素
- **[twbs/icons (Bootstrap Icons)](https://github.com/twbs/icons)** — 提供 `rocket-takeoff-fill`（`🚀 默认代理`）与 `shield-fill-check`（`🔒 非港容灾`）图标矢量
- **[twitter/twemoji](https://github.com/twitter/twemoji)**（社区后续维护：[jdecked/twemoji](https://github.com/jdecked/twemoji)）— 提供世界大洲地球矢量轮廓（基于 CC-BY 4.0 协议）

### 3. 客户端生态与图标构建工具
- **[Stash](https://stash.ws/)**（[官方文档](https://stash.wiki/)）— 提供 Apple 生态 `.mrs` 高效引擎、Fake-IP 分流及策略组运行支撑
- **[RazrFalcon/resvg](https://github.com/RazrFalcon/resvg)**（`resvg-py`）、**[python-pillow/Pillow](https://github.com/python-pillow/Pillow)** 与 **[numpy/numpy](https://github.com/numpy/numpy)** — 支撑本项目从纯矢量 SVG 直接渲染全套 `256×256` Retina 连续圆角图标资源

### 免责声明

1. 本项目仅包含 Stash 规则编排模板、DNS 架构示例与策略组图标资源，**不提供任何节点、代理服务器或订阅服务**。
2. 本项目内容仅供个人网络技术研究与规则工程学习交流使用，请严格遵守所在国家与地区的法律法规，切勿用于任何违法用途；因违规使用引发的任何后果由使用者自行承担。

### License

本项目基于 [MIT License](./LICENSE) 开源。
