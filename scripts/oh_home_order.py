#!/usr/bin/env python3
"""미니몰 홈 「① 주문하기」(닉네임 → 상품 담기 → 배송지 → 입금 캡처 제출) + 셀러 스튜디오 종료 라이브 삭제
빌드된 index.html 에 덧씌워요 (여러 번 돌려도 같은 결과):  python3 scripts/oh_home_order.py index.html

서버(live-order, 2026-12-15 적용): live_rooms.hidden_at · live_orders.proof_path/proof_at ·
비공개 저장소 live-proof(손님은 올리기만, 셀러만 보기) · live_attach_proof(주문, 기기, 경로)

- 홈: 라이브 화면(맨 위 슬라이드) 바로 아래 「① 주문하기」 카드.
  닉네임 입력 → 지금 방송(또는 다시보기 주문을 받는 끝난 방송)의 상품 목록에서 수량·옵션 골라 「담기」
  → 「○○님의 정산 대기 상품」(✕로 빼기, 합계·배송비) → 「② 배송지 작성」(한 번 넣으면 이 기기에 저장)
  → 「③ 입금 안내 및 캡처 첨부」(계좌 복사, 입금 캡처 사진 필수) → 「주문 및 입금확인 제출하기」.
  장바구니는 방송 화면 장바구니와 같아요(어느 쪽에서 담아도 함께 보여요). 주문 이름 = 닉네임(오더혜로 가져올 때 고객 이름).
- 셀러 스튜디오: 「내 라이브」 목록의 끝난 방송에 「🗑 삭제」. 방송 화면 아래 「이 방송 삭제」도 같은 규칙.
  주문이 없으면 완전히 지우고, 주문이 있으면 목록·홈에서만 숨겨요(주문은 주문관리·오더혜 가져오기에 그대로).
- 주문관리 주문 창에 손님이 올린 「📎 입금 캡처」 사진.
"""
import sys, re
f = sys.argv[1]; s = open(f, encoding="utf-8").read(); n0 = s

def rep(a, b):
    global s
    if b in s and a not in s: return
    if s.count(a) != 1: sys.exit(f"[실패] 한 군데에서 못 찾음({s.count(a)}): {a[:90]}")
    s = s.replace(a, b, 1)

