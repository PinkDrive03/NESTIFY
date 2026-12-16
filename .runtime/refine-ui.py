from pathlib import Path
import zipfile,datetime,urllib.request,json,hashlib
root=Path.cwd();release=root/'releases/nestify-final-20261206'
backup=root/'releases/ui-before-workspace-20261206.zip'
with zipfile.ZipFile(backup,'w',zipfile.ZIP_DEFLATED) as z:
 for prefix,base in [('prototype',root),('release',release)]:
  for name in ['frontend/src/main.tsx','frontend/src/Landing.tsx','frontend/src/style.css','frontend/src/brand.css','frontend/src/landing.css','frontend/index.html','release.json','release-manifest.json']:
   if (base/name).exists():z.write(base/name,prefix+'/'+name)
s=(release/'frontend/src/main.tsx').read_text(encoding='utf8')
def swap(old,new):
 global s
 assert old in s,old[:100]
 s=s.replace(old,new,1)
swap("import './brand.css';","import './brand.css';\nimport './workspace.css';")
swap("const readStorage=(key:string)=>{try{return localStorage.getItem(key)}catch{return null}};\n",'')
swap("const writeStorage=(key:string,value:string)=>{try{localStorage.setItem(key,value)}catch{}};\n",'')
a=s.index('const tourSteps=');b=s.index('\nfunction Tour(',a)
s=s[:a]+"""const tourSteps=[
 {tab:'workspace' as Tab,target:'workspace-source',title:'1. Chọn bộ rập',body:'Chọn dữ liệu mẫu trong danh sách. Nếu có file riêng, dùng nút Nhập JSON ở góc trên bên phải.'},
 {tab:'workspace' as Tab,target:'time-settings',title:'2. Chọn thời gian chạy',body:'Chọn từ 15 đến 120 giây. Thời gian dài hơn cho solver thêm cơ hội tìm cách xếp tốt hơn.'},
 {tab:'workspace' as Tab,target:'run-action',title:'3. Chạy tối ưu',body:'Nhấn Chạy tối ưu để bắt đầu. Bạn có thể dừng và giữ kết quả hợp lệ tốt nhất đã tìm được.'},
 {tab:'workspace' as Tab,target:'export-action',title:'4. Xem và tải kết quả',body:'Số bộ, tỷ lệ sử dụng vải, vải thừa và thời gian nằm ngay trên sơ đồ. Khi có kết quả hợp lệ, chọn Tải JSON.'}
];"""+s[b:]
swap("scrollIntoView({block:'center',behavior:'instant'})","scrollIntoView({block:'start',behavior:'instant'})")
swap("<div className='tour-actions'><button className='text-button' onClick={step?back:close}>{step?'Quay lại':'Để sau'}</button><button className='primary' onClick={next}>{step===3?'Sẵn sàng rồi':'Tiếp theo'}<ArrowRight size={16}/></button></div>","<div className='tour-actions'><button className='text-button tour-skip' onClick={close}>Bỏ qua hướng dẫn</button><div>{step>0&&<button className='text-button' onClick={back}>Quay lại</button>}<button className='primary' onClick={next}>{step===3?'Bắt đầu':'Tiếp theo'}<ArrowRight size={16}/></button></div></div>")
swap("function App({onHome}:{onHome:()=>void})","function App({onHome,visible}:{onHome:()=>void;visible:boolean})")
swap("[welcome,setWelcome]=useState(()=>!readStorage('nestify:welcome:v1'))","[welcome,setWelcome]=useState(false)")
swap("const go=(next:Tab)=>{setTab(next);", "useEffect(()=>{if(visible&&tab==='workspace'){setWelcome(false);setAssistant(false);setNavOpen(false);setTour(0)}else if(!visible)setTour(-1)},[visible,tab]);\n const go=(next:Tab)=>{if(next==='workspace'){setWelcome(false);setAssistant(false);setTour(0)}setTab(next);")
swap("const dismissWelcome=()=>{setWelcome(false);writeStorage('nestify:welcome:v1','seen')};","const dismissWelcome=()=>setWelcome(false);")
swap("const endTour=()=>{setTour(-1);writeStorage('nestify:tour:v1','done');assistantButton.current?.focus()};","const endTour=()=>{setTour(-1);document.querySelector<HTMLButtonElement>('.topbar .help-link')?.focus()};")
swap("<div className='app-shell'>","<div className={'app-shell '+(tab==='workspace'?'workspace-page':'')}> ")
swap("<small>SMART TEXTILE NESTING</small>",'')
swap("<div className='sidebar-help'><div className='help-symbol'><CircleHelp size={21}/></div><strong>Mới làm quen với Nestify?</strong><p>Nesty sẽ chỉ bạn từng bước.</p><button onClick={startTour}>Xem hướng dẫn<ArrowRight size={15}/></button></div>","<div className='sidebar-help'><button onClick={startTour}><CircleHelp size={19}/>Hướng dẫn sử dụng<ArrowRight size={15}/></button></div>")
swap("<div className='eyebrow'>{tab==='overview'?'CHÀO MỪNG BẠN ĐẾN NESTIFY':'NESTIFY WORKSPACE'}</div>","{tab==='overview'&&<div className='eyebrow'>CHÀO MỪNG BẠN ĐẾN NESTIFY</div>}")
swap("<p>{({overview:'Một khởi đầu gọn gàng cho những sơ đồ tốt hơn.',workspace:'Chọn bộ rập. Chạy tối ưu. Tải lời giải.',datasets:'Xem từng mảnh rập trước khi bắt đầu.',benchmark:'Cùng bộ rập, cùng thời gian. So sánh bằng kết quả thật.'} as Record<Tab,string>)[tab]}</p>","{tab!=='workspace'&&<p>{({overview:'Một khởi đầu gọn gàng cho những sơ đồ tốt hơn.',datasets:'Xem từng mảnh rập trước khi bắt đầu.',benchmark:'Cùng bộ rập, cùng thời gian. So sánh bằng kết quả thật.'} as Record<string,string>)[tab]}</p>}")
swap("{tab==='workspace'&&<><div className='workspace-grid'>","""{tab==='workspace'&&<><section className={'workspace-results '+(metrics&&!running?'has-result':'')} aria-label='Kết quả tối ưu'><div className='workspace-results-heading'><h2>{running?'Kết quả tốt nhất hiện tại':metrics?'Kết quả tối ưu':'Kết quả'}</h2><div role='status'>{validity}</div></div><MetricCards metrics={metrics} running={running} elapsed={elapsed}/></section><div className='workspace-grid'>""")
swap("<h2>Cấu hình tối ưu</h2>","<h2>Thiết lập</h2>")
swap("{selectionBox}<div className='inline-facts'>","<div data-tour='workspace-source'>{selectionBox}<div className='inline-facts'>")
swap("mảnh / bộ</span></div><div className='field time-field'>","mảnh / bộ</span></div></div><div className='field time-field' data-tour='time-settings'>")
swap("<small>Tối đa 120 giây mỗi lần chạy.</small>",'')
swap("<div className='settings-footer'><ShieldCheck size={17}/><span>Chỉ lưu lời giải đã kiểm tra.</span></div>",'')
a=s.index("<div className='run-status-panel'>");b=s.index("<details className='validation-details'>",a)
s=s[:a]+"""<div className={'run-status-panel '+(running?'is-running':'')} role='status'><span className='run-state-icon'>{running?<Activity size={19}/>:metrics?.valid?<ShieldCheck size={19}/>:<Clock3 size={19}/>}</span><div><strong>{running?phases[phase]??'Đang tối ưu':metrics?status:'Chưa chạy tối ưu'}</strong>{running&&<div className='time-track' role='progressbar' aria-label='Thời gian đã dùng' aria-valuemin={0} aria-valuemax={limit} aria-valuenow={Math.min(limit,elapsed)}><span style={{width:Math.min(100,elapsed/limit*100)+'%'}}/></div>}</div><span className='elapsed'>{fmt(running?elapsed:metrics?.runtime,1)}<small>giây</small></span></div></div></div>"""+s[b:]
swap("<App onHome={home}/>","<App onHome={home} visible={studio}/>")
# The modal owns focus when entering the studio; do not focus a heading behind it.
swap("useEffect(()=>{if(!studio)return;const id=requestAnimationFrame(()=>document.querySelector<HTMLElement>('.app-shell h1')?.focus({preventScroll:true}));return()=>cancelAnimationFrame(id)},[studio]);",'')
landing=(release/'frontend/src/Landing.tsx').read_text(encoding='utf8')
for old,new in [("<span className='landing-eyebrow'>MỖI MẢNH VẢI. THÊM MỘT KHẢ NĂNG.</span>",''),("Để Nesty cùng bạn tìm cách xếp vừa hơn.<br/>Từ những mảnh rập đến một sơ đồ cắt hiệu quả.","Xếp rập gọn hơn, tiết kiệm vải hơn."),("<span className='landing-eyebrow'>MỘT HÀNH TRÌNH, CÙNG NESTY</span>",''),("<p>Từ câu hỏi về một mảnh vải thừa<br/>đến cách sắp xếp tốt hơn cho sản xuất.</p>",'')]:
 assert old in landing;landing=landing.replace(old,new,1)
for base in [root,release]:
 (base/'frontend/src/main.tsx').write_text(s,encoding='utf8');(base/'frontend/src/Landing.tsx').write_text(landing,encoding='utf8')
 fonts=base/'frontend/public/fonts';fonts.mkdir(exist_ok=True)
 for name in ['BeVietnamPro-Regular.ttf','BeVietnamPro-Medium.ttf','BeVietnamPro-SemiBold.ttf','BeVietnamPro-Bold.ttf','OFL.txt']:
  if base==root:
   with urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/'+name,timeout=30) as r:(fonts/name).write_bytes(r.read())
  else:(fonts/name).write_bytes((root/'frontend/public/fonts'/name).read_bytes())
print('Updated frontend only; original UI source archived:',backup.name)
