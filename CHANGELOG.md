# Changelog

本项目重要架构与配置演进记录（依据 GitHub 提交历史整理）。

## [开启 IPv6 双栈接管同步加密防泄露] - 2027-01-02

### Changed
- **开启 `ipv6: true` 与 `dns.ipv6: true` 双栈同步加密**：由 Stash 接管系统 IPv6 路由与 AAAA 解析，防止移动/Wi-Fi 原生 IPv6（如 `2409:...`）绕过虚拟网卡直连导致 DNS 泄露。
- **补充 `surfsharkdns.com` 检测域分流**：在 `nameserver-policy` 与 Stage 7 补充 `surfsharkdns.com` 走海外 DoH 与 `🚀 默认代理`。

## [迁移 `.mrs` 编译产物至 GitHub Release（零 Git 历史膨胀）] - 2027-01-02

### Changed & Removed
- **每日 `.mrs` 编译产物改由 GitHub Release (`mrs-latest`) 托管**：`update-mrs.yml` 每日凌晨 `01:23` 编译完 `9` 枚 `.mrs` 后直接覆盖上传至固定 Release 标签 `mrs-latest`，不再向 `main` 分支提交二进制文件，彻底消除 Git 历史体积膨胀。
- **主配置切换为 Release 固定下载链接**：`zhouxingxing.yaml` 中 `9` 项自编 `.mrs` 规则集统一指向 `https://github.com/lei-hesheng/zhouxingxing/releases/download/mrs-latest/*.mrs`，并从 `main` 分支移除冗余二进制 `mrs/*.mrs`。

## [整合 Cats-Team/AdRules Lite 与 xinggsf 去广告规则] - 2027-01-02

### Added & Changed
- **整合 `Cats-Team/AdRules`（`adblock_lite.txt`）与 `xinggsf/Adblock-Plus-Rule`（`rule.txt` / `mv.txt`）**：提取严格全域名规则并与现有 `秋风去广告`、`MetaCubeX`、`AdGuard 中文`、`HTTPDNS/PCDN` 跨源去重（自动剔除路径/元素隐藏规则、白名单与国内直连域），统一编译入 `mrs/adblock_merged.mrs`（约 `126 KB`），每日凌晨 `01:23` 自动同步更新。

## [开源协议变更为 GNU GPL-3.0] - 2027-01-01

### Changed
- **将仓库开源许可证由 MIT 变更为 GNU GPL v3.0**：更新 `LICENSE` 与 `README.md` 许可证徽章及开源协议条款，并在 `zhouxingxing.yaml`、`scripts/build_mrs_rulesets.py` 与 `.github/workflows/update-mrs.yml` 文件头补充 `SPDX-License-Identifier: GPL-3.0-only` 声明，要求二次分发或衍生作品以相同 GPL-3.0 协议开源并保留署名。

## [规范 `mrs/` 规则集文件名以便辨认] - 2026-12-31

### Changed
- **统一规范仓库 `mrs/` 文件命名**：移除模糊的 `_extra` / `_all` 后缀，重命名为语义更清晰的 `adblock_merged.mrs`（原 `ads_all.mrs`）、`httpdns_block_ip.mrs`（原 `httpdns_ip.mrs`）、`telemetry_block.mrs`（原 `telemetry.mrs`）、`ai_domains.mrs`（原 `ai_all.mrs`）与 `streaming_media.mrs`（原 `media_extra.mrs`），并同步更新主配置、`build_mrs_rulesets.py` 与 `README.md`。

## [精简去广告合集体积（-90.6%）] - 2026-12-31

### Changed
- **剔除臃肿的 `AdGuard Base`，保留全部核心去广告与中文网页拦截**：`去广告合集`（`mrs/ads_all.mrs`）保留 `秋风去广告`、`MetaCubeX category-ads-all`、`AdGuard 中文浏览器规则`（`filter_224_Chinese`）与 `HTTPDNS/PCDN`，规则体积由 `596 KB`（`68,929` 条）降至约 `55 KB`（约 `7,200` 条），大幅节省 iOS 内存。

