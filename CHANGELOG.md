# Changelog

本项目重要架构与配置演进记录（依据 GitHub 提交历史整理）。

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
