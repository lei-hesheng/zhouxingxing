# SPDX-License-Identifier: GPL-3.0-only
"""Compile and deduplicate non-.mrs open-source rulesets into binary MRSv1 files."""

import argparse
import ipaddress
import pathlib
import re
import struct
import sys
import time
import urllib.request

try:
    from compression import zstd as _stdlib_zstd
except ImportError:
    _stdlib_zstd = None
    import zstandard as _zstandard

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "mrs"

URLS = {
    "mc_httpdns": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/httpdns.list",
    "vc_httpdns": "https://raw.githubusercontent.com/VirgilClyne/GetSomeFries/main/ruleset/HTTPDNS.Block.yaml",
    "sk_pcdn": "https://ruleset.skk.moe/Clash/non_ip/reject-no-drop.txt",
    "sk_telemetry": "https://ruleset.skk.moe/Clash/non_ip/reject-drop.txt",
    "sk_direct": "https://ruleset.skk.moe/Clash/non_ip/direct.txt",
    "sk_ai_ip": "https://ruleset.skk.moe/Clash/ip/ai.txt",
    "sk_ai": "https://ruleset.skk.moe/Clash/non_ip/ai.txt",
    "mc_ai": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-ai-!cn.list",
    "mc_netflix": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/netflix.list",
    "mc_disney": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/disney.list",
    "mc_spotify": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/spotify.list",
    "mc_hbo": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/hbo.list",
    "mc_hulu": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/hulu.list",
    "mc_primevideo": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/primevideo.list",
    "mc_bahamut": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/bahamut.list",
    "mc_ads": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-ads-all.list",
    "awavenue": "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/Filters/AWAvenue-Ads-Rule-Clash.yaml",
    "adguard_cn": "https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_224_Chinese/filter.txt",
    "adrules_lite": "https://raw.githubusercontent.com/Cats-Team/AdRules/main/adblock_lite.txt",
    "xinggsf_rule": "https://raw.githubusercontent.com/xinggsf/Adblock-Plus-Rule/master/rule.txt",
    "xinggsf_mv": "https://raw.githubusercontent.com/xinggsf/Adblock-Plus-Rule/master/mv.txt",
    "mc_private": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/private.list",
    "mc_ntp": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-ntp.list",
    "mc_apple_cn": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/apple-cn.list",
    "mc_apple": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/apple.list",
    "mc_cn": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/cn.list",
    "mc_ms": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/microsoft.list",
    "mc_ms_cn": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/microsoft@cn.list",
    "mc_games_cn": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-games@cn.list",
    "mc_game_dl": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-game-platforms-download.list",
    "mc_tracker": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-public-tracker.list",
}

EXPECTED_PCDN_NON_DOMAIN = {
    "DOMAIN-KEYWORD,-p2p-v2.pull.yximgs.com",
    "DOMAIN-KEYWORD,-p2p.pull.yximgs.com",
    "DOMAIN-WILDCARD,dyp2p-*.douyucdn.cn",
    "DOMAIN-WILDCARD,p2p*.qq.com",
    "DOMAIN-WILDCARD,p2p-*.douyucdn.cn",
    "DOMAIN-WILDCARD,p2pchunk-*.douyucdn.cn",
    "DOMAIN-WILDCARD,p2plive-*.douyucdn.cn",
    "DOMAIN-WILDCARD,stun*.douyucdn.cn",
    "DOMAIN-WILDCARD,upos-sz-302*.bilivideo.com",
}
EXPECTED_TEL_NON_DOMAIN = {
    "DOMAIN-WILDCARD,f-log*.grammarly.io",
}
EXPECTED_SUKKA_KEYWORDS = {
    "DOMAIN-KEYWORD,cnki.net",
    "DOMAIN-KEYWORD,deepdyve",
    "DOMAIN-KEYWORD,els-cdn",
    "DOMAIN-KEYWORD,elsevier",
    "DOMAIN-KEYWORD,pkulaw",
    "DOMAIN-KEYWORD,readcube",
    "DOMAIN-KEYWORD,sciencedirect",
    "DOMAIN-KEYWORD,wanfangdata",
    "DOMAIN-KEYWORD,westlawchina",
}
EXPECTED_AI_NON_IP = {"IP-ASN,399358"}
EXPECTED_SK_AI_NON_DOMAIN = {
    "DOMAIN-KEYWORD,alkalimakersuite-pa.clients6.google.com",
    "DOMAIN-KEYWORD,openai",
}
AI_EXTRA_EXCLUDE = {"api.github.com"}