## [补充国内网盘直连与境外热门软件分流优化] - 2026-12-31

### Added & Changed
- **调整 GitHub Actions 自动编译时间为每日凌晨 `01:23`（北京时间）**：将 `.github/workflows/update-mrs.yml` 由每周一次调整为每天 UTC `17:23`（北京时间 `01:23`，落于 `01:00 ~ 03:00` 窗口且避开整点拥堵），每日自动同步上游并重编 `mrs/*.mrs`。
- **按上游实际更新频率重排全部 `32` 项规则集错峰周期（最小间距 ≥ `10h` / `36000s`）**：高频变动（`AI服务域名`、`去广告合集`、`常见代理域名`、`中国大陆域名`、`境外热门应用`、`国外媒体优先`）分布于 `16 小时 ~ 3.1 天`，中低频依次错峰至 `14 天`，消除合并后留下的空档与并发碰撞。
- **补充国内主流网盘高速直连**：在 `国内直连加速`（`mrs/cn_direct_cdn.mrs`）中补充阿里云盘（`alipan.com`/`aliyundrive.com`）、123 云盘（`123pan.com`/`123pan.cn`）、夸克网盘（`quark.cn`）、115 网盘（`115.com`）与百度网盘下载域（`baidupcs.com`），在 Stage 5 先行直连放行。
- **补全境外热门软件与社交/流媒体分流**：
  - 新增 `境外热门应用`（`mrs/overseas_apps.mrs`，`144000s`），覆盖 Notion、Figma、1Password、Bitwarden、Raycast、Linear、Vercel、Supabase、Grammarly、DeepL、Duolingo、Obsidian 与 Tailscale 走 `🚀 默认代理`。
  - 在 Stage 6 补充 `zoom.us`（`💬 即时通讯`）、`reddit.com`/`redd.it`/`pinterest.com`/`snapchat.com`/`tumblr.com`/`quora.com`（`📸 社交媒体`），并在 `国外媒体优先`（`mrs/media_extra.mrs`）补充 Twitch、Crunchyroll、SoundCloud、Bilibili 海外版与 Niconico。

## [同类业务规则集合并去重编译 `.mrs`] - 2026-12-31

### Changed & Removed
- **合并 Stage 6 `AI国际域名` 与 `AI补充域名` 为 `AI服务域名`（`mrs/ai_all.mrs`）**：合并 MetaCubeX `category-ai-!cn`、Sukka `ai.txt`、登录人机验证与 Gemini 端点并跨源去重。
- **合并 Stage 5 四套国内直连为 `国内直连加速`（`mrs/cn_direct_cdn.mrs`）**：合并 `微软中国服务`、`国内游戏平台`、`游戏下载CDN` 与 `苹果国内CDN` 并去重编译；`rule-providers` 精简至 `31` 项（`100% .mrs`），主规则精简至 `124` 条，移除 `mrs/ai_extra.mrs`。

## [四合一去广告合并编译 `.mrs`] - 2026-12-31

### Changed & Removed
- **合并全部域名级去广告规则为单一 `去广告合集`（`mrs/ads_all.mrs`，`38` → `35` 项 `100% .mrs`，`131` → `128` 条主规则）**：将 `秋风去广告`（AWAvenue）、`全局广告规则`（MetaCubeX）、`AdGuard去广告`（Base + Chinese 浏览器规则）与 `HTTPDNS与PCDN拦截` 统一在 GitHub Actions 中自动拉取上游、剔除白名单/直连并跨源去重后编译为单棵二进制 `.mrs` 字典树，减少 3 次 `RULE-SET` 查找并移除 `mrs/httpdns_pcdn.mrs` 与 `mrs/adguard_extra.mrs`。