JS = r'''/*oh-home-order*/
function ohRoomFor(rs){const now=Date.now();return rs.find(r=>r.status==="live")||rs.find(r=>r.status==="ended"&&r.accept_after_end&&r.ended_at&&now-new Date(r.ended_at).getTime()<864e5)||null}
async function ohShrink(file){try{if(!/^image\//.test(file.type)||file.type==="image/gif")return file;const url=URL.createObjectURL(file);const img=await new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src=url});const k=Math.min(1,1600/Math.max(img.naturalWidth,img.naturalHeight));const c=document.createElement("canvas");c.width=Math.round(img.naturalWidth*k);c.height=Math.round(img.naturalHeight*k);c.getContext("2d").drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(url);const b=await new Promise(ok=>c.toBlob(ok,"image/jpeg",.85));return b&&b.size<file.size?new File([b],"proof.jpg",{type:"image/jpeg"}):file}catch{return file}}
async function ohUploadProof(shop,file){const f2=await ohShrink(file);const ext=f2.type==="image/jpeg"?"jpg":((f2.name.split(".").pop()||"jpg").toLowerCase().replace(/[^a-z0-9]/g,"")||"jpg");const path=`${shop}/proof/${Date.now()}-${Math.random().toString(36).slice(2,10)}.${ext}`;const{error}=await Ce.storage.from("live-proof").upload(path,f2,{contentType:f2.type||"image/jpeg"});if(error)throw error;return path}
async function ohDeleteRoom(room,say){const msg=say||(t=>alert(t));if(room.status==="live"){msg("방송 중에는 지울 수 없어요. 먼저 「■ 방송 종료」를 눌러 주세요");return!1}const{count:n,error:e1}=await Ce.from("live_orders").select("id",{count:"exact",head:!0}).eq("room_id",room.id);if(e1){msg(Bt(e1));return!1}if(n){if(!confirm(`「${room.title}」을(를) 목록에서 지울까요?\n주문 ${n}건은 주문관리에 그대로 남아요.`))return!1;const{error:e2}=await Ce.from("live_rooms").update({hidden_at:new Date().toISOString(),status:room.status==="scheduled"?"ended":room.status}).eq("id",room.id);if(e2){msg(Bt(e2));return!1}msg("방송을 목록에서 지웠어요 (주문은 그대로)");return!0}if(!confirm(`「${room.title}」을(를) 지울까요? 상품·채팅도 함께 지워져요.`))return!1;const{error:e3}=await Ce.from("live_rooms").delete().eq("id",room.id);if(e3){if(e3.code==="23503"){await Ce.from("live_rooms").update({hidden_at:new Date().toISOString()}).eq("id",room.id);msg("주문이 있어 목록에서만 지웠어요 (주문은 그대로)");return!0}msg(Bt(e3));return!1}msg("방송을 지웠어요");return!0}
function OhDelRoom({room}){const[b,sb]=D.useState(!1);return m.jsx("button",{type:"button",disabled:b,onClick:async ev=>{ev.preventDefault(),ev.stopPropagation(),sb(!0),await ohDeleteRoom(room),sb(!1)},className:"oho-del",title:"끝난 방송 지우기",children:b?"…":"🗑 삭제"})}
function OhProof({path}){const[u,su]=D.useState("");D.useEffect(()=>{let ok=!0;Ce.storage.from("live-proof").createSignedUrl(path,3600).then(({data})=>{ok&&data&&su(data.signedUrl)});return()=>{ok=!1}},[path]);return m.jsxs("div",{className:"oho-proofv",children:[m.jsx("p",{className:"label",children:"📎 손님이 올린 입금 캡처"}),u?m.jsx("a",{href:u,target:"_blank",rel:"noreferrer",children:m.jsx("img",{src:u,alt:"입금 캡처"})}):m.jsx("p",{className:"text-xs text-muted",children:"불러오는 중…"})]})}
function OhStep({n,title,sub,right,children}){return m.jsxs("section",{className:"card oho-card",children:[m.jsxs("div",{className:"oho-hd",children:[m.jsx("span",{className:"oho-no",children:n}),m.jsx("h3",{children:title}),right&&m.jsx("span",{className:"oho-right",children:right})]}),sub&&m.jsx("p",{className:"oho-sub",children:sub}),children]})}
function OhHomeOrder({rooms,settings,toast}){
const room=D.useMemo(()=>ohRoomFor(rooms),[rooms]);
const[nick,setNick]=D.useState(()=>_w()),[who,setWho]=D.useState(""),[prods,setProds]=D.useState([]),[qty,setQty]=D.useState({}),[opt,setOpt]=D.useState({});
const cart=oA(room?room.id:"");
const[pf,setPf]=D.useState(wl),[memo,setMemo]=D.useState(""),[file,setFile]=D.useState(null),[prev,setPrev]=D.useState(""),[busy,setBusy]=D.useState(!1),[err,setErr]=D.useState(""),[done,setDone]=D.useState(null);
const listRef=D.useRef(null);
const load=D.useCallback(async()=>{if(!room)return;const{data}=await Ce.from("live_products").select("*").eq("room_id",room.id).order("sort",{ascending:!1}).order("created_at",{ascending:!1});setProds(data??[])},[room&&room.id]);
D.useEffect(()=>{if(!room||!who)return;load();const ch=Ce.channel("oho-p-"+room.id+Math.random().toString(36).slice(2)).on("postgres_changes",{event:"*",schema:"public",table:"live_products",filter:`room_id=eq.${room.id}`},()=>load()).subscribe();return()=>{Ce.removeChannel(ch)}},[room&&room.id,who,load]);
D.useEffect(()=>()=>{prev&&URL.revokeObjectURL(prev)},[prev]);
const left=p=>p.stock>0?Math.max(0,p.stock-p.sold):null,soldout=p=>p.stock>0&&p.sold>=p.stock;
const items=cart.items.filter(i=>prods.some(p=>p.id===i.product_id));
const sum=yw(items,prods),ship=settings&&items.length?settings.free_shipping_over>0&&sum>=settings.free_shipping_over?0:Number(settings.shipping_fee)||0:0;
const go=ev=>{ev.preventDefault();const v=nick.trim();if(!v)return toast("틱톡·유튜브 닉네임을 입력해 주세요");if(!room)return toast("지금 주문 받는 방송이 없어요");setWho(v.slice(0,20)),ww(v.slice(0,20)),setTimeout(()=>{var x;(x=listRef.current)==null||x.scrollIntoView({behavior:"smooth",block:"start"})},80)};
const add=p=>{if(soldout(p))return toast("품절된 상품이에요");const os=yl(p),o=os.length>1?opt[p.id]||"":os[0]||"";if(os.length>1&&!o)return toast("옵션을 골라 주세요");const q=qty[p.id]||1;cart.add(p.id,o,q),setQty({...qty,[p.id]:1}),toast(`🛒 ${p.number}번 ${q}개 담았어요`)};
const fld=k=>e=>setPf({...pf,[k]:e.target.value});
const pick=e=>{const f0=e.target.files&&e.target.files[0];e.target.value="";if(!f0)return;if(!/^image\//.test(f0.type)&&!/\.(heic|heif|jpe?g|png|webp)$/i.test(f0.name))return toast("사진(이미지) 파일만 올릴 수 있어요");setFile(f0),setPrev(URL.createObjectURL(f0)),setErr("")};
const addr=async()=>{try{const a=await dA();a&&setPf(x=>({...x,zipcode:a.zipcode,address:a.address}))}catch(e){setErr(Bt(e))}};
const submit=async()=>{if(!room)return;if(!items.length)return setErr("담은 상품이 없어요. 위에서 상품을 담아 주세요");if(!pf.name.trim())return setErr("수령인 성함을 입력해 주세요");if(Ti(pf.phone).length<10)return setErr("연락처를 확인해 주세요");if(!pf.address.trim())return setErr("배송지 주소를 입력해 주세요");if(!file)return setErr("입금내역 캡처 이미지를 먼저 첨부해 주세요");setBusy(!0),setErr("");let path="";try{path=await ohUploadProof(room.shop_id||Dn,file)}catch(e){setBusy(!1);return setErr("캡처를 올리지 못했어요: "+Bt(e))}const dev=vl(),rn=pf.name.trim(),mm=("받는 분 "+rn+(memo.trim()?" · "+memo.trim():"")).slice(0,100);const{data:o,error:e1}=await KC({room_id:room.id,name:who,phone:pf.phone,zipcode:pf.zipcode,address:pf.address.trim(),address_detail:pf.address_detail.trim(),depositor:(pf.depositor||"").trim()||rn,memo:mm,device_id:dev,items});if(e1){setBusy(!1);return setErr(Bt(e1))}const{error:e2}=await Ce.rpc("live_attach_proof",{p_order:o.id,p_device:dev,p_path:path});setBusy(!1),sA({...pf,phone:Ss(pf.phone)}),cart.clear(),setFile(null),setPrev(""),setMemo(""),e2&&toast("주문은 접수됐어요. 캡처 연결이 안 됐으니 셀러에게 캡처를 보내 주세요"),setDone(o)};
const acct=tp(settings);
return m.jsxs("div",{className:"oho",children:[
m.jsx(OhStep,{n:"1",title:"주문하기",sub:room?"방송 중 댓글로 주문하신 닉네임을 입력해 주세요.":"지금 주문 받는 방송이 없어요. 방송이 시작되면 여기서 바로 주문할 수 있어요.",right:room&&room.status!=="live"?"다시보기 주문":null,children:m.jsxs("form",{onSubmit:go,className:"oho-row",children:[m.jsx("input",{value:nick,onChange:e=>setNick(e.target.value),maxLength:20,placeholder:"틱톡 or 유튜브 닉네임을 입력하세요",className:"input oho-grow",disabled:!room,enterKeyHint:"go"}),m.jsx("button",{className:"btn-brand oho-go",disabled:!room,children:who?"다시 찾기":"주문하기"})]})}),
room&&who&&m.jsxs("section",{ref:listRef,className:"card oho-card",children:[
m.jsxs("div",{className:"oho-lh",children:[m.jsxs("b",{children:["등록된 라이브 상품 (",prods.length,"개)"]}),m.jsxs("span",{className:"oho-me",children:[who,"님 주문 선택"]})]}),
prods.length===0?m.jsx(Zr,{children:"아직 등록된 상품이 없어요. 잠시 후 다시 봐 주세요."}):m.jsx("div",{className:"oho-grid",children:prods.map(p=>{const os=yl(p),q=qty[p.id]||1,lf=left(p),so=soldout(p);return m.jsxs("div",{className:`oho-pc${so?" so":""}`,children:[m.jsxs("div",{className:"oho-img",children:[p.image_url?m.jsx("img",{src:p.image_url,alt:"",loading:"lazy"}):m.jsx("span",{children:p.number}),so&&m.jsx("i",{children:"품절"})]}),m.jsxs("div",{className:"oho-pb",children:[m.jsxs("p",{className:"oho-pn",children:[p.number,"번 ",p.name]}),m.jsxs("div",{className:"oho-pp",children:[m.jsx("b",{children:We(p.price)}),lf!==null&&m.jsxs("span",{children:["재고 ",lf]})]}),os.length>1&&m.jsxs("select",{value:opt[p.id]||"",onChange:e=>setOpt({...opt,[p.id]:e.target.value}),className:"input oho-opt",children:[m.jsx("option",{value:"",children:"옵션 선택"}),os.map(o=>m.jsx("option",{children:o},o))]}),m.jsxs("div",{className:"oho-buy",children:[m.jsxs("div",{className:"oho-q",children:[m.jsx("button",{type:"button",onClick:()=>setQty({...qty,[p.id]:Math.max(1,q-1)}),children:"−"}),m.jsx("b",{children:q}),m.jsx("button",{type:"button",onClick:()=>setQty({...qty,[p.id]:Math.min(lf===null?99:Math.max(1,lf),99,q+1)}),children:"+"})]}),m.jsx("button",{type:"button",disabled:so,onClick:()=>add(p),className:"btn-brand oho-add",children:so?"품절":"담기"})]})]})]},p.id)})}),
m.jsxs("div",{className:"oho-cart",children:[m.jsxs("div",{className:"oho-lh",children:[m.jsxs("b",{children:[m.jsx("em",{children:who}),"님의 정산 대기 상품 (",items.length,"건)"]}),m.jsx("span",{className:"oho-me2",children:"아래에서 배송지·입금캡처 제출"})]}),items.length===0?m.jsx(Zr,{children:"위 상품에서 「담기」를 누르면 여기에 모여요."}):m.jsx("ul",{className:"oho-cl",children:cart.items.map((it,ix)=>{const p=prods.find(x=>x.id===it.product_id);return p?m.jsxs("li",{children:[m.jsx(_l,{p,size:"size-12"}),m.jsxs("div",{className:"oho-ci",children:[m.jsx("span",{className:"oho-wait",children:"입금대기"}),m.jsxs("p",{className:"oho-pn",children:[p.number,"번 ",p.name]}),m.jsxs("p",{className:"oho-ov",children:["옵션/수량: ",it.option?it.option+" · ":"",it.quantity,"개"]})]}),m.jsx("b",{className:"oho-cp",children:We(p.price*it.quantity)}),m.jsx("button",{type:"button",className:"oho-x","aria-label":"빼기",onClick:()=>cart.setQty(ix,0),children:"✕"})]},ix):null})}),items.length>0&&m.jsxs("div",{className:"oho-sum",children:[m.jsxs("p",{children:[m.jsx("span",{children:"상품 합계 금액"}),m.jsx("span",{children:We(sum)})]}),m.jsxs("p",{children:[m.jsx("span",{children:"배송비"}),m.jsx("span",{children:ship?We(ship):"무료"})]}),m.jsxs("p",{className:"oho-tot",children:[m.jsx("span",{children:"총 입금하실 금액"}),m.jsx("b",{children:We(sum+ship)})]}),m.jsx("small",{children:"같은 방송에서 더 주문하면 같은 주문서에 합쳐지고 배송비는 한 번만 붙어요."})]})]})]}),
room&&who&&m.jsx(OhStep,{n:"2",title:"배송지 작성",right:"1회 입력 시 자동 저장",sub:"최초 1회만 입력하시면 다음 방송 주문부터 자동으로 불러옵니다.",children:m.jsxs("div",{className:"oho-form",children:[m.jsx("label",{className:"label",children:["수령인 성함 ",m.jsx("i",{children:"*"})]}),m.jsx("input",{value:pf.name,onChange:fld("name"),maxLength:20,placeholder:"받으시는 분 성함을 입력하세요",className:"input",autoComplete:"name"}),m.jsx("label",{className:"label",children:["연락처 ",m.jsx("i",{children:"*"})]}),m.jsx("input",{value:pf.phone,onChange:fld("phone"),onBlur:()=>setPf(x=>({...x,phone:Ss(x.phone)})),inputMode:"tel",placeholder:"010-0000-0000 (숫자만 입력해도 자동 변환)",className:"input",autoComplete:"tel"}),m.jsx("label",{className:"label",children:["배송지 주소 ",m.jsx("i",{children:"*"})]}),m.jsxs("div",{className:"oho-row",children:[m.jsx("input",{value:pf.address,onChange:fld("address"),placeholder:"기본주소 (시/군/구, 도로명 또는 지번)",className:"input oho-grow",autoComplete:"street-address"}),m.jsx("button",{type:"button",onClick:addr,className:"btn-ghost oho-srch",children:"주소 검색"})]}),m.jsx("input",{value:pf.address_detail,onChange:fld("address_detail"),placeholder:"상세주소 (동, 호수 등)",className:"input"}),m.jsx("label",{className:"label",children:"배송 요청사항 (선택)"}),m.jsx("input",{value:memo,onChange:e=>setMemo(e.target.value),maxLength:80,placeholder:"예: 문 앞에 놓아주세요 / 부재 시 경비실에 맡겨주세요",className:"input"})]})}),
room&&who&&m.jsxs(OhStep,{n:"3",title:"입금 안내 및 캡처 첨부",sub:"아래 계좌로 입금 후 입금확인 캡처 이미지를 첨부해 주세요.",children:[m.jsxs("div",{className:"oho-bank",children:[m.jsx("p",{className:"oho-bt",children:"💳 무통장 입금 전용 계좌"}),acct?m.jsxs("div",{className:"oho-acc",children:[m.jsxs("div",{children:[m.jsxs("small",{children:[settings.bank_name," (예금주: ",settings.bank_holder,")"]}),m.jsx("b",{children:settings.bank_account})]}),m.jsx("button",{type:"button",className:"oho-copy",onClick:async()=>{await Gl(settings.bank_account)?toast("계좌번호를 복사했어요"):toast("복사하지 못했어요. 길게 눌러 복사해 주세요")},children:"계좌번호 복사"})]}):m.jsx("p",{className:"text-sm text-muted",children:"입금 계좌는 방송에서 안내해 드려요."}),m.jsxs("div",{className:"oho-pay",children:[m.jsxs("span",{children:["총 입금하실 금액",settings&&settings.pay_deadline_text?m.jsx("small",{children:settings.pay_deadline_text}):null]}),m.jsx("b",{children:We(sum+ship)})]})]}),m.jsx("p",{className:"label oho-mt",children:["입금내역 캡처 첨부 ",m.jsx("i",{children:"*"})]}),prev?m.jsxs("div",{className:"oho-prev",children:[m.jsx("img",{src:prev,alt:"입금 캡처"}),m.jsx("button",{type:"button",className:"oho-px","aria-label":"캡처 빼기",onClick:()=>{setFile(null),setPrev("")},children:"✕"}),m.jsx("p",{children:"✓ 입금내역 캡처 이미지가 첨부되었습니다"})]}):m.jsxs("label",{className:"oho-drop",children:[m.jsx("input",{type:"file",accept:"image/*",onChange:pick}),m.jsx("span",{className:"oho-up",children:"⤴"}),m.jsx("b",{children:"터치하여 입금내역 캡처 선택"}),m.jsx("small",{children:"갤러리 또는 스크린샷 앨범에서 바로 선택해 주세요"})]}),!file&&m.jsx("p",{className:"oho-warn",children:"ⓘ 위 영역에서 입금내역 캡처 이미지를 먼저 첨부해 주세요."}),err&&m.jsx("p",{className:"oho-err",children:err}),m.jsx("button",{type:"button",disabled:busy||!file||!items.length,onClick:submit,className:"btn-brand oho-submit",children:busy?"제출 중…":"✓ 주문 및 입금확인 제출하기"}),m.jsxs("p",{className:"oho-note",children:["제출하면 배송·입금 확인을 위해 이름·연락처·주소·입금 캡처를 받아요. ",m.jsx("a",{href:"./privacy.html",target:"_blank",rel:"noopener",className:"underline",children:"개인정보처리방침"})]})]}),
m.jsx(vA,{order:done,settings,onClose:()=>setDone(null),toast})]})}
'''

