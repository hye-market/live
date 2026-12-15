#!/usr/bin/env python3
"""미니몰 전체 디자인 다듬기 (2026-12-15 혜: 「전문가적으로, 촌스러워!」) — 맨 마지막에 돌려요
  python3 scripts/oh_pro.py index.html      (여러 번 돌려도 같은 결과)
- 차분한 커머스 디자인: 흰 바탕·검정 버튼·옅은 선, 분홍·민트·그라데이션·그림자 걷어내기
- Pretendard 글꼴 실제로 불러오기(필요한 글자만 받는 판), 숫자는 같은 너비
- 아래 메뉴 이모지(🧾🔍💬👤) → 선 아이콘, 버튼·칩·카드 모서리 통일, 「HAVE A GOODDAY」 등 장식 줄이기
- 어두운 화면(🌙)도 같은 규칙(흰 버튼)
"""
import sys, re
f = sys.argv[1]; s = open(f, encoding="utf-8").read(); n0 = s

def rep(a, b, n=1):
    global s
    if b in s and a not in s: return
    if s.count(a) != n: sys.exit(f"[실패] {n}군데에서 못 찾음({s.count(a)}): {a[:90]}")
    s = s.replace(a, b)

# 1) 아래 메뉴 아이콘 (선 아이콘)
ICO = r'''function OhNavIco({k}){const P={"/":"M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z","/lookup":"M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6","/search":"M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zm9 16-4.2-4.2","/chat":"M4 5h16v11H8l-4 4z","/my":"M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm-8 9a8 8 0 0 1 16 0"};return m.jsx("svg",{viewBox:"0 0 24 24",width:22,height:22,fill:"none",stroke:"currentColor",strokeWidth:1.7,strokeLinecap:"round",strokeLinejoin:"round",children:m.jsx("path",{d:P[k]||P["/"]})})}'''
if "function OhNavIco(" not in s:
    rep('function Xl({children:e,header:t})', ICO + 'function Xl({children:e,header:t})')
rep('m.jsx("span",{className:"text-lg leading-none",children:r.icon})', 'm.jsx("span",{className:"oh-ni",children:m.jsx(OhNavIco,{k:r.to})})')

# 2) 장식 이모지 줄이기
rep('"💬 1:1 문의"', '"1:1 문의"', n=2)

# 3) 글꼴: Pretendard (필요한 글자만 받는 판)
FONT = '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin /><link id="oh-font" rel="stylesheet" media="print" onload="this.media=\'all\'" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />\n'
if 'id="oh-font"' not in s:
    i = s.find('<title>'); s = s[:i] + FONT + "    " + s[i:]