## [合并 `.mrs` 规则集与配置去重] - 2026-12-30

### Changed & Removed
- **精简 `AdGuard去广告` 为浏览器核心规则（`mrs/adguard_extra.mrs`，约 `2.0 MB` → `~570 KB`）**：改用官方开源 `AdGuard Base` + `AdGuard Chinese`（`filter_2_Base` + `filter_224_Chinese`）严格全域名网页去广告规则，剔除 `$third-party` 等上下文限定、白名单与已有重复规则，大幅降低 iOS 内存占用。
- **合并 `HTTPDNS拦截` 与 `PCDN拦截` 为 `HTTPDNS与PCDN拦截`（`mrs/httpdns_pcdn.mrs`，`38` → `37` 项 `100% .mrs`）**：将同属 `domain` 行为且同走 `🚫 广告拦截` 的 `httpdns.mrs` 与 `pcdn.mrs` 合并去重编译，减少一次 `RULE-SET` 字典树查找并移除冗余 `.mrs` 文件。
- **清理配置内联重复项（`132` → `130` 条主规则）**：移除 `nameserver-policy` 与 Stage 6 中已被 `googleapis.cn` 后缀规则完全覆盖的 `services.googleapis.cn`。

## [AI 补充域名远程 `.mrs` 化与非港容灾防地区误判优化] - 2026-12-29

### Added & Changed
- **新增 `AI补充域名` 远程二进制规则集（`36` → `37` 项 `100% .mrs`，错峰 `57600s` / 16 小时自动更新）**：新增 `mrs/ai_extra.mrs`（`406 B`，`22` 条域名），由 GitHub Actions 自动同步 Sukka `ai.txt` 去重编译并合并 `challenges.cloudflare.com`、`arkoselabs.com`、`runwayml.com` 及 Gemini / CloudCode / Zed 端点，后续增删 AI 补充域名由 Stash 后台自动拉取。
- **新增 `国外媒体优先` 远程二进制规则集（`37` → `38` 项 `100% .mrs`，错峰 `1094400s`）**：将 Stage 6 原 `22` 条手写流媒体规则（Netflix / Disney+ / HBO / Hulu / Prime Video / Spotify / 巴哈姆特）全部迁移至 `mrs/media_extra.mrs`，由 GitHub Actions 自动同步 MetaCubeX 对应 `7` 份上游列表并去重编译，主配置规则进一步精简至 `132` 条。
- **收紧自动探测组 `timeout` 至 `3000ms`**：将全部 `7` 个自动探测组（`🛡️ 自动容灾`、`🔒 非港容灾` 及五大地区组）的测速超时由 `4000ms` 调整为 `3000ms`，加快启动与重载配置时失效节点的淘汰速度。
- **优化 `🔒 非港容灾` 地区顺位与不解锁节点过滤**：将 `🔒 非港容灾` 顺位调整为 `🇸🇬 新加坡节点 → 🇯🇵 日本节点 → 🇺🇸 美国节点 → 🇹🇼 台湾节点`（规避常见台湾广播 IP 触发 OpenAI `unknown_country`），并在五大地区自动组 `exclude-filter` 中新增排除 `不支持AI`、`广播` 节点。

## [非港容灾与地区组防跳 IP 优化] 150ms 容差与 1800s 探测周期 - 2026-12-29

### Changed
- **大幅降低同地区与跨区跳 IP 频率**：将全部 `6` 个 `url-test` 策略组（`🛡️ 自动容灾` 及五大地区组）的 `tolerance` 统一提升至 `150ms`（原 `10ms`/`50ms`），并将全部 `7` 个自动探测组（含 `🔒 非港容灾` `fallback`）的 `interval` 统一拉长至 `1800s`（30 分钟，原 `600s`），保留 `lazy: true` 与 `timeout: 4000`，仅在节点严重劣化或不可用时切换，降低 AI / TikTok 等风控软件跳 IP 封号风险并进一步省电。