AI_EXTRA_DOMAINS = [
    "+.ai.com",
    "+.challenges.cloudflare.com",
    "+.arkoselabs.com",
    "+.runwayml.com",
    "+.alkalimakersuite-pa.clients6.google.com",
    "+.jetski-webchannel.googleapis.com",
    "daily-cloudcode-pa.sandbox.googleapis.com",
    "cloud.zed.dev",
    "autopush-cloudcode-pa.googleapis.com",
    "sandbox-cloudcode-pa.googleapis.com",
    "webchannel-robinfrontend-pa.googleapis.com",
    "robinfrontend-pa.clients.google.com",
    "robinfrontend-pa.clients6.google.com",
    "webchannel-geminiweb-pa.clients.google.com",
    "webchannel-geminiweb-pa.clients6.google.com",
    "webchannel-proactivebackend-pa.googleapis.com",
    "proactivebackend-pa.clients6.google.com",
    "alkalimaker-pa.googleapis.com",
]


def zstd_compress(data: bytes) -> bytes:
    if _stdlib_zstd is not None:
        return _stdlib_zstd.compress(data, level=19)
    return _zstandard.ZstdCompressor(level=19).compress(data)


def zstd_decompress(data: bytes) -> bytes:
    if _stdlib_zstd is not None:
        return _stdlib_zstd.decompress(data)
    return _zstandard.ZstdDecompressor().decompress(data)


def fetch_text(url: str, retries: int = 3) -> str:
    """Download UTF-8 text from url with retry."""
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Stash/2.6.0"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            if attempt == retries:
                raise
            time.sleep(1.5 * attempt)
    raise RuntimeError(f"Unreachable fetch failure for {url}")


def encode_mrs_domain(domains: list[str]) -> bytes:
    """Encode Clash domain patterns ('example.com' or '+.example.com') to MRSv1 zstd bytes."""
    clean_domains = sorted({d.strip().lower() for d in domains if d.strip()})
    raw_keys: set[str] = set()
    for d in clean_domains:
        parts = d.split(".")
        if parts[0] == "+":
            sub = ".".join(parts[1:])
            raw_keys.add(sub[::-1])
            raw_keys.add(("+" + "." + sub)[::-1])
        elif parts[0] == "":
            sub = ".".join(parts[1:])
            raw_keys.add(("+" + "." + sub)[::-1])
        else:
            raw_keys.add(d[::-1])
    keys = sorted(raw_keys)

    leaves: list[int] = []
    label_bitmap: list[int] = []
    labels = bytearray()

    def set_bit(arr: list[int], idx: int, val: int) -> None:
        w = idx >> 6
        while w >= len(arr):
            arr.append(0)
        if val:
            arr[w] |= 1 << (idx & 63)

    l_idx = 0
    node_id = 0
    queue = [(0, len(keys))]
    col = 0
    while queue:
        nxt = []
        for s, e in queue:
            if col == len(keys[s]):
                s += 1
                set_bit(leaves, node_id, 1)
            j = s
            while j < e:
                frm = j
                ch = keys[frm][col]
                while j < e and keys[j][col] == ch:
                    j += 1
                nxt.append((frm, j))
                labels.append(ord(ch))
                set_bit(label_bitmap, l_idx, 0)
                l_idx += 1
            set_bit(label_bitmap, l_idx, 1)
            l_idx += 1
            node_id += 1
        queue = nxt
        col += 1

    if not leaves:
        leaves = [0]
    while len(leaves) <= ((node_id - 1) >> 6):
        leaves.append(0)

    buf = bytearray(b"MRS\x01\x00")
    buf += struct.pack(">qq", len(clean_domains), 0) + b"\x01"
    buf += struct.pack(">q", len(leaves)) + b"".join(struct.pack(">Q", w) for w in leaves)
    buf += struct.pack(">q", len(label_bitmap)) + b"".join(struct.pack(">Q", w) for w in label_bitmap)
    buf += struct.pack(">q", len(labels)) + labels
    return zstd_compress(bytes(buf))