CSS = """<style id="oh-pro">
html{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
body,button,input,select,textarea{font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif!important;letter-spacing:-.01em}
[data-theme=light]{--c-bg:246 246 247;--c-panel:255 255 255;--c-line:234 234 236;--c-muted:122 122 130;--c-fg:17 17 17;--c-brand-soft:17 17 17;--c-mint:21 128 61;--c-mint-soft:21 128 61;--c-warn:180 83 9}
[data-theme=light] body{background:#fff}
[data-theme=light] .bg-bg\\/90,[data-theme=light] .bg-bg\\/95{background-color:rgba(255,255,255,.92)!important}
.font-extrabold{font-weight:700!important;letter-spacing:-.02em}
h1,h2,h3{letter-spacing:-.025em}
.tabular,b,strong{font-variant-numeric:tabular-nums}
/* 버튼: 검정 기본 · 흰 테두리 보조 · 모서리 12px */
.btn,.btn-brand,.btn-ghost,.btn-mint{border-radius:12px!important;font-weight:600!important;box-shadow:none!important;transition:background-color .15s,opacity .15s,border-color .15s}
.btn-sm{border-radius:10px!important}
[data-theme=light] .btn-brand{background:#111!important;color:#fff!important}
[data-theme=light] .btn-brand:hover{background:#2b2b2e!important}
[data-theme=light] .btn-ghost{background:#fff!important;border:1px solid #e4e4e7!important;color:#111!important}
[data-theme=light] .btn-ghost:hover{background:#f6f6f7!important}
[data-theme=light] .btn-mint{background:#15803d!important;color:#fff!important}
[data-theme=dark] .btn-brand{background:#fafafa!important;color:#111!important}
.btn-brand:disabled,.btn:disabled{opacity:.35!important}
[data-theme=light] .bg-brand{background-color:#111!important;color:#fff}
[data-theme=light] .bg-brand\\/20,[data-theme=light] .bg-brand\\/15,[data-theme=light] .bg-brand\\/10{background-color:#f4f4f5!important;color:#111!important}
/* 입력칸 */
.input{border-radius:12px!important;min-height:46px;font-size:15px!important;transition:border-color .15s,box-shadow .15s}
[data-theme=light] .input{background:#fff!important;border-color:#e4e4e7!important}
.input:focus{outline:none;border-color:rgb(var(--c-fg))!important;box-shadow:0 0 0 3px rgba(17,17,17,.06)!important}
.input::placeholder{color:#a1a1aa}
.label{font-size:12px!important;letter-spacing:0!important;font-weight:600!important;color:rgb(var(--c-fg))!important;opacity:.75}
/* 카드·칩 */
.card{border-radius:16px!important;box-shadow:none!important}
[data-theme=light] .card{border-color:#ececee!important}
.rounded-3xl{border-radius:16px!important}.rounded-2xl{border-radius:14px!important}
.chip{border-radius:6px!important;font-weight:600!important;letter-spacing:0}
[data-theme=light] .chip.bg-white\\/10{background:#fff!important;border:1px solid #e4e4e7!important;color:#3f3f46!important}
[class*="shadow-"]{box-shadow:none!important}
[data-theme=light] .shadow-xl{box-shadow:0 8px 24px rgba(0,0,0,.12)!important}
/* 표지 없는 방송·상품: 그라데이션 대신 차분한 짙은 회색 */
.bg-gradient-to-br{background-image:none!important;background-color:#26262a!important}
[data-theme=light] .bg-gradient-to-br{background-color:#ececee!important;color:#52525b}
.bg-gradient-to-br span{letter-spacing:.3em!important;font-weight:600!important;font-size:.8rem!important;opacity:.7}
/* 글자 색: 분홍·민트 걷어내기 */
[data-theme=light] .text-brand-soft,[data-theme=light] .text-brand{color:#111!important}
[data-theme=light] .text-mint,[data-theme=light] .text-mint\\/70{color:#15803d!important}
.tracking-widest.text-mint\\/70{color:rgb(var(--c-muted))!important;letter-spacing:.2em!important;font-size:10px}
[data-theme=light] .bg-mint\\/10,[data-theme=light] .bg-mint\\/15,[data-theme=light] .bg-mint\\/20{background-color:#f4f4f5!important}
[data-theme=light] .border-mint\\/40{border-color:#e4e4e7!important}
[data-theme=light] .accent-\\[\\#ff4f9a\\]{accent-color:#111}
/* 아래 메뉴 */
.oh-ni{display:grid;place-items:center;height:24px}
nav.fixed a{font-weight:500!important;font-size:10.5px!important}
[data-theme=light] nav.fixed{background:rgba(255,255,255,.96)!important;border-color:#ececee!important}
[data-theme=light] nav.fixed .text-brand{color:#111!important}
[data-theme=light] nav.fixed .text-muted{color:#a1a1aa!important}
/* LIVE 표시 */
.bg-live{background-color:#ff3b30!important}
.animate-pulse.rounded-full{animation-duration:1.6s}
/* 오더혜 로고 */
.ohlogo{border-width:1px!important;border-radius:7px!important;font-weight:800!important;font-size:12.5px!important;padding:4px 7px!important}
.ohlogo b{color:inherit!important;opacity:.55}
/* 알림·안내 */
[data-theme=light] .bg-live\\/15{background-color:rgba(255,59,48,.08)!important}
[data-theme=light] .bg-warn\\/15{background-color:rgba(245,158,11,.12)!important}
.border-dashed{border-style:dashed!important;border-color:#e4e4e7!important}
</style>
"""
if 'id="oh-pro"' in s: s = re.sub(r'<style id="oh-pro">[\s\S]*?</style>\n', lambda _m: CSS, s, count=1)
else:
    i = s.rfind('</head>'); s = s[:i] + CSS + s[i:]

if s != n0: open(f, "w", encoding="utf-8").write(s); print("적용:", f)
else: print("이미 적용됨:", f)