## [国内银行金融与政务直连防检测加固] - 2026-12-27

### Added & Changed
- **新增 `国内银行金融` 二进制规则集（`35` → `36` 项 `100% .mrs`，错峰 `1036800s`）**：引入 `MetaCubeX/category-bank-cn.mrs`（`1,197 B`，涵盖 `140` 个国内银行与银联支付域名），同步接入 `fake-ip-filter`、`nameserver-policy` 与 Stage 5 `🎯 全球直连`（并清理原内联重复的 `95516.com`、`cmbchina.com`、`cmbimg.com`）。
- **补齐政务/铁路/平安/第三方支付/券商 `fake-ip-filter`**：补充 `+.gov.cn`、`+.12306.cn`、`+.pingan.com`、`+.pingan.com.cn`、`+.95599.cn`、`+.95559.com`、`+.jdpay.com`、`+.yeepay.com`、`+.lakala.com`、`+.eastmoney.com`、`+.10jqka.com.cn` 返回真实国内 IP 并直连放行，避免金融与政务 App 检测到 `198.18.x.x` Fake-IP。

## [24h 节点筛选防漏与高倍率精确过滤加固] - 2026-12-27

### Fixed
- **防止 `HKG` / `Taipei` / `TPE` 等机场命名漏出地区组**：为五大地区组与 `🌍 其它节点` 的 `filter` / `exclude-filter` 补齐 `HKG`、`SGP`、`JPN`/`TYO`/`NRT`/`KIX`/`Tokyo`/`Osaka`/`东京`/`大阪`、`Taipei`/`TPE`/`TWN`/`臺灣`/`台中`/`高雄`、`LAX`/`SJC`/`NYC`/`SFO`/`Seattle`/`洛杉矶`/`圣何塞`/`西雅图`/`纽约` 等主流机场缩写与城市名，避免香港 `HKG` 节点跌入 `🌍 其它节点` 进而混入非港链路。
- **修复 `1.50x` 与 `>=12x` 高倍率节点漏网**：修正自动测速组 `exclude-filter` 小数后缀与两位数倍率匹配（由固定 `10` 扩展至 `[1-9][0-9]+` 且小数部分允许 `1\.[5-9][0-9]*`），防止 `1.50x`、`12x`、`20x` 高倍率节点进入日常自动选优消耗机场流量（`0.5x`/`1.0x`/`1.25x` 等正常节点不受影响）。

## [DNS 防旁路与指纹收敛] 收紧明文 53 旁路与 DoH 并发 - 2026-12-27

### Changed
- **精简海外 `nameserver` 并发特征**：保留 `https://1.1.1.1/dns-query` 与 `https://8.8.8.8/dns-query` 双异构主用 DoH（遵循 Stash 移动端推荐的 1~2 组并发上限），减半本地 DoH 握手请求与指纹特征并降低耗电（Stage 1 仍保留 `8.8.4.4`/`1.0.0.1` 放行）。
- **拦截国内公共 `53` 端口明文 DNS 旁路**：在 Stage 1 国内直连规则前拦截发往 `223.5.5.5`、`223.6.6.6`、`119.29.29.29`、`119.28.28.28`、`1.12.12.12`、`120.53.53.53`、`114.114.114.114`、`114.114.115.115`、`180.76.76.76` 的明文 `53` 端口查询（`REJECT-DROP,no-track`），逼迫绕过系统 DNS 的 App 回落至 Stash Fake-IP（由出口节点远端解析），同时不影响 `443` DoH 及公共 Wi-Fi 网关 `53` 探活。
- **消除 STUN `3478` 端口本地 DNS 触发**：为 Stage 2 `(NETWORK,UDP),(DST-PORT,3478),(RULE-SET,AI语音IP段)` 补充 `,no-resolve`，避免第三方 STUN 探测域名在进入 Stage 4 丢弃前触发本地解析。

