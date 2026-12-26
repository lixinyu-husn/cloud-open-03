#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static-only triage of existing closed-source QQ group-join tools.
Runs ONLY on a disposable cloud Ubuntu runner. Samples are NEVER executed and
NEVER transferred to the Windows host. No QQ credentials are used.
"""
import hashlib, json, os, re, ssl, struct, time, urllib.parse, urllib.request
from pathlib import Path

BASE = Path("/tmp/qqgrp_closed")
BASE.mkdir(parents=True, exist_ok=True)
CTX = ssl._create_unverified_context()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"

PAGES = [
    ("易加王QQ自动加群搜群软件", "https://www.duote.com/soft/1010029.html"),
    ("白纸Robot", "https://www.jb51.net/softs/94138.html"),
    ("千鱼QQ群搜索与批量加群专家", "https://www.crsky.com/soft/24506.html"),
    ("小烤包2014QQ批量自动加群", "https://www.crsky.com/soft/70869.html"),
    ("戈壁QQ自动批量加群加好友", "https://www.crsky.com/soft/73630.html"),
    ("阿杰模拟加群软件", "https://www.crsky.com/soft/80604.html"),
    ("天缘QQ批量加群软件", "https://www.crsky.com/soft/69518.html"),
    ("十二路QQ批量加群软件", "https://www.crsky.com/soft/68622.html"),
    ("精软QQ批量加群软件", "https://www.crsky.com/soft/73765.html"),
    ("易信QQ批量加群工具", "https://www.crsky.com/soft/41050.html"),
    ("随风QQ全自动加群", "https://www.crsky.com/soft/45664.html"),
    ("小汉堡免费批量QQ加群", "https://www.crsky.com/soft/70716.html"),
    ("番薯QQ批量加群工具", "https://www.crsky.com/list/jiaqunruanjian_3.html"),
    ("QQ-SG群采集器(飞书引流)", "https://share.feijipan.com/s/eMhYUCjQ"),
    ("新版Q加群软件(飞书引流)", "https://share.feijipan.com/s/uyhXRBRh"),
]

DANGER_KEYS = ["password", "passwd", "qqlogin", "login.qq", "cookie", "token", "session",
               "cmd.exe", "powershell", "regedit", "RunOnce", "CurrentVersion\\Run",
               "svchost", "remote", "backdoor", "trojan", "keylog", "inject", "hook",
               "ransom", "encrypt", "bitcoin", "wallet", "upx", "themida", "vmp",
               "aspack", "download", "http://", "https://", "socket", "WSAStartup",
               "CreateRemoteThread", "VirtualAllocEx", "WriteProcessMemory", "GetProcAddress",
               "qq", "加群", "验证码", "打码", "群号", "采集"]

def fetch(url, timeout=20, maxbytes=3_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, r.headers, r.read(maxbytes)

def extract_links(html, base):
    out = []
    for m in re.finditer(r'''(?:href|src|data-url|url)\s*=\s*["']([^"']+)["']''', html, re.I):
        u = urllib.parse.urljoin(base, m.group(1).strip())
        if re.search(r'\.(exe|zip|rar|7z)(\?|$)', u, re.I) or re.search(r'/down/|/download|feijipan|pan\.|lanzou|123pan|quark', u, re.I):
            if u not in out:
                out.append(u)
    return out

def pe_info(b):
    if len(b) < 0x40 or b[:2] != b'MZ':
        return {"format": "NOT_MZ", "magic": b[:16].hex()}
    off = struct.unpack_from('<I', b, 0x3C)[0]
    if off + 24 > len(b) or b[off:off+4] != b'PE\x00\x00':
        return {"format": "MZ_NO_PE"}
    machine, nsec, ts = struct.unpack_from('<HHI', b, off+4)
    opt_off = off + 24
    opt_size = struct.unpack_from('<H', b, off+20)[0]
    magic = struct.unpack_from('<H', b, opt_off)[0] if opt_off+2 <= len(b) else 0
    dllchars = struct.unpack_from('<H', b, opt_off+70)[0] if opt_size >= 72 and opt_off+72 <= len(b) else 0
    secs = []
    for i in range(min(nsec, 24)):
        so = opt_off + opt_size + i*40
        if so+40 > len(b):
            break
        secs.append(b[so:so+8].rstrip(b'\x00').decode('ascii', 'replace'))
    return {"format": "PE", "machine": hex(machine), "sections": secs,
            "pe_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts)) if ts else "0",
            "aslr": bool(dllchars & 0x40), "dep": bool(dllchars & 0x100),
            "magic": hex(magic)}

def triage_bytes(name, b):
    rec = {"name": name, "size": len(b),
           "sha256": hashlib.sha256(b).hexdigest(),
           "md5": hashlib.md5(b).hexdigest()}
    rec["pe"] = pe_info(b)
    strs = [s.decode('ascii', 'ignore') for s in re.findall(rb'[\x20-\x7e]{5,}', b)]
    strs += [s.decode('utf-16le', 'ignore') for s in re.findall(rb'(?:[\x20-\x7e]\x00){4,}', b)]
    urls = sorted(set(re.findall(r'https?://[^\s\x00-\x1f"<>]{4,160}', '\n'.join(strs))))
    ips = sorted(set(re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', '\n'.join(strs))))
    hits = sorted(set(s[:160] for s in strs if any(k.lower() in s.lower() for k in DANGER_KEYS)))
    rec["urls"] = urls[:30]
    rec["urls_total"] = len(urls)
    rec["ips"] = ips[:20]
    rec["danger_key_hits"] = hits[:40]
    rec["danger_key_total"] = len(hits)
    # Packers / protectors hints
    rec["packer_hints"] = sorted(set(k for k in ("UPX", "Themida", "VMProtect", "ASPack", "MPRESS", "Enigma", "Confuser")
                                      if k.lower() in b.lower()))
    return rec

def main():
    results = []
    for title, url in PAGES:
        rec = {"tool": title, "page": url, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        print("PROBING", title, flush=True)
        try:
            st, hdr, body = fetch(url)
            rec["page_status"] = st
            text = body.decode('utf-8', 'replace')
            if 'charset=gb' in text[:2000].lower():
                try:
                    text = body.decode('gb18030', 'replace')
                except Exception:
                    pass
            links = extract_links(text, url)
            rec["candidate_links"] = links[:20]
            rec["page_title"] = (re.search(r'<title[^>]*>(.*?)</title>', text, re.I|re.S).group(1).strip()[:160]
                                 if re.search(r'<title[^>]*>(.*?)</title>', text, re.I|re.S) else "")
            rec["page_download_hints"] = [ln.strip()[:180] for ln in text.splitlines()
                                          if re.search(r'下载|down|zip|rar|exe|密码', ln, re.I)][:15]
            # Download at most 1 candidate binary (static only, NEVER execute)
            sample = None
            for lu in links[:8]:
                if not re.search(r'\.(exe|zip|rar|7z)(\?|$)', lu, re.I):
                    continue
                try:
                    s2, h2, b2 = fetch(lu, timeout=25, maxbytes=40_000_000)
                    if s2 == 200 and len(b2) > 1024:
                        sample = (lu, b2)
                        rec["sample_url"] = lu
                        rec["sample_http"] = s2
                        break
                except Exception as e:
                    rec.setdefault("sample_errors", []).append(f"{lu}: {type(e).__name__}")
            if sample:
                lu, b2 = sample
                safe = re.sub(r'[^A-Za-z0-9_.-]', '_', title)[:40]
                fp = BASE / (safe + "_" + hashlib.sha256(b2).hexdigest()[:8] + ".bin")
                fp.write_bytes(b2)
                rec["sample_local"] = str(fp)
                rec["triage"] = triage_bytes(fp.name, b2)
                # ClamAV if available
                try:
                    import shutil, subprocess
                    if shutil.which("clamscan"):
                        p = subprocess.run(["clamscan", "--no-summary", str(fp)],
                                           capture_output=True, text=True, timeout=60)
                        rec["clamav"] = (p.stdout + p.stderr)[-500:]
                    else:
                        rec["clamav"] = "not_installed"
                except Exception as e:
                    rec["clamav"] = "error:" + type(e).__name__
            else:
                rec["sample_status"] = "no_direct_binary_link_found"
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
        results.append(rec)
    out = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "closed_probe.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE", len(results), "->", out, flush=True)

if __name__ == "__main__":
    main()
