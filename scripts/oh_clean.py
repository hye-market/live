#!/usr/bin/env python3
"""혜마켓 라이브(미니몰) 화면 다듬기 — 빌드된 index.html 에 덧씌워요 (여러 번 돌려도 같은 결과)
  python3 scripts/oh_clean.py index.html
- 처음 보는 손님은 밝은 화면(심플·깔끔): 흰 바탕, 검정 버튼, 분홍 네온·그라데이션 줄이기 (🌙 버튼으로 어두운 화면 그대로 가능)
- 위쪽에 틱톡 링크 (live_settings.tiktok_url), 관리 화면 「설정」에 틱톡 칸
"""
import sys, re
f = sys.argv[1]; s = open(f, encoding="utf-8").read(); n0 = s
def rep(a, b, must=True):
    global s
    if b in s and a not in s: return
    if a not in s:
        if must: sys.exit(f"[실패] 못 찾음: {a[:80]}")
        return
    s = s.replace(a, b, 1)
# 1) 처음 기본 = 밝은 화면
rep('localStorage.getItem("hye-live-theme") || "dark"', 'localStorage.getItem("hye-live-theme") || "light"')
rep('<meta name="theme-color" content="#0b1020" />', '<meta name="theme-color" content="#ffffff" />')
rep('return e==="light"||e==="system"?e:"dark"}catch{return"dark"}}', 'return e==="dark"||e==="system"?e:"light"}catch{return"light"}}')
# 2) 틱톡 링크 (위쪽 YouTube 옆) + 관리 설정 칸
rep('children:"YouTube"}),(r==null?void 0:r.instagram_url)', 'children:"YouTube"}),(r==null?void 0:r.tiktok_url)&&m.jsx("a",{href:r.tiktok_url,target:"_blank",rel:"noreferrer",className:"chip bg-white/10",children:"TikTok"}),(r==null?void 0:r.instagram_url)')
rep('{key:"youtube_url",label:"유튜브 채널",half:!0},{key:"instagram_url",label:"인스타그램",half:!0}', '{key:"youtube_url",label:"유튜브 채널",half:!0},{key:"tiktok_url",label:"틱톡",half:!0,ph:"https://www.tiktok.com/@아이디"},{key:"instagram_url",label:"인스타그램",half:!0}')
# 3) 심플·깔끔 스타일
CSS = """<style id="oh-clean">
[data-theme=light]{--c-bg:250 250 250;--c-panel:255 255 255;--c-line:231 231 235;--c-muted:113 113 122;--c-fg:24 24 27;--c-brand-soft:24 24 27;--c-mint:22 163 74;--c-mint-soft:21 128 61;--c-warn:180 120 30}
[data-theme=light] .bg-brand{background-color:#18181b!important}
[data-theme=light] .text-brand{color:#18181b!important}
[data-theme=light] .border-brand{border-color:#18181b!important}
[data-theme=light] .bg-brand\\/10,[data-theme=light] .bg-brand\\/15,[data-theme=light] .bg-brand\\/20{background-color:rgba(24,24,27,.06)!important}
[data-theme=light] .border-brand\\/50{border-color:rgba(24,24,27,.3)!important}
[data-theme=light] .chip.bg-white\\/10{background:#f4f4f5!important;color:#18181b;border:1px solid #e4e4e7}
:root .bg-brand{background-color:#e9789a}:root .text-brand{color:#f2a5bd}:root .border-brand{border-color:#e9789a}
.bg-gradient-to-br{background-image:linear-gradient(150deg,#3f3f46,#18181b)!important}
[data-theme=light] .bg-gradient-to-br{background-image:linear-gradient(150deg,#f4f4f5,#e4e4e7)!important}
[class*="shadow-"]{box-shadow:0 1px 2px rgba(0,0,0,.06)!important}
.rounded-3xl{border-radius:18px!important}
[data-theme=light] body{background:#fafafa}
[data-theme=light] .bg-gradient-to-t .text-brand-soft,[data-theme=light] .bg-gradient-to-t .text-brand{color:#fff!important;opacity:.9}
</style>
"""
if 'id="oh-clean"' in s: s = re.sub(r'<style id="oh-clean">[\s\S]*?</style>\n', CSS, s, count=1)
else:
    i = s.rfind('</head>'); s = s[:i] + CSS + s[i:]   # 마지막 </head> (앞쪽 JS 안에도 같은 글자가 있어요)
if s != n0: open(f, "w", encoding="utf-8").write(s); print("적용:", f)
else: print("이미 적용됨:", f)