## [Gemini 防香港漏流修复] 修复 `gstatic.com` 遮蔽并补全 WebChannel 接口 - 2026-12-27

### Fixed
- **消除 `gstatic.com` 对 `gemini.gstatic.com` 的规则遮蔽**：将 Stage 6 的 `services.googleapis.cn`、`googleapis.cn`、`gstatic.com` 下移至 `🤖 AI服务` 区块之后，确保 `AI国际域名`（`category-ai-!cn.mrs`）内置的 `+.gemini.gstatic.com` 优先命中 `🤖 AI服务`（`🔒 非港容灾`），不再被提前截胡到 `🔍 谷歌服务`（默认香港节点）。
- **补全 Gemini App / WebChannel 漏网域名**：补充 `webchannel-robinfrontend-pa.googleapis.com`、`robinfrontend-pa.clients*.google.com`、`webchannel-geminiweb-pa.clients*.google.com`、`webchannel-proactivebackend-pa.googleapis.com`、`proactivebackend-pa.clients6.google.com` 与 `alkalimaker-pa.googleapis.com` 走 `🤖 AI服务`，防止跌入 `谷歌服务域名` 误走香港出口。

## [100% 二进制 `.mrs` 编译与内存/加载全量优化] 消除全量 `classical` 规则集 - 2026-12-27

### Changed
- **全量规则集 100% 二进制 `.mrs` 化（`0` 项 `classical` 规则集，体积直降 `87.1%`）**：
  - 将此前全部 `5` 项文本/YAML `classical` 开源规则集（`43,100 B` / `1,217` 条顺序规则）编译去重为 `6` 枚二进制 `MRSv1` 文件存放于 `mrs/`（合计 `5,578 B`，`35/35 = 100%` `.mrs`），并严格保持全部 `35` 项错峰更新间隔 `>= 28800s`（新增 `HTTPDNS拦截IP` 落于空闲槽位 `979200s`）：
    - `mrs/httpdns.mrs`（`869 B`，`domain`）：合并 MetaCubeX `httpdns`（`49` 条）与 VirgilClyne `HTTPDNS.Block.yaml`（`36` 条）共 `58` 条唯一 HTTPDNS 域名，消除 YAML 解析器开销。
    - `mrs/httpdns_ip.mrs`（`188 B`，`ipcidr`）：合并 VirgilClyne `28` 条 HTTPDNS 直连 IPv4/IPv6 为 `26` 个有序区间，挂载 `,no-resolve` 跳过纯域名请求。
    - `mrs/pcdn.mrs`（`476 B`，`domain`）：剔除已被 `秋风去广告` / `全局广告规则` 覆盖的 `2` 条域名，将剩余 `39` 条纯域名编译为 Radix Trie。
    - `mrs/telemetry.mrs`（`443 B`，`domain`）：将 `30` 条遥测纯域名编译为 Radix Trie（仍走 `REJECT-DROP,no-track`）。
    - `mrs/sukka_direct.mrs`（`1,297 B`，`domain`）：剔除 iOS 沙盒完全无效的 `36` 条 macOS `PROCESS-NAME` 及 `38` 条已被前置 `.mrs` 覆盖的域名，保留 `135` 条唯一补充直连域名。
    - `mrs/ai_voice_ip.mrs`（`2,305 B`，`ipcidr`）：将 `853` 条 `/32` IPv4 合并压缩为 `847` 个有序区间（由 `31,282 B` 降为 `2,305 B`，`-92.6%`），同时移除已被 Stage 6 Anthropic CIDR（`160.79.104.0/21` 与 `2607:6bc0::/32`）覆盖的 `IP-ASN,399358`，避免 Stage 8 触发 GeoIP-ASN 库查询。