CSS = """<style id="oh-home-order">
.oho{margin-top:1rem;display:flex;flex-direction:column;gap:.85rem}
.oho-card{padding:1.1rem 1rem;border-radius:18px}
.oho-hd{display:flex;align-items:center;gap:.6rem}
.oho-hd h3{font-size:1.15rem;font-weight:800}
.oho-no{display:grid;place-items:center;width:1.9rem;height:1.9rem;border-radius:999px;background:#e5484d;color:#fff;font-weight:800;font-size:.9rem;flex:none}
.oho-right{margin-left:auto;font-size:.72rem;font-weight:700;color:rgb(var(--c-muted))}
.oho-sub{margin:.35rem 0 .8rem 2.5rem;font-size:.85rem;color:rgb(var(--c-muted))}
.oho-row{display:flex;gap:.5rem;align-items:center}
.oho-grow{flex:1;min-width:0}
.oho-go{padding:.8rem 1.15rem;font-size:.95rem;flex:none}
.oho-lh{display:flex;align-items:baseline;justify-content:space-between;gap:.5rem;margin-bottom:.7rem}
.oho-lh b{font-size:1rem;font-weight:800}.oho-lh em{font-style:normal;color:#e5484d}
.oho-me{font-size:.8rem;font-weight:700;color:#e5484d;white-space:nowrap}
.oho-me2{font-size:.7rem;color:rgb(var(--c-muted));white-space:nowrap}
.oho-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem}
@media(min-width:720px){.oho-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.oho-pc{border:1px solid rgb(var(--c-line));border-radius:16px;overflow:hidden;background:rgb(var(--c-panel));display:flex;flex-direction:column}
.oho-pc.so{opacity:.55}
.oho-img{position:relative;aspect-ratio:1/1;background:rgb(var(--c-bg));display:grid;place-items:center;font-size:1.6rem;font-weight:800;color:rgb(var(--c-muted))}
.oho-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.oho-img i{position:absolute;inset:auto .5rem .5rem auto;font-style:normal;font-size:.72rem;background:#18181b;color:#fff;border-radius:999px;padding:.15rem .55rem}
.oho-pb{padding:.6rem .6rem .7rem;display:flex;flex-direction:column;gap:.35rem;flex:1}
.oho-pn{font-weight:800;font-size:.88rem;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.oho-pp{display:flex;justify-content:space-between;align-items:baseline}
.oho-pp b{color:#e5484d;font-weight:800}.oho-pp span{font-size:.72rem;color:rgb(var(--c-muted))}
.oho-opt{padding:.4rem .6rem!important;font-size:.8rem!important}
.oho-buy{display:flex;gap:.35rem;margin-top:auto;padding-top:.4rem;border-top:1px solid rgb(var(--c-line))}
.oho-q{display:flex;align-items:center;border:1px solid rgb(var(--c-line));border-radius:999px;background:rgb(var(--c-bg))}
.oho-q button{width:1.7rem;height:2rem;font-weight:800;color:rgb(var(--c-muted))}.oho-q b{min-width:1.1rem;text-align:center;font-size:.85rem}
.oho-add{flex:1;padding:.45rem .3rem!important;min-width:0}
.oho-cart{margin-top:1.1rem;padding-top:1rem;border-top:1px solid rgb(var(--c-line))}
.oho-cl{display:flex;flex-direction:column;gap:.5rem}
.oho-cl li{display:flex;align-items:center;gap:.6rem;padding:.6rem;border:1px solid rgba(229,72,77,.25);background:rgba(229,72,77,.05);border-radius:14px}
.oho-ci{min-width:0;flex:1}.oho-ci .oho-pn{-webkit-line-clamp:1}
.oho-wait{display:inline-block;font-size:.68rem;font-weight:800;color:#a16207;background:#fef3c7;border-radius:6px;padding:.05rem .4rem;margin-bottom:.15rem}
.oho-ov{font-size:.75rem;color:rgb(var(--c-muted))}
.oho-cp{font-weight:800;font-size:.9rem;white-space:nowrap}
.oho-x{width:1.8rem;height:1.8rem;border-radius:999px;border:1px solid rgb(var(--c-line));color:rgb(var(--c-muted));flex:none;background:rgb(var(--c-panel))}
.oho-sum{margin-top:.6rem;padding:.8rem .9rem;border-radius:14px;border:1px solid rgba(229,72,77,.25);background:rgba(229,72,77,.05);font-size:.88rem}
.oho-sum p{display:flex;justify-content:space-between;padding:.15rem 0;color:rgb(var(--c-muted))}
.oho-sum .oho-tot{border-top:1px solid rgba(229,72,77,.2);margin-top:.35rem;padding-top:.55rem;color:rgb(var(--c-fg));font-weight:800}
.oho-sum .oho-tot b,.oho-pay b{color:#e5484d;font-size:1.35rem;font-weight:800}
.oho-sum small{display:block;margin-top:.3rem;font-size:.7rem;color:rgb(var(--c-mint-soft))}
.oho-form{display:flex;flex-direction:column;gap:.45rem}
.oho-form .label{margin-top:.35rem}.label i,.oho-mt i{color:#e5484d;font-style:normal}
.oho-srch{flex:none;padding:.65rem .8rem;font-size:.8rem}
.oho-bank{border:1px solid #f5d77a;background:#fffbeb;border-radius:16px;padding:.9rem;color:#18181b}
[data-theme=dark] .oho-bank{background:rgba(250,204,21,.08);color:inherit}
.oho-bt{font-weight:800;font-size:.9rem;color:#92400e;margin-bottom:.6rem}
[data-theme=dark] .oho-bt{color:#fcd34d}
.oho-acc{display:flex;align-items:center;justify-content:space-between;gap:.5rem;background:rgb(var(--c-panel));border:1px solid rgb(var(--c-line));border-radius:12px;padding:.75rem .8rem}
.oho-acc small{display:block;font-size:.75rem;color:rgb(var(--c-muted))}.oho-acc b{font-size:min(1.05rem,4.4vw);font-weight:800;white-space:nowrap}
.oho-copy{flex:none;background:#f5c542;color:#422006;font-weight:800;font-size:.8rem;border-radius:999px;padding:.55rem .8rem}
.oho-pay{display:flex;justify-content:space-between;align-items:center;margin-top:.75rem;padding-top:.7rem;border-top:1px solid #f5d77a;font-weight:800;font-size:.88rem}
.oho-pay small{display:block;font-weight:500;font-size:.72rem;color:rgb(var(--c-muted))}
.oho-mt{margin-top:1rem}
.oho-drop{display:flex;flex-direction:column;align-items:center;gap:.35rem;margin-top:.4rem;padding:1.4rem 1rem;border:2px dashed rgb(var(--c-line));border-radius:16px;cursor:pointer;text-align:center}
.oho-drop input{position:absolute;width:1px;height:1px;opacity:0}
.oho-drop b{font-size:.95rem}.oho-drop small{font-size:.75rem;color:rgb(var(--c-muted))}
.oho-up{display:grid;place-items:center;width:2.6rem;height:2.6rem;border-radius:999px;border:1px solid rgb(var(--c-line));color:#e5484d;font-size:1.2rem}
.oho-prev{position:relative;margin-top:.4rem;border-radius:16px;overflow:hidden;background:#18181b;border:1px solid rgb(var(--c-line))}
.oho-prev img{display:block;margin:0 auto;min-height:120px;max-height:340px;max-width:100%;object-fit:contain}
.oho-prev p{background:#15803d;color:#fff;text-align:center;font-weight:700;font-size:.85rem;padding:.55rem}
.oho-px{position:absolute;top:.6rem;right:.6rem;width:2.2rem;height:2.2rem;border-radius:999px;background:#e5484d;color:#fff;font-weight:800}
.oho-warn{margin-top:.6rem;border:1px solid #f5d77a;background:#fffbeb;color:#92400e;border-radius:12px;padding:.6rem .75rem;font-size:.8rem;font-weight:700}
[data-theme=dark] .oho-warn{background:rgba(250,204,21,.08);color:#fcd34d}
.oho-err{margin-top:.6rem;border-radius:12px;padding:.6rem .75rem;font-size:.85rem;background:rgba(229,72,77,.12);color:#e5484d}
.oho-submit{width:100%;margin-top:.75rem;padding:.95rem!important;font-size:1rem!important}
.oho-submit:disabled{opacity:.45}
.oho-note{margin-top:.5rem;text-align:center;font-size:.7rem;color:rgb(var(--c-muted))}
.oho-del{position:absolute;top:.5rem;right:.5rem;font-size:.72rem;font-weight:700;border-radius:999px;padding:.25rem .6rem;border:1px solid rgb(var(--c-line));background:rgb(var(--c-panel));color:#e5484d}
.oho-proofv{margin-top:.75rem}.oho-proofv img{max-height:260px;border-radius:12px;border:1px solid rgb(var(--c-line))}
</style>
"""

