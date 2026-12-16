import {useEffect, useRef, useState} from 'react';
import {Mail, MapPin, Phone, Scissors, ChevronDown, ArrowUp, Sparkles} from 'lucide-react';
import './landing.css';

const scenes = [
  {id:'bai-toan',label:'Bài toán',title:'Mọi mảnh vải đều có giá trị.',image:'workshop',pose:'guide',lines:[
    'Cùng một cuộn vải, tại sao chúng ta lại không thể tạo ra nhiều sản phẩm hơn?',
    'Cách sắp xếp chưa tối ưu có thể khiến rất nhiều nguyên liệu bị lãng phí!']},
  {id:'du-lieu',label:'Dữ liệu',title:'Bắt đầu từ những mảnh rập.',image:'data',pose:'insights',lines:[
    'Chỉ cần cung cấp dữ liệu các mảnh rập và nguyên liệu, mình sẽ giúp bạn giải quyết bài toán này!',
    'Mỗi mảnh đều có hình dạng và những ràng buộc riêng cần được đảm bảo.']},
  {id:'toi-uu',label:'Tối ưu',title:'Xoay một chút. Vừa thêm một chút.',image:'optimize',pose:'work',lines:[
    'Nestify sử dụng thuật toán tối ưu để tìm kiếm những cách sắp xếp hiệu quả hơn.',
    'Không chồng lấn, tuân thủ ràng buộc và tận dụng tối đa diện tích nguyên liệu!']},
  {id:'ket-qua',label:'Kết quả',title:'Cùng nguyên liệu. Thêm khả năng.',image:'result',pose:'success',lines:[
    'Cùng một lượng nguyên liệu, chúng ta có thể tạo ra nhiều bộ sản phẩm hoàn chỉnh hơn!',
    'Ít lãng phí hơn, hiệu quả sản xuất cao hơn!']},
  {id:'san-xuat',label:'Sẵn sàng sản xuất',title:'Từ phương án đến bàn cắt.',image:'production',pose:'start',lines:[
    'Kiểm tra, trực quan hóa và xuất phương án bố trí để phục vụ sản xuất.',
    'Maximum Fit - Minimum Waste!']},
];

export function NestifyMark(){return <span className='landing-mark' aria-hidden='true'><i/><i/><i/><i/></span>}
function Mascot({pose,className='',eager=false}:{pose:string;className?:string;eager?:boolean}){return <img className={'landing-nesty '+className} src={'/mascots/nesty-'+pose+'.png'} alt='Nesty, trợ lý của Nestify' loading={eager?'eager':'lazy'} width='1198' height='1313' draggable={false}/>}