- **热路径条件门控与短路排序优化**：
  - 将 PCDN 与遥测残留的 `2` 条 `DOMAIN-KEYWORD` 与 `8` 条 `DOMAIN-WILDCARD` 全部收口至 `DOMAIN-SUFFIX` 门控 `AND` 规则内（`pull.yximgs.com`、`douyucdn.cn`、`qq.com`、`bilivideo.com`、`grammarly.io`），99%+ 日常流量经 $O(1)$ 后缀判定直接短路跳过；将 Sukka `9` 条学术关键词收敛为 Stage 7 单条 `OR` 规则（位于 `cn.mrs` 截断之后）。
  - 优化 Stage 2 Apple FaceTime/Game Center STUN 豁免规则条件顺序，将 `(OR,((DST-PORT,3478),(DST-PORT,3479)))` 提前至 `(IP-CIDR,17.0.0.0/8,no-resolve)` 之前，非 STUN UDP 流量在端口比较即刻短路。
- **GitHub Actions 全自动云端同步**：
  - 新增 `scripts/build_mrs_rulesets.py` 与 `.github/workflows/update-mrs.yml`（每周日定时 + 支持手动触发），自动同步上游并重编 `mrs/*.mrs` 推送至 `main`；若上游新增无法编译进 `.mrs` 的通配符/关键词规则则会发出告警提示。

## [24h 全天候抗泄露与后台稳定性加固] HTTPDNS / PCDN / 遥测 / iOS 系统通道防护 - 2026-12-27

### Added & Changed
- **全天候防旁路与省电拦截（`31` → `34` 项错峰规则集，仍严格保持 `>= 8h` 间距）**：
  - 引入 VirgilClyne `HTTPDNS拦截`（`HTTPDNS.Block.yaml`，`interval: 201600`，配 `,no-resolve`），拦截绕过 Fake-IP 与广告策略的 App 内置 HTTPDNS 请求。
  - 引入 Sukka `PCDN拦截`（`reject-no-drop.txt`，`interval: 316800`）覆盖 `50` 条 PCDN 规则并移除原 `4` 条手动内联项，防止后台偷跑上行流量与耗电。
  - 引入 Sukka `遥测丢弃`（`reject-drop.txt`，`interval: 921600`）直接走 `REJECT-DROP,no-track`，防止遥测 SDK 触发重试风暴。
  - 在 Stage 4 扁平端口拦截树并入第三方 DoT/DoQ `853` 端口丢弃，防独立 SDK 旁路泄露。
- **24h 移动端不断连与防误杀加固**：
  - Stage 2 精准豁免 Apple `17.0.0.0/8` 官方 UDP `3478/3479`（FaceTime / Game Center STUN），避免被 Stage 4 全局 WebRTC 拦截误伤。
  - 将 `+.push.apple.com`（APNs）、`time-ios.apple.com`（iOS 时间同步）与 `+.3gppnetwork.org`（运营商 VoWiFi/IMS）同步接入 `fake-ip-filter`、`nameserver-policy` 与 Stage 5 `🎯 全球直连`；`fake-ip-filter`（共 `54` 项）同时补齐 Apple OTA (`mesu`/`sw*`)、招行与主流游戏 CDN，`hosts` 补齐 `dns.pub`。
- **故障快速切换 & 纯净可读排版**：
  - 全部 `7` 个自动测速/容灾策略组显式配置 `timeout: 4000`；所有注释统一保持于对应代码上一行（`inline_comments=0`）。

---

## [无损精简与低内存优化] `.mrs` 升级、规则去重与 256px 矢量图标 - 2026-12-27

