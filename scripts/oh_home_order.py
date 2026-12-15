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
    if b in s: return
    if s.count(a) != 1: sys.exit(f"[실패] 한 군데에서 못 찾음({s.count(a)}): {a[:90]}")
    s = s.replace(a, b, 1)

JS = r'''/*oh-home-order*/
function ohAlways(r){return!!r&&!!r.ended_at&&new Date(r.ended_at).getFullYear()>=2090}
function ohRoomFor(rs){const now=Date.now();return rs.find(r=>r.status==="live")||rs.find(r=>r.status==="ended"&&!ohAlways(r)&&r.accept_after_end&&r.ended_at&&now-new Date(r.ended_at).getTime()<864e5)||rs.find(r=>ohAlways(r))||null}
function OhAlwaysBtn({rooms,loading}){const go=Gi(),[b,sb]=D.useState(!1),ran=D.useRef(!1),open=async()=>{const a=rooms.find(ohAlways);if(a)return go(`/studio/room/${a.id}`);sb(!0);const t=new Date().toISOString(),{data:d,error:er}=await Ce.from("live_rooms").insert({shop_id:Dn,title:"상시 상품 (방송 없이 판매)",status:"ended",accept_after_end:!0,started_at:t,ended_at:"2099-12-31T00:00:00.000Z"}).select("id").single();sb(!1);if(er||!d)return alert(Bt(er));go(`/studio/room/${d.id}`)};D.useEffect(()=>{!loading&&!ran.current&&/[?&]alw=1/.test(location.hash)&&(ran.current=!0,open())},[loading]);return m.jsx("button",{type:"button",disabled:b,className:"btn-ghost oho-alwb",title:"방송 없이 언제든 주문받는 상품",onClick:open,children:b?"만드는 중…":"＋ 상시 상품 등록"})}
async function ohShrink(file){try{if(!/^image\//.test(file.type)||file.type==="image/gif")return file;const url=URL.createObjectURL(file);const img=await new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src=url});const k=Math.min(1,1600/Math.max(img.naturalWidth,img.naturalHeight));const c=document.createElement("canvas");c.width=Math.round(img.naturalWidth*k);c.height=Math.round(img.naturalHeight*k);c.getContext("2d").drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(url);const b=await new Promise(ok=>c.toBlob(ok,"image/jpeg",.85));return b&&b.size<file.size?new File([b],"proof.jpg",{type:"image/jpeg"}):file}catch{return file}}
async function ohUploadProof(shop,file){const f2=await ohShrink(file);const ext=f2.type==="image/jpeg"?"jpg":((f2.name.split(".").pop()||"jpg").toLowerCase().replace(/[^a-z0-9]/g,"")||"jpg");const path=`${shop}/proof/${Date.now()}-${Math.random().toString(36).slice(2,10)}.${ext}`;const{error}=await Ce.storage.from("live-proof").upload(path,f2,{contentType:f2.type||"image/jpeg"});if(error)throw error;return path}
async function ohDeleteRoom(room,say){const msg=say||(t=>alert(t));if(room.status==="live"){msg("방송 중에는 지울 수 없어요. 먼저 「■ 방송 종료」를 눌러 주세요");return!1}const{count:n,error:e1}=await Ce.from("live_orders").select("id",{count:"exact",head:!0}).eq("room_id",room.id);if(e1){msg(Bt(e1));return!1}if(n){if(!confirm(`「${room.title}」을(를) 목록에서 지울까요?\n주문 ${n}건은 주문관리에 그대로 남아요.`))return!1;const{error:e2}=await Ce.from("live_rooms").update({hidden_at:new Date().toISOString(),status:room.status==="scheduled"?"ended":room.status}).eq("id",room.id);if(e2){msg(Bt(e2));return!1}msg("방송을 목록에서 지웠어요 (주문은 그대로)");return!0}if(!confirm(`「${room.title}」을(를) 지울까요? 상품·채팅도 함께 지워져요.`))return!1;const{error:e3}=await Ce.from("live_rooms").delete().eq("id",room.id);if(e3){if(e3.code==="23503"){await Ce.from("live_rooms").update({hidden_at:new Date().toISOString()}).eq("id",room.id);msg("주문이 있어 목록에서만 지웠어요 (주문은 그대로)");return!0}msg(Bt(e3));return!1}msg("방송을 지웠어요");return!0}
function OhDelRoom({room}){const[b,sb]=D.useState(!1);return m.jsx("button",{type:"button",disabled:b,onClick:async ev=>{ev.preventDefault(),ev.stopPropagation(),sb(!0),await ohDeleteRoom(room),sb(!1)},className:"oho-del",title:"끝난 방송 지우기",children:b?"…":"🗑 삭제"})}
function OhProof({path}){const[u,su]=D.useState("");D.useEffect(()=>{let ok=!0;Ce.storage.from("live-proof").createSignedUrl(path,3600).then(({data})=>{ok&&data&&su(data.signedUrl)});return()=>{ok=!1}},[path]);return m.jsxs("div",{className:"oho-proofv",children:[m.jsx("p",{className:"label",children:"📎 손님이 올린 입금 캡처"}),u?m.jsx("a",{href:u,target:"_blank",rel:"noreferrer",children:m.jsx("img",{src:u,alt:"입금 캡처"})}):m.jsx("p",{className:"text-xs text-muted",children:"불러오는 중…"})]})}
function OhMission({settings:st}){const L=[["유튜브",st.youtube_url],["인스타그램",st.instagram_url],["틱톡",st.tiktok_url],["카카오 채널",st.inquiry_url]].filter(x=>x[1]);const fee=Number(st.shipping_fee)||0;return m.jsxs("div",{className:"oho-mis",children:[m.jsxs("p",{className:"oho-mt1",children:["무료배송 미션",fee?m.jsxs("span",{children:["미진행 시 배송비 ",We(fee)]}):null]}),m.jsx("p",{className:"oho-mtx",children:String(st.ship_mission).trim()}),L.length?m.jsx("div",{className:"oho-ml",children:L.map(([t,u])=>m.jsx("a",{href:u,target:"_blank",rel:"noopener noreferrer",children:t},t))}):null]})}
function OhStep({n,title,sub,right,children}){return m.jsxs("section",{className:"card oho-card",children:[m.jsxs("div",{className:"oho-hd",children:[m.jsx("span",{className:"oho-no",children:n}),m.jsx("h3",{children:title}),right&&m.jsx("span",{className:"oho-right",children:right})]}),sub&&m.jsx("p",{className:"oho-sub",children:sub}),children]})}
function OhHomeOrder({rooms,settings,toast}){
const room=D.useMemo(()=>ohRoomFor(rooms),[rooms]);
const[nick,setNick]=D.useState(()=>_w()),[who,setWho]=D.useState(""),[prods,setProds]=D.useState([]),[qty,setQty]=D.useState({}),[opt,setOpt]=D.useState({});
const cart=oA(room?room.id:"");
const[pf,setPf]=D.useState(wl),[memo,setMemo]=D.useState(""),[file,setFile]=D.useState(null),[prev,setPrev]=D.useState(""),[busy,setBusy]=D.useState(!1),[zoom,setZoom]=D.useState(!1),[err,setErr]=D.useState(""),[done,setDone]=D.useState(null);
const listRef=D.useRef(null);
D.useEffect(()=>{const on=!!(room&&who);document.body.classList.toggle("oho-on",on);return()=>document.body.classList.remove("oho-on")},[room&&room.id,who]);
const load=D.useCallback(async()=>{if(!room)return;const{data}=await Ce.from("live_products").select("*").eq("room_id",room.id).order("sort",{ascending:!1}).order("created_at",{ascending:!1});setProds(data??[])},[room&&room.id]);
D.useEffect(()=>{if(!room||!who)return;load();const ch=Ce.channel("oho-p-"+room.id+Math.random().toString(36).slice(2)).on("postgres_changes",{event:"*",schema:"public",table:"live_products",filter:`room_id=eq.${room.id}`},()=>load()).subscribe();return()=>{Ce.removeChannel(ch)}},[room&&room.id,who,load]);
D.useEffect(()=>()=>{prev&&URL.revokeObjectURL(prev)},[prev]);
const left=p=>p.stock>0?Math.max(0,p.stock-p.sold):null,soldout=p=>p.stock>0&&p.sold>=p.stock;
const items=cart.items.filter(i=>prods.some(p=>p.id===i.product_id));
const sum=yw(items,prods),ship=settings&&items.length?settings.free_shipping_over>0&&sum>=settings.free_shipping_over?0:Number(settings.shipping_fee)||0:0;
const go=ev=>{ev.preventDefault();const v=nick.trim();if(!v)return toast("틱톡·유튜브 닉네임을 입력해 주세요");if(!room)return toast("지금 주문 받는 방송이 없어요");setWho(v.slice(0,20)),ww(v.slice(0,20)),setTimeout(()=>{var x;(x=listRef.current)==null||x.scrollIntoView({behavior:"smooth",block:"start"})},80)};
const add=p=>{if(soldout(p))return toast("품절된 상품이에요");const os=yl(p),o=os.length>1?opt[p.id]||"":os[0]||"";if(os.length>1&&!o)return toast("옵션을 골라 주세요");const q=qty[p.id]||1;cart.add(p.id,o,q),setQty({...qty,[p.id]:1}),toast(`${p.number}번 ${q}개 담았어요`)};
const fld=k=>e=>setPf({...pf,[k]:e.target.value});
const pick=e=>{const f0=e.target.files&&e.target.files[0];e.target.value="";if(!f0)return;if(!/^image\//.test(f0.type)&&!/\.(heic|heif|jpe?g|png|webp)$/i.test(f0.name))return toast("사진(이미지) 파일만 올릴 수 있어요");setFile(f0),setPrev(URL.createObjectURL(f0)),setErr("")};
const addr=async()=>{try{const a=await dA();a&&setPf(x=>({...x,zipcode:a.zipcode,address:a.address}))}catch(e){setErr(Bt(e))}};
const submit=async()=>{if(!room)return;if(!items.length)return setErr("담은 상품이 없어요. 위에서 상품을 담아 주세요");if(!pf.name.trim())return setErr("수령인 성함을 입력해 주세요");if(Ti(pf.phone).length<10)return setErr("연락처를 확인해 주세요");if(!pf.address.trim())return setErr("배송지 주소를 입력해 주세요");if(!file)return setErr("입금내역 캡처 이미지를 먼저 첨부해 주세요");setBusy(!0),setErr("");let path="";try{path=await ohUploadProof(room.shop_id||Dn,file)}catch(e){setBusy(!1);return setErr("캡처를 올리지 못했어요: "+Bt(e))}const dev=vl(),rn=pf.name.trim(),mm=("받는 분 "+rn+(memo.trim()?" · "+memo.trim():"")).slice(0,100);const{data:o,error:e1}=await KC({room_id:room.id,name:who,phone:pf.phone,zipcode:pf.zipcode,address:pf.address.trim(),address_detail:pf.address_detail.trim(),depositor:(pf.depositor||"").trim()||rn,memo:mm,device_id:dev,items});if(e1){setBusy(!1);return setErr(Bt(e1))}const{error:e2}=await Ce.rpc("live_attach_proof",{p_order:o.id,p_device:dev,p_path:path});setBusy(!1),sA({...pf,phone:Ss(pf.phone)}),cart.clear(),setFile(null),setPrev(""),setMemo(""),e2&&toast("주문은 접수됐어요. 캡처 연결이 안 됐으니 셀러에게 캡처를 보내 주세요"),setDone(o)};
const acct=tp(settings);
return m.jsxs("div",{className:"oho",children:[
m.jsx(OhStep,{n:"1",title:"주문하기",sub:room?(ohAlways(room)?"주문하실 분의 닉네임(또는 성함)을 입력하면 판매 중인 상품이 나와요.":"방송 중 댓글로 주문하신 닉네임을 입력해 주세요."):"지금 주문 받는 방송이 없어요. 방송이 시작되면 여기서 바로 주문할 수 있어요.",right:room&&room.status!=="live"?(ohAlways(room)?"상시 판매":"다시보기 주문"):null,children:m.jsxs("form",{onSubmit:go,className:"oho-row",children:[m.jsx("input",{value:nick,onChange:e=>setNick(e.target.value),maxLength:20,placeholder:"틱톡·유튜브 닉네임",className:"input oho-grow",disabled:!room,enterKeyHint:"go"}),m.jsx("button",{className:"btn-brand oho-go",disabled:!room,children:who?"변경":"확인"})]})}),
room&&who&&m.jsxs("section",{ref:listRef,className:"card oho-card",children:[
m.jsxs("div",{className:"oho-lh",children:[m.jsxs("b",{children:[ohAlways(room)?"판매 중인 상품 (":"등록된 라이브 상품 (",prods.length,"개)"]}),m.jsxs("span",{className:"oho-me",children:[who,"님 주문 선택"]})]}),
prods.length===0?m.jsx(Zr,{children:"아직 등록된 상품이 없어요. 잠시 후 다시 봐 주세요."}):m.jsx("div",{className:"oho-grid",children:prods.map(p=>{const os=yl(p),q=qty[p.id]||1,lf=left(p),so=soldout(p);return m.jsxs("div",{className:`oho-pc${so?" so":""}`,children:[m.jsxs("div",{className:"oho-img",children:[p.image_url?m.jsx("img",{src:p.image_url,alt:"",loading:"lazy"}):m.jsx("span",{children:p.number}),so&&m.jsx("i",{children:"품절"})]}),m.jsxs("div",{className:"oho-pb",children:[m.jsxs("p",{className:"oho-pn",children:[p.number,"번 ",p.name]}),m.jsxs("div",{className:"oho-pp",children:[m.jsx("b",{children:We(p.price)}),lf!==null&&m.jsxs("span",{children:["재고 ",lf]})]}),os.length>1&&m.jsxs("select",{value:opt[p.id]||"",onChange:e=>setOpt({...opt,[p.id]:e.target.value}),className:"input oho-opt",children:[m.jsx("option",{value:"",children:"옵션 선택"}),os.map(o=>m.jsx("option",{children:o},o))]}),m.jsxs("div",{className:"oho-buy",children:[m.jsxs("div",{className:"oho-q",children:[m.jsx("button",{type:"button",onClick:()=>setQty({...qty,[p.id]:Math.max(1,q-1)}),children:"−"}),m.jsx("b",{children:q}),m.jsx("button",{type:"button",onClick:()=>setQty({...qty,[p.id]:Math.min(lf===null?99:Math.max(1,lf),99,q+1)}),children:"+"})]}),m.jsx("button",{type:"button",disabled:so,onClick:()=>add(p),className:"btn-brand oho-add",children:so?"품절":"담기"})]})]})]},p.id)})}),
m.jsxs("div",{className:"oho-cart",children:[m.jsxs("div",{className:"oho-lh",children:[m.jsxs("b",{children:[m.jsx("em",{children:who}),"님의 정산 대기 상품 (",items.length,"건)"]}),m.jsx("span",{className:"oho-me2",children:"아래에서 배송지·입금캡처 제출"})]}),items.length===0?m.jsx(Zr,{children:"위 상품에서 「담기」를 누르면 여기에 모여요."}):m.jsx("ul",{className:"oho-cl",children:cart.items.map((it,ix)=>{const p=prods.find(x=>x.id===it.product_id);return p?m.jsxs("li",{children:[m.jsx(_l,{p,size:"size-12"}),m.jsxs("div",{className:"oho-ci",children:[m.jsx("span",{className:"oho-wait",children:"입금대기"}),m.jsxs("p",{className:"oho-pn",children:[p.number,"번 ",p.name]}),m.jsxs("p",{className:"oho-ov",children:["옵션/수량: ",it.option?it.option+" · ":"",it.quantity,"개"]})]}),m.jsx("b",{className:"oho-cp",children:We(p.price*it.quantity)}),m.jsx("button",{type:"button",className:"oho-x","aria-label":"빼기",onClick:()=>cart.setQty(ix,0),children:"✕"})]},ix):null})}),items.length>0&&m.jsxs("div",{className:"oho-sum",children:[m.jsxs("p",{children:[m.jsx("span",{children:"상품 합계 금액"}),m.jsx("span",{children:We(sum)})]}),m.jsxs("p",{children:[m.jsx("span",{children:"배송비"}),m.jsx("span",{children:ship?We(ship):"무료"})]}),m.jsxs("p",{className:"oho-tot",children:[m.jsx("span",{children:"총 입금하실 금액"}),m.jsx("b",{children:We(sum+ship)})]}),m.jsx("small",{children:"같은 방송에서 더 주문하면 같은 주문서에 합쳐지고 배송비는 한 번만 붙어요."})]})]})]}),
room&&who&&m.jsx(OhStep,{n:"2",title:"배송지 작성",right:"1회 입력 시 자동 저장",sub:"최초 1회만 입력하시면 다음 방송 주문부터 자동으로 불러옵니다.",children:m.jsxs("div",{className:"oho-form",children:[m.jsx("label",{className:"label",children:["수령인 성함 ",m.jsx("i",{children:"*"})]}),m.jsx("input",{value:pf.name,onChange:fld("name"),maxLength:20,placeholder:"받으시는 분 성함을 입력하세요",className:"input",autoComplete:"name"}),m.jsx("label",{className:"label",children:["연락처 ",m.jsx("i",{children:"*"})]}),m.jsx("input",{value:pf.phone,onChange:fld("phone"),onBlur:()=>setPf(x=>({...x,phone:Ss(x.phone)})),inputMode:"tel",placeholder:"010-0000-0000 (숫자만 입력해도 자동 변환)",className:"input",autoComplete:"tel"}),m.jsx("label",{className:"label",children:["배송지 주소 ",m.jsx("i",{children:"*"})]}),m.jsxs("div",{className:"oho-row",children:[m.jsx("input",{value:pf.address,onChange:fld("address"),placeholder:"기본주소 (시/군/구, 도로명 또는 지번)",className:"input oho-grow",autoComplete:"street-address"}),m.jsx("button",{type:"button",onClick:addr,className:"btn-ghost oho-srch",children:"주소 검색"})]}),m.jsx("input",{value:pf.address_detail,onChange:fld("address_detail"),placeholder:"상세주소 (동, 호수 등)",className:"input"}),m.jsx("label",{className:"label",children:"배송 요청사항 (선택)"}),m.jsx("input",{value:memo,onChange:e=>setMemo(e.target.value),maxLength:80,placeholder:"예: 문 앞에 놓아주세요 / 부재 시 경비실에 맡겨주세요",className:"input"})]})}),
room&&who&&m.jsxs(OhStep,{n:"3",title:"입금 안내 및 캡처 첨부",sub:"아래 계좌로 입금 후 입금확인 캡처 이미지를 첨부해 주세요.",children:[settings&&String(settings.ship_mission||"").trim()&&m.jsx(OhMission,{settings}),m.jsxs("div",{className:"oho-bank",children:[m.jsx("p",{className:"oho-bt",children:"무통장 입금 계좌"}),acct?m.jsxs("div",{className:"oho-acc",children:[m.jsxs("div",{children:[m.jsxs("small",{children:[settings.bank_name," (예금주: ",settings.bank_holder,")"]}),m.jsx("b",{children:settings.bank_account})]}),m.jsx("button",{type:"button",className:"oho-copy",onClick:async()=>{await Gl(settings.bank_account)?toast("계좌번호를 복사했어요"):toast("복사하지 못했어요. 길게 눌러 복사해 주세요")},children:"계좌번호 복사"})]}):m.jsx("p",{className:"text-sm text-muted",children:"입금 계좌는 방송에서 안내해 드려요."}),m.jsxs("div",{className:"oho-pay",children:[m.jsxs("span",{children:["총 입금하실 금액",settings&&settings.pay_deadline_text?m.jsx("small",{children:settings.pay_deadline_text}):null]}),m.jsx("b",{children:We(sum+ship)})]})]}),m.jsx("p",{className:"label oho-mt",children:["입금내역 캡처 첨부 ",m.jsx("i",{children:"*"})]}),prev?m.jsxs("div",{className:"oho-prev",children:[m.jsx("img",{src:prev,alt:"입금 캡처",onClick:()=>setZoom(!0),title:"크게 보기"}),m.jsx("button",{type:"button",className:"oho-pz",onClick:()=>setZoom(!0),children:"크게 보기"}),m.jsx("button",{type:"button",className:"oho-px","aria-label":"캡처 빼기",onClick:()=>{setFile(null),setPrev(""),setZoom(!1)},children:"✕"}),m.jsx("p",{children:"입금내역 캡처가 첨부되었어요"}),zoom&&m.jsxs("div",{className:"oho-zoom",onClick:()=>setZoom(!1),children:[m.jsx("img",{src:prev,alt:"입금 캡처 크게"}),m.jsx("button",{type:"button",className:"oho-zx","aria-label":"닫기",children:"닫기"})]})]}):m.jsxs("label",{className:"oho-drop",children:[m.jsx("input",{type:"file",accept:"image/*",onChange:pick}),m.jsx("span",{className:"oho-up",children:m.jsx("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round",children:m.jsx("path",{d:"M12 16V4m0 0-5 5m5-5 5 5M4 20h16"})})}),m.jsx("b",{children:"터치하여 입금내역 캡처 선택"}),m.jsx("small",{children:"사진 보관함·사진 찍기·파일 중에서 골라 주세요"})]}),!file&&m.jsx("p",{className:"oho-warn",children:"입금 후 캡처 이미지를 첨부하면 제출할 수 있어요."}),err&&m.jsx("p",{className:"oho-err",children:err}),m.jsx("button",{type:"button",disabled:busy||!file||!items.length,onClick:submit,className:"btn-brand oho-submit",children:busy?"제출 중…":"주문 및 입금확인 제출하기"}),m.jsxs("p",{className:"oho-note",children:["제출하면 배송·입금 확인을 위해 이름·연락처·주소·입금 캡처를 받아요. ",m.jsx("a",{href:"./privacy.html",target:"_blank",rel:"noopener",className:"underline",children:"개인정보처리방침"})]})]}),
m.jsx(vA,{order:done,settings,onClose:()=>setDone(null),toast})]})}
'''