# 1) 컴포넌트·도우미 (홈 슬라이드 함수 앞)
if "/*oh-home-order*/" in s:
    s = re.sub(r"/\*oh-home-order\*/[\s\S]*?(?=function rA\(\{rooms:e\}\))", lambda _m: JS.strip("\n"), s, count=1)
else:
    rep('function rA({rooms:e})', JS.strip("\n") + 'function rA({rooms:e})')
# 2) 홈: 라이브 화면(슬라이드) 바로 아래
rep('m.jsx(rA,{rooms:l})}),m.jsx(nA,{brand:p', 'm.jsx(rA,{rooms:l})}),m.jsx(OhHomeOrder,{rooms:e,settings:r,toast:n}),m.jsx(nA,{brand:p')
# 3) 숨긴(지운) 방송은 목록·홈에서 빼기
rep('.eq("shop_id",Dn).order("created_at",{ascending:!1}).limit(100)', '.eq("shop_id",Dn).is("hidden_at",null).order("created_at",{ascending:!1}).limit(100)')
# 4) 스튜디오 「내 라이브」 끝난 방송에 🗑 삭제
rep('className:"card flex gap-3 p-3 hover:border-brand/60"', 'className:"card relative flex gap-3 p-3 hover:border-brand/60"')
rep('We(c.reduce((u,f)=>u+f.total,0))]})]})]},l.id)', 'We(c.reduce((u,f)=>u+f.total,0))]})]}),l.status==="ended"&&m.jsx(OhDelRoom,{room:l})]},l.id)')
# 5) 방송 화면 「이 방송 삭제」도 같은 규칙 (주문 있으면 숨김)
rep('if(c.length)return f("주문이 있는 방송은 지울 수 없어요");confirm("이 방송을 지울까요? 상품·채팅도 함께 지워져요.")&&(await Ce.from("live_rooms").delete().eq("id",r.id),t("/studio"))',
    'await ohDeleteRoom(r,f)&&t("/studio")')
# 6) 주문관리 주문 창: 입금 캡처
rep('m.jsx("span",{className:"text-brand-soft",children:We(f.total)})]})]}),_&&m.jsxs("div",{className:"mt-2 flex gap-2"',
    'm.jsx("span",{className:"text-brand-soft",children:We(f.total)})]})]}),f.proof_path&&m.jsx(OhProof,{path:f.proof_path}),_&&m.jsxs("div",{className:"mt-2 flex gap-2"')
# 7) 스타일
if 'id="oh-home-order"' in s: s = re.sub(r'<style id="oh-home-order">[\s\S]*?</style>\n', lambda _m: CSS, s, count=1)
else:
    i = s.rfind('</head>'); s = s[:i] + CSS + s[i:]

if s != n0: open(f, "w", encoding="utf-8").write(s); print("적용:", f)
else: print("이미 적용됨:", f)