### Changed
- **图标内存直降 93.75%**：将 `icons/` 下全部 `24` 枚策略组图标由 `1024×1024` 改为纯矢量 SVG 直接光栅化的 `256×256` Retina RGBA PNG（固化于 Commit `1c8ae0d2`），磁盘体积由 `1082.3 KB` 降至 `243.7 KB`，Stash 客户端解码内存由 `96.0 MB` 降至 `6.0 MB`。
- **`.mrs` 规则集升级与死规则清除（`32` → `31` 项，`.mrs` 占比 `29/31 = 93.5%`）**：
  - 将 `苹果国内CDN` 从 `sukkaw/apple_cdn.txt`（`text`）替换为每日自动更新的 `MetaCubeX/apple-cn.mrs`（`missing=0` 完全覆盖）。
  - 移除 `100%` 已被现有 `微软服务域名`（`microsoft.mrs`）包含且处于其后方的冗余 `微软国内CDN`（`sukkaw/microsoft_cdn.txt`，`classical`）。
  - 将 `AI语音IP段`（`854` 行 `classical`）移至所有 `.mrs` IP 段与 `GEOIP,CN` 之后（实测零重合）。
  - 保留 `MetaCubeX/cn.mrs`（经验证精简版 `cn-lite` 会漏掉 `kimi.ai`、`processon.com` 等国内非 `.cn` 域名）。
- **配置规则与 DNS 策略无损瘦身（`42,895 B` → `37,813 B`）**：清理 `57` 条已被前置 `.mrs` 完全覆盖的重复内联规则（`20` 条 AI 规则、`24` 条 IP 检测、`4` 条测速、`1` 条 `ip.tool.lu`、`7` 条 `cn.mrs` 重叠国内域名等），移除 `3` 条重复 `fake-ip-filter` 与 `27` 条已由下方规则集或相同策略覆盖的 `nameserver-policy`（保留 `ip138`/`ipip`/`cip.cc` 等前置防冲突项），并通过 `51` 组对照测试证实零分流与 DNS 差异。

---

## [24h 无人值守加固] 跨区 fallback、APNs 保活与 DoH 多活 - 2026-12-26

### Added & Changed
- **AI / TikTok 防风控跨区自动容灾**：新增 `🔒 非港容灾`（`type: fallback`，顺延 `台湾 -> 日本 -> 新加坡 -> 美国`，`interval: 600` + `lazy: true`）及对应 `1024×1024` 图标 `icons/non_hk_failover.png`（Commit `b60b33c`）；将其置顶紧跟 `🛡️ 自动容灾`，同时加入 `🤖 AI服务`、`🎵 TikTok` 首选项以及 `🚀 默认代理` 与所有其余业务策略组可选列表，方便随时手动切换为非港容灾。
- **港系默认组跨区防断连**：`💬 即时通讯`、`📸 社交媒体`、`🐱 GitHub` 默认第 1 项改用 `🚀 默认代理`（默认依托 `🛡️ 自动容灾` 实现香港正常时优先低延迟、故障时自动跨区接管）。
- **iOS 待机通知与 DNS 闭环**：`fake-ip-filter` 新增 `+.push.apple.com` 保障 APNs 长连接；将 `international-gfe.download.nvidia.com` 纳入直连规则，并移除国内 `nameserver-policy` 中未直连的 `+.srv.nintendo.net`。
- **DoH 多活备援**：`proxy-server-nameserver` 新增 `https://223.6.6.6/dns-query`，海外默认 `nameserver` 新增 `https://8.8.4.4/dns-query` 与 `https://1.0.0.1/dns-query`（配合第 1 节纯 IP CIDR 直连/代理放行）。

---

## [架构优化] 手动总控串联与高倍率自动过滤 - 2026-12-26

### Added & Changed
- 新增顶层手动总控策略组 `🚀 默认代理`（`type: select`，默认指向 `🛡️ 自动容灾`，支持一键手动切区或切入 `📡 全部节点` 锁定单节点），并同步将 `常见代理域名`、DNS 出口、`IP归属地检测` 等常规出海规则统一接入 `🚀 默认代理`，解决手动切节点后 IP 检测及常规分流不一致问题。
- 新增 `1024×1024` 矢量火箭图标 `icons/proxy.png`（固化于 Commit `653ba32`），同步更新全部 `23` 个策略组 `icon` 至最新固定链接。
- 将 `📡 全部节点` 与 `🌍 其它节点` 接入全部业务策略组，打通单节点手动锁定通道（保留 `🤖 AI服务` 与 `🎵 TikTok` 默认选项自动避开香港节点）。
- 为五大常用地区自动测速组（`url-test`）补充 `>=1.5x` 高倍率节点过滤正则，日常自动选优避开高倍率节点，`📡 全部节点` 仍保留全量供手动选用。