CSS = """<style id="oh-home-order">
.oho{margin-top:1.25rem;display:flex;flex-direction:column;gap:.75rem}
.oho-card{padding:1.25rem 1.1rem;border-radius:16px!important}
.oho-hd{display:flex;align-items:center;gap:.55rem}
.oho-hd h3{font-size:1.05rem;font-weight:700;letter-spacing:-.02em}
.oho-no{display:grid;place-items:center;width:1.45rem;height:1.45rem;border-radius:999px;background:rgb(var(--c-fg));color:rgb(var(--c-panel));font-weight:700;font-size:.72rem;flex:none}
.oho-right{margin-left:auto;font-size:.7rem;font-weight:600;color:rgb(var(--c-muted))}
.oho-sub{margin:.3rem 0 .9rem 2rem;font-size:.82rem;line-height:1.5;color:rgb(var(--c-muted))}
.oho-row{display:flex;gap:.5rem;align-items:stretch}
.oho-grow{flex:1;min-width:0}
.oho-go{padding:0 1.15rem!important;font-size:.9rem!important;flex:none;min-height:46px}
.oho-lh{display:flex;align-items:baseline;justify-content:space-between;gap:.5rem;margin-bottom:.85rem}
.oho-lh b{font-size:.95rem;font-weight:700;letter-spacing:-.02em}.oho-lh em{font-style:normal;text-decoration:underline;text-underline-offset:3px}
.oho-me{font-size:.75rem;font-weight:600;color:rgb(var(--c-muted));white-space:nowrap}
.oho-me2{font-size:.7rem;color:rgb(var(--c-muted));white-space:nowrap}
.oho-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem .65rem}
@media(min-width:720px){.oho-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.oho-pc{display:flex;flex-direction:column;min-width:0}
.oho-pc.so .oho-img img{filter:grayscale(1);opacity:.5}
.oho-img{position:relative;aspect-ratio:1/1;border-radius:12px;overflow:hidden;background:rgb(var(--c-bg));display:grid;place-items:center;font-size:1.4rem;font-weight:700;color:rgb(var(--c-muted))}
.oho-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.oho-img i{position:absolute;left:.5rem;top:.5rem;font-style:normal;font-size:.68rem;font-weight:700;background:rgba(17,17,17,.82);color:#fff;border-radius:4px;padding:.15rem .45rem}
.oho-pb{padding:.55rem .1rem 0;display:flex;flex-direction:column;gap:.3rem;flex:1}
.oho-pn{font-weight:500;font-size:.85rem;line-height:1.35;letter-spacing:-.01em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.oho-pp{display:flex;justify-content:space-between;align-items:baseline}
.oho-pp b{font-weight:700;font-size:.95rem}.oho-pp span{font-size:.7rem;color:rgb(var(--c-muted))}
.oho-opt{padding:.45rem .6rem!important;font-size:.8rem!important}
.oho-buy{display:flex;gap:.35rem;margin-top:auto;padding-top:.35rem}
.oho-q{display:flex;align-items:center;border:1px solid rgb(var(--c-line));border-radius:10px}
.oho-q button{width:1.6rem;height:2.1rem;font-weight:600;color:rgb(var(--c-muted))}.oho-q b{min-width:1rem;text-align:center;font-size:.82rem;font-weight:600}
.oho-add{flex:1;padding:.45rem .3rem!important;min-width:0;font-size:.82rem!important}
.oho-cart{margin-top:1.4rem;padding-top:1.2rem;border-top:1px solid rgb(var(--c-line))}
.oho-cl{display:flex;flex-direction:column}
.oho-cl li{display:flex;align-items:center;gap:.7rem;padding:.75rem 0;border-bottom:1px solid rgb(var(--c-line))}
.oho-cl li:first-child{padding-top:0}
.oho-cl img,.oho-cl li>div:first-child{border-radius:10px!important}
.oho-ci{min-width:0;flex:1}.oho-ci .oho-pn{-webkit-line-clamp:1}
.oho-wait{display:inline-block;font-size:.66rem;font-weight:700;color:#b45309;background:rgba(245,158,11,.12);border-radius:4px;padding:.08rem .4rem;margin-bottom:.2rem}
.oho-ov{font-size:.72rem;color:rgb(var(--c-muted));margin-top:.1rem}
.oho-cp{font-weight:700;font-size:.88rem;white-space:nowrap}
.oho-x{width:1.6rem;height:1.6rem;border-radius:999px;color:rgb(var(--c-muted));flex:none;font-size:.75rem}
.oho-x:hover{background:rgb(var(--c-bg))}
.oho-sum{margin-top:.9rem;padding:.95rem 1rem;border-radius:12px;background:rgb(var(--c-bg));font-size:.85rem}
.oho-sum p{display:flex;justify-content:space-between;padding:.18rem 0;color:rgb(var(--c-muted))}
.oho-sum .oho-tot{border-top:1px solid rgb(var(--c-line));margin-top:.45rem;padding-top:.65rem;color:rgb(var(--c-fg));font-weight:700;align-items:center}
.oho-sum .oho-tot b,.oho-pay b{font-size:1.3rem;font-weight:800;letter-spacing:-.02em}
.oho-sum small{display:block;margin-top:.4rem;font-size:.7rem;color:rgb(var(--c-muted))}
.oho-form{display:flex;flex-direction:column;gap:.45rem}
.oho-form .label{margin-top:.45rem}.label i,.oho-mt i{color:#e5484d;font-style:normal}
.oho-srch{flex:none;padding:0 .9rem!important;font-size:.8rem!important}
.oho-bank{border-radius:12px;background:rgb(var(--c-bg));padding:1rem}
.oho-bt{font-weight:600;font-size:.78rem;color:rgb(var(--c-muted));margin-bottom:.55rem}
.oho-acc{display:flex;align-items:center;justify-content:space-between;gap:.6rem}
.oho-acc small{display:block;font-size:.75rem;color:rgb(var(--c-muted));margin-bottom:.15rem}.oho-acc b{font-size:min(1.12rem,4.6vw);font-weight:700;white-space:nowrap;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.oho-copy{flex:none;border:1px solid rgb(var(--c-line));background:rgb(var(--c-panel));color:rgb(var(--c-fg));font-weight:600;font-size:.78rem;border-radius:10px;padding:.55rem .75rem}
.oho-pay{display:flex;justify-content:space-between;align-items:center;margin-top:.9rem;padding-top:.85rem;border-top:1px solid rgb(var(--c-line));font-weight:600;font-size:.85rem}
.oho-pay small{display:block;font-weight:400;font-size:.7rem;color:rgb(var(--c-muted));margin-top:.1rem}
.oho-mt{margin-top:1.1rem}
.oho-drop{position:relative;display:flex;flex-direction:column;align-items:center;gap:.3rem;margin-top:.45rem;padding:1.5rem 1rem;border:1.5px dashed rgb(var(--c-line));border-radius:12px;cursor:pointer;text-align:center;transition:border-color .15s,background .15s}
.oho-drop:hover{border-color:rgb(var(--c-muted));background:rgb(var(--c-bg))}
.oho-drop input{position:absolute;width:1px;height:1px;opacity:0}
.oho-drop b{font-size:.88rem;font-weight:600}.oho-drop small{font-size:.72rem;color:rgb(var(--c-muted))}
.oho-up{display:grid;place-items:center;width:2.4rem;height:2.4rem;border-radius:999px;background:rgb(var(--c-bg));color:rgb(var(--c-fg));margin-bottom:.2rem}
.oho-up svg{width:18px;height:18px}
.oho-prev{position:relative;margin-top:.45rem;border-radius:12px;overflow:hidden;background:rgb(var(--c-bg));border:1px solid rgb(var(--c-line))}
.oho-prev img{display:block;margin:0 auto;min-height:120px;max-height:320px;max-width:100%;object-fit:contain}
.oho-prev p{border-top:1px solid rgb(var(--c-line));background:rgb(var(--c-panel));color:#15803d;text-align:center;font-weight:600;font-size:.8rem;padding:.55rem}
.oho-px{position:absolute;top:.5rem;right:.5rem;width:1.9rem;height:1.9rem;border-radius:999px;background:rgba(17,17,17,.75);color:#fff;font-size:.75rem}
.oho-warn{margin-top:.6rem;font-size:.75rem;color:rgb(var(--c-muted))}
.oho-err{margin-top:.6rem;border-radius:10px;padding:.6rem .75rem;font-size:.82rem;background:rgba(229,72,77,.08);color:#d92d20}
.oho-submit{width:100%;margin-top:.8rem;min-height:52px;font-size:.98rem!important}
.oho-submit:disabled{opacity:.35}
.oho-note{margin-top:.6rem;text-align:center;font-size:.68rem;line-height:1.5;color:rgb(var(--c-muted))}
.oho-mis{border:1px solid rgb(var(--c-line));border-radius:12px;padding:.9rem 1rem;margin-bottom:.75rem}
.oho-mt1{display:flex;justify-content:space-between;align-items:baseline;gap:.5rem;font-weight:700;font-size:.88rem}
.oho-mt1 span{font-size:.72rem;font-weight:600;color:rgb(var(--c-muted))}
.oho-mtx{margin-top:.4rem;font-size:.8rem;line-height:1.55;color:rgb(var(--c-muted));white-space:pre-line}
.oho-ml{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.65rem}
.oho-ml a{border:1px solid rgb(var(--c-line));border-radius:999px;padding:.35rem .8rem;font-size:.75rem;font-weight:600;color:rgb(var(--c-fg));background:rgb(var(--c-panel))}
.oho-prev img{cursor:zoom-in}
.oho-pz{position:absolute;top:.5rem;left:.5rem;border-radius:999px;background:rgba(17,17,17,.75);color:#fff;font-size:.7rem;font-weight:600;padding:.35rem .7rem}
.oho-zoom{position:fixed;inset:0;z-index:90;background:rgba(17,17,17,.92);display:flex;align-items:center;justify-content:center;padding:1rem;cursor:zoom-out}
.oho-zoom img{max-width:100%;max-height:100%;object-fit:contain;border-radius:8px}
.oho-zx{position:absolute;top:max(1rem,env(safe-area-inset-top));right:1rem;border:1px solid rgba(255,255,255,.4);border-radius:999px;color:#fff;font-size:.8rem;font-weight:600;padding:.4rem .9rem}
.oho-alw{display:inline-flex;align-items:center;border:1px solid rgb(var(--c-line));border-radius:999px;padding:.15rem .6rem;font-size:.72rem;font-weight:600;color:rgb(var(--c-fg))}
.oho-alwb{white-space:nowrap}
body.oho-on .oho-livebox,body.oho-on .oho~section.mt-7{display:none}
body.oho-on .oho{margin-top:.5rem}
.oho-del{position:absolute;top:.6rem;right:.6rem;font-size:.7rem;font-weight:600;border-radius:8px;padding:.25rem .55rem;border:1px solid rgb(var(--c-line));background:rgb(var(--c-panel));color:rgb(var(--c-muted))}
.oho-del:hover{color:#d92d20;border-color:rgba(217,45,32,.4)}
.oho-proofv{margin-top:.75rem}.oho-proofv img{max-height:260px;border-radius:10px;border:1px solid rgb(var(--c-line))}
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
# 6-1) 관리 설정 「입금·배송」에 무료배송 미션 문구 칸 (비우면 손님 화면에 안 보여요)
rep('{key:"pay_deadline_text",label:"입금 기한 안내",ph:"방송 종료 후 24시간 이내"}',
    '{key:"pay_deadline_text",label:"입금 기한 안내",ph:"방송 종료 후 24시간 이내"},{key:"ship_mission",label:"무료배송 미션 안내 (비우면 손님 화면에 안 보여요 · 아래 유튜브·인스타·틱톡·문의 주소가 버튼으로 붙어요)",area:3,ph:"유튜브 구독·좋아요, 카카오 채널 추가를 해 주시면 배송비가 무료예요. 미션을 하지 않으면 배송비가 붙어요."}')
# 6-2) 상시 상품 (방송 없이 상품 등록·주문, 2026-12-15 혜): ended_at 2099 인 방 하나 = 「상시 상품」
rep('o=e.filter(x=>x.status==="ended").slice(0,12)', 'o=e.filter(x=>x.status==="ended"&&!ohAlways(x)).slice(0,12)')
rep('m.jsx("button",{onClick:()=>a(!0),className:"btn-brand",children:"＋ 새 라이브"})]})', 'm.jsxs("div",{className:"flex gap-2",children:[m.jsx(OhAlwaysBtn,{rooms:i,loading:t}),m.jsx("button",{onClick:()=>a(!0),className:"btn-brand",children:"＋ 새 라이브"})]})]})')
rep('m.jsxs("div",{className:"min-w-0",children:[m.jsx(Kl,{status:l.status}),m.jsx("p",{className:"mt-1 line-clamp-2 font-bold leading-snug",children:l.title}),m.jsx("p",{className:"text-xs text-muted",children:l.status==="scheduled"?',
    'm.jsxs("div",{className:"min-w-0",children:[ohAlways(l)?m.jsx("span",{className:"oho-alw",children:"상시 판매"}):m.jsx(Kl,{status:l.status}),m.jsx("p",{className:"mt-1 line-clamp-2 font-bold leading-snug",children:l.title}),m.jsx("p",{className:"text-xs text-muted",children:ohAlways(l)?"방송 없이 언제든 주문받아요":l.status==="scheduled"?')
rep('r.status!=="live"?m.jsx("button",{onClick:E,', 'ohAlways(r)?m.jsx("span",{className:"oho-alw",children:"상시 상품 · 방송 없이 판매 중 — 아래 「상품」 탭에서 사진·가격·재고·옵션 등록"}):r.status!=="live"?m.jsx("button",{onClick:E,')
rep('[p,x]=D.useState("orders"),', '[p,x]=D.useState("orders"),ohT=D.useRef(!1),_ohT=D.useEffect(()=>{r&&ohAlways(r)&&!ohT.current&&(ohT.current=!0,x("products"))},[r]),')
# 6-3) 주문 중(닉네임 확인 뒤 상품·장바구니·배송지·입금)에는 홈의 라이브 화면·LIVE 목록 숨기기 (2026-12-15 혜)
rep('m.jsx("div",{className:"mt-4",children:t?m.jsx("div",{className:"aspect-[4/3] animate-pulse', 'm.jsx("div",{className:"mt-4 oho-livebox",children:t?m.jsx("div",{className:"aspect-[4/3] animate-pulse')
# 6-4) 카카오 우편번호 새 주소 (t1.daumcdn.net 은 2026-12-20 이후 종료 예정 → t1.kakaocdn.net)
rep('https://t1.daumcdn.net/mapjsapi/bundle/postcode/prod/postcode.v2.js', 'https://t1.kakaocdn.net/mapjsapi/bundle/postcode/prod/postcode.v2.js')
# 7) 스타일
if 'id="oh-home-order"' in s: s = re.sub(r'<style id="oh-home-order">[\s\S]*?</style>\n', lambda _m: CSS, s, count=1)
else:
    i = s.rfind('</head>'); s = s[:i] + CSS + s[i:]

if s != n0: open(f, "w", encoding="utf-8").write(s); print("적용:", f)
else: print("이미 적용됨:", f)