export function Landing({onStart}:{onStart:()=>void}){
  const [intro,setIntro]=useState(()=>!window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const [active,setActive]=useState(0);
  const root=useRef<HTMLDivElement>(null),dialog=useRef<HTMLDivElement>(null),heading=useRef<HTMLHeadingElement>(null);
  const navigation=useRef<HTMLElement>(null);
  const wasIntro=useRef(intro);
  useEffect(()=>{
    if(!intro){if(wasIntro.current)heading.current?.focus({preventScroll:true});return;}
    const previous=document.body.style.overflow;document.body.style.overflow='hidden';dialog.current?.focus();
    const timer=window.setTimeout(()=>setIntro(false),4400);
    const escape=(e:KeyboardEvent)=>{if(e.key==='Escape')setIntro(false)};
    window.addEventListener('keydown',escape);
    return()=>{window.clearTimeout(timer);document.body.style.overflow=previous;window.removeEventListener('keydown',escape)};
  },[intro]);
  useEffect(()=>{
    const nodes=root.current?.querySelectorAll<HTMLElement>('[data-landing-reveal]');
    if(!nodes)return;
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-visible');observer.unobserve(entry.target)}}),{threshold:.15});
    nodes.forEach(node=>observer.observe(node));
    return()=>observer.disconnect();
  },[]);
  useEffect(()=>{
    let frame=0;
    const update=()=>{frame=0;let current=0;const line=window.innerHeight*.45;
      scenes.forEach((scene,index)=>{const el=document.getElementById('journey-'+scene.id);if(el&&el.getBoundingClientRect().top<=line)current=index});setActive(current);};
    const scroll=()=>{if(!frame)frame=window.requestAnimationFrame(update)};
    update();window.addEventListener('scroll',scroll,{passive:true});window.addEventListener('resize',scroll);
    return()=>{window.removeEventListener('scroll',scroll);window.removeEventListener('resize',scroll);cancelAnimationFrame(frame)};
  },[]);
  useEffect(()=>{const el=navigation.current?.querySelector<HTMLElement>('[aria-current="step"]');if(el&&navigation.current){const nav=navigation.current;nav.scrollTo({left:el.offsetLeft-(nav.clientWidth-el.clientWidth)/2,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})}},[active]);

  return <div className='nestify-landing' ref={root}>
    {intro&&<div className='nestify-intro' role='dialog' aria-modal='true' aria-label='Giới thiệu Nestify' tabIndex={-1} ref={dialog} onKeyDown={e=>{if(e.key==='Tab'){e.preventDefault();dialog.current?.querySelector<HTMLButtonElement>('button')?.focus()}}}>
      <div className='intro-photograph'/><div className='intro-shade'/>
      <div className='intro-identity'><div className='intro-wordmark'><NestifyMark/><span>Nestify</span></div><p>Maximum Fit - Minimum Waste</p></div>
      <button className='intro-skip' onClick={()=>setIntro(false)}>Bỏ qua intro</button><div className='intro-progress' aria-hidden='true'><span/></div>
    </div>}
    <div inert={intro} className={intro?'landing-content intro-is-playing':'landing-content intro-is-complete'}>
      <header className='landing-header'><a href='#' className='landing-brand' aria-label='Nestify - Trang chủ'><NestifyMark/><span>Nestify<span className='landing-brand-dot'>.</span></span></a><nav aria-label='Điều hướng landing page'><a href='#nestify-journey'>Hành trình</a><a href='#nestify-contact'>Liên hệ</a></nav></header>
      <main className='landing-main'>
        <section className='landing-hero' aria-labelledby='landing-title'>
          <img className='landing-hero-bg' src='/landing/workshop.jpg' alt='' fetchPriority='high' width='1672' height='941'/><div className='landing-hero-shade'/>
          <div className='landing-hero-inner'><div className='landing-hero-copy'><h1 id='landing-title' ref={heading} tabIndex={-1}>Nest<span>ify</span><i>.</i></h1><p className='landing-slogan'>Maximum Fit - Minimum Waste</p><p className='landing-hero-description'>Xếp rập gọn hơn, tiết kiệm vải hơn.</p><button className='landing-cta' onClick={onStart}><Scissors size={20}/>Tạo sơ đồ cắt</button></div><div className='landing-hero-mascot'><span className='hero-nesty-tag'><Sparkles size={15}/>Xin chào, mình là Nesty!</span><Mascot pose='wave' eager/></div></div>
          <div className='landing-scroll-cue' aria-hidden='true'><span>CUỘN ĐỂ KHÁM PHÁ</span><ChevronDown size={19}/></div>
        </section>

        <section className='nestify-journey' id='nestify-journey' aria-labelledby='journey-heading'>
          <div className='journey-introduction' data-landing-reveal><div><h2 id='journey-heading'>The Nestify <em>Journey.</em></h2></div></div>
          <div className='journey-nav-wrap'><nav className='journey-nav' aria-label='Năm phân cảnh Nestify Journey' ref={navigation}>{scenes.map((scene,index)=><a key={scene.id} href={'#journey-'+scene.id} aria-current={active===index?'step':undefined}><span>{String(index+1).padStart(2,'0')}</span><strong>{scene.label}</strong></a>)}</nav></div>
          <div className='journey-scenes'>{scenes.map((scene,index)=><article className={'journey-chapter chapter-'+index} id={'journey-'+scene.id} key={scene.id} aria-labelledby={'chapter-heading-'+index}>
            <div className='chapter-heading' data-landing-reveal><span className='chapter-number'>{String(index+1).padStart(2,'0')}</span><div><span className='chapter-label'>{scene.label}</span><h3 id={'chapter-heading-'+index}>{scene.title}</h3></div></div>
            <div className='comic-stage' data-landing-reveal>
              <img className='comic-backdrop' src={'/landing/'+scene.image+'.jpg'} alt='' width='1672' height='941' loading='lazy'/><div className='comic-wash'/>
              {index===2&&<div className='comic-floating-patterns' aria-hidden='true'><i/><i/><i/></div>}
              {index===3&&<div className='comparison-labels' aria-hidden='true'><span>Trước khi sắp xếp</span><span>Sắp xếp gọn hơn</span></div>}
              <p className='comic-bubble bubble-first'>{scene.lines[0]}</p>
              <div className='comic-character'><Mascot pose={scene.pose}/><span className='comic-name'>Nesty</span></div>
              <p className='comic-bubble bubble-second'>{scene.lines[1]}</p>
              <span className='comic-caption'>Hình ảnh minh họa{index===3?' · Không phải kết quả benchmark':''}</span>
            </div>
          </article>)}</div>
        </section>
      </main>
      <footer className='landing-footer' id='nestify-contact' aria-label='Thông tin nhóm Nestify'>
        <div className='landing-footer-main'><div className='landing-footer-brand'><a href='#' className='landing-brand'><NestifyMark/><span>Nestify.</span></a><p>Maximum Fit - Minimum Waste</p><span>Một dự án nghiên cứu tối ưu sơ đồ cắt vải.<br/>Được xây dựng cùng tinh thần IT Hackathon 2026.</span></div><div className='landing-contact'><h2>Kết nối với nhóm</h2><a href='mailto:hieultn.145@gmail.com'><Mail size={18}/>hieultn.145@gmail.com</a><a href='tel:0389580739'><Phone size={18}/>0389 580 739</a><p><MapPin size={18}/>Thành phố Hồ Chí Minh</p></div><div className='landing-footer-note'><span>THIẾT KẾ TỐT HƠN.<br/>TẬN DỤNG NHIỀU HƠN.</span><p>Những ý tưởng nhỏ hôm nay,<br/>cho một quy trình hiệu quả hơn ngày mai.</p></div></div>
        <div className='landing-footer-bottom'><span>© {new Date().getFullYear()} Nestify · Cùng Nesty, xếp vừa hơn.</span><a href='#' aria-label='Lên đầu trang'>Lên đầu trang<ArrowUp size={16}/></a></div>
      </footer>
    </div>
  </div>
}