---

## [f0fbd388] & 图标 1024px 超清重构 - 2026-12-26

### Changed
- 使用纯矢量 SVG 流水线将 `icons/` 下全部 `22` 个策略组图标统一重制为 `1024×1024` Retina 超清 RGBA PNG（统一 iOS 连续圆角曲率、微质感描边与视觉比重），并同步移除已停用的 `auto.png`、`emby.png`、`netflix.png`。
- 将 `zhouxingxing.yaml` 中所有策略组 `icon` 链接更新并固化至新 Commit Hash（`f0fbd3889e6cfaae98bfc382e281e21699765cba`），确保客户端拉取即时刷新图标缓存。

---

## [2026-12-26] 文档与注释体系完善

### Added
- 补充完善开源仓库文档体系：`README.md`（分流漏斗流程图、快速上手与 `.stoverride` 注入教程、22 策略组说明、32 项错峰规则表、FAQ 与免责声明）、`LICENSE`（MIT）、`CHANGELOG.md` 与 `.gitignore`。
- 在 `zhouxingxing.yaml` 各核心节区（基础参数、`hosts` / `proxy-hosts`、`dns`、`rule-providers`、`proxies`、`proxy-groups`、`rules` 八阶段）补齐精炼设计意图注释，并保证 `#SUBSCRIBED` 严格位于首行与 YAML 语义完全等价。

---

## [60a8395] - 2026-12-26

### Changed (iOS 24h 高效能漏斗重构)
- **精简并去重**：移除 `AI特征补充`（33 -> 32 个 `rule-providers`），将其独有 18 条 AI 域名内联至 `🤖 AI服务`，同时修复 `api.github.com` 误分流问题；从 `dns.nameserver-policy` 清理与 `微软服务域名` 重复的 `微软中国服务`。
- **消除热路径正则与冗余 AST**：将 LiveKit 与 Antigravity 正则改为 `DOMAIN-SUFFIX` + `DOMAIN-KEYWORD` 组合；将 WebRTC 全局正则改为 5 项关键词拦截 + `turn` 门控正则；将 UDP/TCP 两棵 12 端口树合并为单一扁平 `OR` 端口阻断规则。
- **规则漏斗重排**：保留高频海外 `O(L)` `.mrs` 规则前置与 QUIC `UDP/443` 拦截，将 `中国大陆域名`（`cn.mrs`）提前至 `国际游戏平台`、30 条低频 IP 检测及 2 个非 IP `classical` 规则（`微软国内CDN`、`Sukka直连规则`）之前，减少移动端顺序扫描与无效求值。

---

## [9433b5c] - 2026-12-25

### Changed
- 将全部远程规则集的 `interval` 按 1 天（`86400s`）至 14 天（`1209600s`）错峰分布，保证任意相邻项至少间隔 `8 小时`（`28800s`），避免同步拉取超时（`503`）。

---

## [fa134d0] - 2026-12-25

### Changed
- 将全部规则集重命名为直观易懂的中文名称，方便在 Stash 日志与规则面板中排查命中流向。

---

## [e9afa5a] - 2026-12-25

### Changed
- 通过上游超集整合将 44 个零散规则集合并为 33 个核心规则集（移除冗余重复拉取，保留全部覆盖能力）。

---

## [382735c] & [25542a4] - 2026-12-25

### Added
- 初始化纯母本配置 `zhouxingxing.yaml` 与 `icons/` 策略组图标资产（按 Commit Hash 固化图标 URL）。