def _ip_to_16(addr: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bytes:
    if isinstance(addr, ipaddress.IPv4Address):
        return b"\x00" * 10 + b"\xff\xff" + addr.packed
    return addr.packed


def encode_mrs_ipcidr(cidrs: list[str]) -> bytes:
    """Encode IPv4/IPv6 CIDR strings to merged MRSv1 zstd bytes."""
    clean_cidrs = sorted({c.strip() for c in cidrs if c.strip()})
    ranges = []
    for c in clean_cidrs:
        net = ipaddress.ip_network(c, strict=False)
        s = int.from_bytes(_ip_to_16(net.network_address), "big")
        e = int.from_bytes(_ip_to_16(net.broadcast_address), "big")
        ranges.append((s, e))
    ranges.sort()
    merged: list[tuple[int, int]] = []
    for s, e in ranges:
        if merged and s <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))

    buf = bytearray(b"MRS\x01\x01")
    buf += struct.pack(">qq", len(clean_cidrs), 0) + b"\x01"
    buf += struct.pack(">q", len(merged))
    for s, e in merged:
        buf += s.to_bytes(16, "big") + e.to_bytes(16, "big")
    return zstd_compress(bytes(buf))


def decode_mrs_summary(blob: bytes) -> dict:
    """Validate an MRSv1 blob and return parsed metadata."""
    raw = zstd_decompress(blob)
    assert raw[:4] == b"MRS\x01", f"Bad magic: {raw[:4]!r}"
    behavior = raw[4]
    count, extra_len = struct.unpack(">qq", raw[5:21])
    pos = 21 + extra_len
    bin_ver = raw[pos]
    assert bin_ver == 1, f"Bad bin version: {bin_ver}"
    pos += 1
    if behavior == 0:
        leaves_len = struct.unpack(">q", raw[pos:pos + 8])[0]
        pos += 8 + leaves_len * 8
        bm_len = struct.unpack(">q", raw[pos:pos + 8])[0]
        pos += 8 + bm_len * 8
        lbl_len = struct.unpack(">q", raw[pos:pos + 8])[0]
        pos += 8 + lbl_len
        assert pos == len(raw), f"Trailing bytes in domain MRS: {len(raw) - pos}"
        return {"behavior": "domain", "count": count, "bytes": len(blob), "raw_bytes": len(raw)}
    if behavior == 1:
        rr_len = struct.unpack(">q", raw[pos:pos + 8])[0]
        pos += 8 + rr_len * 32
        assert pos == len(raw), f"Trailing bytes in ipcidr MRS: {len(raw) - pos}"
        return {"behavior": "ipcidr", "count": count, "ranges": rr_len, "bytes": len(blob), "raw_bytes": len(raw)}
    raise ValueError(f"Unknown MRS behavior: {behavior}")


def _parse_domain_set(lines: set[str]) -> tuple[set[str], set[str]]:
    exact, suffix = set(), set()
    for l in lines:
        if l.startswith("+."):
            suffix.add(l[2:].lower())
        elif l.startswith("."):
            suffix.add(l[1:].lower())
        else:
            exact.add(l.lower())
    return exact, suffix


def _is_covered(dom: str, is_suffix: bool, exact: set[str], suffix: set[str]) -> bool:
    dom = dom.lower()
    if not is_suffix and dom in exact:
        return True
    parts = dom.split(".")
    return any(".".join(parts[i:]) in suffix for i in range(len(parts)))


def _dedup_domain_patterns(patterns: set[str]) -> list[str]:
    """Drop exact 'd' if '+.d' or parent '+.p' already covers it."""
    suffixes = {p[2:] for p in patterns if p.startswith("+.")}
    kept = []
    for p in sorted(patterns):
        if p.startswith("+."):
            parts = p[2:].split(".")
            if any(".".join(parts[i:]) in suffixes for i in range(1, len(parts))):
                continue
            kept.append(p)
        else:
            parts = p.split(".")
            if any(".".join(parts[i:]) in suffixes for i in range(len(parts))):
                continue
            kept.append(p)
    return kept


def build_all(
    out_dir: pathlib.Path = OUT_DIR,
    summary_file: pathlib.Path | None = None,
    residual_flag: pathlib.Path | None = None,
    strict_residuals: bool = False,
) -> int:
    """Fetch upstream sources, build deduplicated MRS files, and report residual changes."""
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = {k: fetch_text(u) for k, u in URLS.items()}

    ads_lines = {l.strip() for l in raw["mc_ads"].splitlines() if l.strip()}
    for l in raw["awavenue"].splitlines():
        s = l.strip().lstrip("- ").strip("'\"")
        if s and not s.startswith("#") and s != "payload:":
            ads_lines.add(s)
    ads_ex, ads_sf = _parse_domain_set(ads_lines)

    prior_lines: set[str] = set()
    for k in ("mc_private", "mc_ntp", "mc_apple_cn", "mc_apple", "mc_cn", "mc_ms", "mc_games_cn", "mc_game_dl", "mc_tracker"):
        prior_lines.update(l.strip() for l in raw[k].splitlines() if l.strip())
    prior_ex, prior_sf = _parse_domain_set(prior_lines)

    httpdns_doms = {l.strip().lower() for l in raw["mc_httpdns"].splitlines() if l.strip()}
    httpdns_ips: list[str] = []
    httpdns_other: list[str] = []
    for l in raw["vc_httpdns"].splitlines():
        s = l.strip()
        if not s.startswith("- "):
            continue
        rtype, val = s[2:].split(",", 1)
        if rtype == "DOMAIN":
            httpdns_doms.add(val.strip().lower())
        elif rtype == "DOMAIN-SUFFIX":
            httpdns_doms.add("+." + val.strip().lower())
        elif rtype in ("IP-CIDR", "IP-CIDR6"):
            httpdns_ips.append(val.strip())
        else:
            httpdns_other.append(s[2:])
    httpdns_dom_list = _dedup_domain_patterns(httpdns_doms)

    pcdn_doms: set[str] = set()
    pcdn_other: set[str] = set()
    for l in raw["sk_pcdn"].splitlines():
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        rtype, val = s.split(",", 1)
        if rtype in ("DOMAIN", "DOMAIN-SUFFIX"):
            is_sf = rtype == "DOMAIN-SUFFIX"
            if not _is_covered(val, is_sf, ads_ex, ads_sf):
                pcdn_doms.add(("+" + "." + val.lower()) if is_sf else val.lower())
        else:
            pcdn_other.add(s)
    httpdns_pcdn_list = _dedup_domain_patterns(httpdns_doms | pcdn_doms)
    assert len(httpdns_pcdn_list) >= 50

    tel_doms: set[str] = set()
    tel_other: set[str] = set()
    for l in raw["sk_telemetry"].splitlines():
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        rtype, val = s.split(",", 1)
        if rtype in ("DOMAIN", "DOMAIN-SUFFIX"):
            is_sf = rtype == "DOMAIN-SUFFIX"
            tel_doms.add(("+" + "." + val.lower()) if is_sf else val.lower())
        else:
            tel_other.add(s)
    tel_dom_list = _dedup_domain_patterns(tel_doms)

    dir_doms: set[str] = set()
    dir_kw: set[str] = set()
    dir_other: set[str] = set()
    stripped_proc = 0
    for l in raw["sk_direct"].splitlines():
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        rtype, val = s.split(",", 1)
        if rtype == "PROCESS-NAME":
            stripped_proc += 1
        elif rtype == "DOMAIN-KEYWORD":
            dir_kw.add(s)
        elif rtype in ("DOMAIN", "DOMAIN-SUFFIX"):
            is_sf = rtype == "DOMAIN-SUFFIX"
            if not _is_covered(val, is_sf, prior_ex, prior_sf):
                dir_doms.add(("+" + "." + val.lower()) if is_sf else val.lower())
        else:
            dir_other.add(s)
    dir_dom_list = _dedup_domain_patterns(dir_doms)

    ai_ips: list[str] = []
    ai_other: set[str] = set()
    for l in raw["sk_ai_ip"].splitlines():
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("IP-CIDR,"):
            ai_ips.append(s.split(",")[1].strip())
        else:
            ai_other.add(s)

    ai_all_doms: set[str] = {l.strip().lower() for l in raw["mc_ai"].splitlines() if l.strip()} | set(AI_EXTRA_DOMAINS)
    sk_ai_other: set[str] = set()
    for l in raw["sk_ai"].splitlines():
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        rtype, val = s.split(",", 1)
        val_l = val.strip().lower()
        if val_l in AI_EXTRA_EXCLUDE:
            continue
        if rtype == "DOMAIN":
            ai_all_doms.add(val_l)
        elif rtype == "DOMAIN-SUFFIX":
            ai_all_doms.add("+." + val_l)
        else:
            sk_ai_other.add(s)
    ai_all_list = _dedup_domain_patterns(ai_all_doms)

    cn_cdn_doms: set[str] = {
        "+.115.com",
        "+.alipan.com",
        "+.aliyundrive.com",
        "+.123pan.com",
        "+.123pan.cn",
        "+.quark.cn",
        "+.baidupcs.com",
    }
    for ck in ("mc_ms_cn", "mc_games_cn", "mc_game_dl", "mc_apple_cn"):
        for l in raw[ck].splitlines():
            s = l.strip().lower()
            if s and not s.startswith("#"):
                cn_cdn_doms.add(s)
    cn_direct_cdn_list = _dedup_domain_patterns(cn_cdn_doms)

    media_doms: set[str] = {
        "+.fxnetworks.com",
        "+.max.com",
        "+.amazonvideo.com",
        "+.bilibili.tv",
        "+.niconico.jp",
        "+.nicovideo.jp",
        "+.twitch.tv",
        "+.ttvnw.net",
        "+.crunchyroll.com",
        "+.soundcloud.com",
    }
    for mk in ("mc_netflix", "mc_disney", "mc_spotify", "mc_hbo", "mc_hulu", "mc_primevideo", "mc_bahamut"):
        for l in raw[mk].splitlines():
            s = l.strip().lower()
            if s and not s.startswith("#"):
                media_doms.add(s)
    media_extra_list = _dedup_domain_patterns(media_doms)

    overseas_apps_list = _dedup_domain_patterns({
        "+.notion.so",
        "+.notion.site",
        "+.figma.com",
        "+.1password.com",
        "+.bitwarden.com",
        "+.raycast.com",
        "+.linear.app",
        "+.vercel.com",
        "+.supabase.com",
        "+.grammarly.com",
        "+.deepl.com",
        "+.duolingo.com",
        "+.obsidian.md",
        "+.tailscale.com",
        "+.ts.net",
    })

    # Merged Ads + HTTPDNS + PCDN (AWAvenue + MetaCubeX + AdGuard CN + Cats-Team/AdRules Lite + xinggsf + HTTPDNS/PCDN)
    adg_allow: set[str] = set()
    adg_block: set[str] = set()
    dom_re = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$")
    for txt in (raw["adguard_cn"], raw["adrules_lite"], raw["xinggsf_rule"], raw["xinggsf_mv"]):
        for l in txt.splitlines():
            s = l.strip()
            if not s or s.startswith(("!", "#", "[")):
                continue
            if s.startswith("@@||"):
                d = s[4:].split("^", 1)[0].split("$", 1)[0].lower()
                if dom_re.match(d):
                    adg_allow.add(d)
            elif s.startswith("||") and "^" in s:
                d, mod = s[2:].split("^", 1)
                d = d.lower()
                if mod and not mod.startswith(("$important", "$all", "$popup", "$document")):
                    continue
                if dom_re.match(d):
                    adg_block.add(d)
            elif dom_re.match(s.lower()):
                adg_block.add(s.lower())
    adg_block -= adg_allow
    hp_tel_ex, hp_tel_sf = _parse_domain_set(httpdns_doms | pcdn_doms | set(tel_dom_list))
    merged_ads_doms: set[str] = set(ads_lines) | httpdns_doms | pcdn_doms
    for d in adg_block:
        if not _is_covered(d, True, hp_tel_ex, hp_tel_sf) and not _is_covered(d, True, prior_ex, prior_sf):
            merged_ads_doms.add("+." + d)
    ads_all_list = _dedup_domain_patterns({p.lower() for p in merged_ads_doms if p.strip()})

    # Guard against truncated or HTML error upstream payloads before touching disk
    assert len(ads_all_list) >= 5000 and len(httpdns_ips) >= 15
    assert len(tel_dom_list) >= 15
    assert len(dir_dom_list) >= 80 and len(ai_ips) >= 500
    assert len(ai_all_list) >= 200 and len(cn_direct_cdn_list) >= 150 and len(media_extra_list) >= 300 and len(overseas_apps_list) >= 10

    outputs = {
        "adblock_merged.mrs": encode_mrs_domain(ads_all_list),
        "httpdns_block_ip.mrs": encode_mrs_ipcidr(httpdns_ips),
        "telemetry_block.mrs": encode_mrs_domain(tel_dom_list),
        "sukka_direct.mrs": encode_mrs_domain(dir_dom_list),
        "ai_voice_ip.mrs": encode_mrs_ipcidr(ai_ips),
        "ai_domains.mrs": encode_mrs_domain(ai_all_list),
        "cn_direct_cdn.mrs": encode_mrs_domain(cn_direct_cdn_list),
        "streaming_media.mrs": encode_mrs_domain(media_extra_list),
        "overseas_apps.mrs": encode_mrs_domain(overseas_apps_list),
    }

    summary_lines = [
        "### Binary MRS Build Summary",
        "",
        "| File | Behavior | Entries | Compressed |",
        "| :--- | :--- | ---: | ---: |",
    ]
    total_new = 0
    for fname, blob in outputs.items():
        meta = decode_mrs_summary(blob)
        target = out_dir / fname
        target.write_bytes(blob)
        total_new += len(blob)
        summary_lines.append(f"| `{fname}` | `{meta['behavior']}` | `{meta['count']}` | `{meta['bytes']} B` |")
        print(f"Wrote {fname:18s} | {meta}")

    old_bytes = sum(len(raw[k].encode("utf-8")) for k in ("vc_httpdns", "sk_pcdn", "sk_telemetry", "sk_direct", "sk_ai_ip"))
    summary_lines.append("")
    summary_lines.append(f"- Total: `{old_bytes} B` upstream classical -> `{total_new} B` compiled `.mrs` (`{(total_new - old_bytes)/old_bytes*100:.1f}%`), stripped `{stripped_proc}` macOS `PROCESS-NAME` rules.")

    new_residuals: list[str] = []
    checks = [
        ("HTTPDNS non-domain/IP", set(httpdns_other), set()),
        ("PCDN non-domain", pcdn_other, EXPECTED_PCDN_NON_DOMAIN),
        ("Telemetry non-domain", tel_other, EXPECTED_TEL_NON_DOMAIN),
        ("Sukka keywords", dir_kw, EXPECTED_SUKKA_KEYWORDS),
        ("Sukka other", dir_other, set()),
        ("AI non-IP-CIDR", ai_other, EXPECTED_AI_NON_IP),
        ("Sukka AI non-domain", sk_ai_other, EXPECTED_SK_AI_NON_DOMAIN),
    ]
    for label, current, expected in checks:
        added = sorted(current - expected)
        if added:
            new_residuals.append(f"{label}: {added}")

    if new_residuals:
        summary_lines.append("")
        summary_lines.append("> [!WARNING]")
        summary_lines.append("> Upstream added new non-MRS rules requiring inline review in `zhouxingxing.yaml`:")
        for item in new_residuals:
            summary_lines.append(f"> - {item}")
            print(f"WARNING new residual: {item}", file=sys.stderr)
    else:
        summary_lines.append("- Residual non-MRS rules: `0` new additions (100% matched inline gates).")

    if summary_file is not None:
        summary_file.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    if residual_flag is not None:
        residual_flag.write_text("OK\n" if not new_residuals else "\n".join(new_residuals) + "\n", encoding="utf-8")

    if strict_residuals and new_residuals:
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile and deduplicate binary MRS rulesets.")
    parser.add_argument("--out-dir", type=pathlib.Path, default=OUT_DIR)
    parser.add_argument("--summary-file", type=pathlib.Path, default=None)
    parser.add_argument("--residual-flag", type=pathlib.Path, default=None)
    parser.add_argument("--strict-residuals", action="store_true")
    args = parser.parse_args()
    return build_all(args.out_dir, args.summary_file, args.residual_flag, args.strict_residuals)


if __name__ == "__main__":
    raise SystemExit(main())
