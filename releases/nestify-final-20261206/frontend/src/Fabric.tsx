import React,{useCallback,useEffect,useId,useMemo,useRef,useState} from 'react';
import {ChevronDown,Maximize2,Minus,Plus,Scissors,X,ZoomIn} from 'lucide-react';
import {colorAt,componentStatus,inspectLayout,setStatus} from './layoutData';
import type {Input,Placement} from './layoutData';
import './fabric.css';

const fmt=(value:number,d=0)=>value.toLocaleString('vi-VN',{maximumFractionDigits:d});
type Model=ReturnType<typeof inspectLayout>;
const Shape=React.memo(function Shape({placement,radius}:{placement:Placement;radius:number}){
 return placement.center?<circle cx={placement.center[0]} cy={placement.center[1]} r={radius} vectorEffect='non-scaling-stroke'/>:<polygon points={placement.vertices?.map(v=>v.join(',')).join(' ')} vectorEffect='non-scaling-stroke'/>;
});
export const LayoutPreview=React.memo(function LayoutPreview({input,placements,label}:{input:Input;placements:Placement[];label:string}){
 const types=useMemo(()=>new Map(input.pieces.map((piece,index)=>[piece.id,{piece,index}])),[input]);
 return <svg className='decision-layout-preview' role='img' aria-label={label} viewBox={`0 0 ${input.L} ${input.W}`} style={{aspectRatio:`${input.L}/${input.W}`}}><rect width={input.L} height={input.W} fill='#fff'/><g transform={`translate(0 ${input.W}) scale(1 -1)`}>{placements.map((p,index)=><g key={index} fill={colorAt(types.get(p.piece_id)?.index??0)} stroke='#fff' strokeWidth='.65'><Shape placement={p} radius={types.get(p.piece_id)?.piece.radius??0}/></g>)}</g><rect width={input.L} height={input.W} fill='none' stroke='#8194ab' strokeWidth='3'/></svg>;
});
const PlacementLayer=React.memo(function PlacementLayer({input,placements,model,colorBy,selectedSet,pinned,onHover,onSelect}:{input:Input;placements:Placement[];model:Model;colorBy:string;selectedSet:number|null;pinned:number|null;onHover:(index:number|null)=>void;onSelect:(index:number,keyboard?:boolean)=>void}){
 return <g transform={`translate(0 ${input.W}) scale(1 -1)`}>{placements.map((p,index)=>{
  const info=model.pieces[index],dimmed=selectedSet!==null&&p.set_id!==selectedSet;
  const color=colorAt(colorBy==='set'?model.setIndices.get(p.set_id)??0:info.type?.index??0);
  return <g key={index} className={'fabric-piece '+(pinned===index?'is-pinned':'')} data-placement-index={index} data-set-id={p.set_id} data-piece-id={p.piece_id} fill={color} opacity={dimmed?0.16:1} stroke={pinned===index?'#203650':'#fff'} strokeWidth={pinned===index?2:.65} role='button' tabIndex={0} aria-label={`${p.piece_id} · Bộ ${p.set_id} · Mảnh ${index+1}`} aria-pressed={pinned===index} onPointerEnter={()=>onHover(index)} onPointerLeave={()=>onHover(null)} onFocus={()=>onHover(index)} onBlur={()=>onHover(null)} onClick={()=>onSelect(index)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onSelect(index,true)}if(e.key==='Escape')onHover(null)}}>
   <title>{p.piece_id} · Bộ {p.set_id}{info.area===null?'':` · ${fmt(info.area,2)} mm²`}{info.rotation===null?'':` · ${fmt(info.rotation,2)}°`}</title><Shape placement={p} radius={info.type?.piece.radius??0}/>
  </g>;
 })}</g>;
});
const WasteLayer=React.memo(function WasteLayer({input,placements,model,id}:{input:Input;placements:Placement[];model:Model;id:string}){
 // Subtract every actual placement, including pieces dimmed by the set filter.
 return <g pointerEvents='none' aria-hidden='true' className='fabric-waste-layer'><defs><pattern id={id+'-hatch'} width={input.L/120} height={input.L/120} patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><rect width='100%' height='100%' fill='#fff3cd'/><line x1='0' y1='0' x2='0' y2={input.L/120} stroke='#d6a64d' strokeWidth={input.L/1000}/></pattern><mask id={id+'-waste'} maskUnits='userSpaceOnUse' x='0' y='0' width={input.L} height={input.W} style={{maskType:'luminance'}}><rect width={input.L} height={input.W} fill='#fff'/><g transform={`translate(0 ${input.W}) scale(1 -1)`} fill='#000'>{placements.map((p,index)=><Shape key={index} placement={p} radius={model.pieces[index].type?.piece.radius??0}/>)}</g></mask></defs><rect width={input.L} height={input.W} fill={`url(#${id}-hatch)`} mask={`url(#${id}-waste)`}/></g>;
});

export const Fabric=React.memo(function Fabric({input,placements,colorBy}:{input:Input|null;placements:Placement[];colorBy:string}){
 const [zoom,setZoom]=useState(1),[pan,setPan]=useState([0,0]),[selectedSet,setSelectedSet]=useState<number|null>(null),[showWaste,setShowWaste]=useState(false),[hovered,setHovered]=useState<number|null>(null),[pinned,setPinned]=useState<number|null>(null),[checksOpen,setChecksOpen]=useState(false);
 const drag=useRef<{x:number;y:number;pan:number[];moved:boolean}|null>(null),suppressClick=useRef(false),svg=useRef<SVGSVGElement>(null);
 const id='fabric-'+useId().replace(/[^a-zA-Z0-9_-]/g,'');
 const L=input?.L??6000,W=input?.W??1500;
 const model=useMemo(()=>input?inspectLayout(input,placements):null,[input,placements]);
 const selected=model?.sets.find(set=>set.id===selectedSet);
 const activeIndex=hovered??pinned,active=activeIndex===null?undefined:placements[activeIndex],info=activeIndex===null?undefined:model?.pieces[activeIndex];
 const reset=()=>{setZoom(1);setPan([0,0])};
 useEffect(()=>{reset();setSelectedSet(null);setHovered(null);setPinned(null)},[input]);
 useEffect(()=>{setHovered(null);setPinned(null);setSelectedSet(current=>current!==null&&!model?.sets.some(set=>set.id===current)?null:current)},[model]);
 const selectPiece=useCallback((index:number,keyboard=false)=>{if(suppressClick.current&&!keyboard)return;setPinned(old=>old===index?null:index)},[]);
 const selectSet=(value:string)=>{setSelectedSet(value===''?null:Number(value));setHovered(null);setPinned(null)};
 const legend=useMemo(()=>!model?[]:colorBy==='set'?model.sets.map((set,index)=>({label:'Bộ '+set.id,color:colorAt(index)})):Array.from(model.types,([label,type])=>({label,color:colorAt(type.index)})),[model,colorBy]);
 return <div className='fabric-view fabric-interactive'>
  <div className='fabric-inspection-tools'><label className='set-filter'>Làm nổi bật bộ<select aria-label='Làm nổi bật bộ sản phẩm' value={selectedSet??''} disabled={!model?.sets.length} onChange={e=>selectSet(e.target.value)}><option value=''>Tất cả bộ</option>{model?.sets.map(set=><option key={set.id} value={set.id}>Bộ {set.id}</option>)}</select></label><label className='waste-toggle'><input type='checkbox' checked={showWaste} onChange={e=>setShowWaste(e.target.checked)}/>Hiện vải còn thừa</label></div>
  <div className='fabric-meta'><span>{fmt(L)} × {fmt(W)} <small>mm</small></span><div className='zoom-tools'><button aria-label='Thu nhỏ' onClick={()=>setZoom(z=>Math.max(1,z/1.25))}><Minus size={16}/></button><span>{Math.round(zoom*100)}%</span><button aria-label='Phóng to' onClick={()=>setZoom(z=>Math.min(12,z*1.25))}><Plus size={16}/></button><button aria-label='Vừa khung' onClick={reset}><Maximize2 size={16}/></button></div></div>
  <div className='fabric-surface'><div className='ruler'><span>0</span><span>{fmt(L/4)}</span><span>{fmt(L/2)}</span><span>{fmt(L*3/4)}</span><span>{fmt(L)} mm</span></div>
   <svg ref={svg} className='fabric-canvas' viewBox={`${pan[0]} ${pan[1]} ${L/zoom} ${W/zoom}`} style={{aspectRatio:`${L}/${W}`}} role='group' aria-label='Sơ đồ cắt vải theo đúng tỷ lệ. Kéo để di chuyển, cuộn để phóng to.' onWheel={e=>setZoom(z=>Math.max(1,Math.min(12,z*Math.exp(-e.deltaY*.001))))} onPointerDown={e=>{if(e.button===0){suppressClick.current=false;drag.current={x:e.clientX,y:e.clientY,pan:[...pan],moved:false}}}} onPointerMove={e=>{const d=drag.current;if(d&&svg.current){if(Math.hypot(e.clientX-d.x,e.clientY-d.y)>4)d.moved=true;if(d.moved){e.currentTarget.setPointerCapture(e.pointerId);suppressClick.current=true;setHovered(null);const scale=Math.max(L/zoom/svg.current.clientWidth,W/zoom/svg.current.clientHeight);setPan([d.pan[0]+(d.x-e.clientX)*scale,d.pan[1]+(d.y-e.clientY)*scale])}}}} onPointerUp={()=>{drag.current=null}} onPointerCancel={()=>{drag.current=null;suppressClick.current=true}} onPointerLeave={()=>{if(!drag.current)setHovered(null)}} onKeyDown={e=>{if(e.key==='Escape'){setPinned(null);setHovered(null)}}}>
    <defs><pattern id={id+'-grid'} width={L/60} height={L/60} patternUnits='userSpaceOnUse'><path d={`M ${L/60} 0 H 0 V ${L/60}`} fill='none' stroke='#d9e2dd' strokeWidth='1'/></pattern></defs><rect width={L} height={W} fill='#fff'/><rect width={L} height={W} fill={`url(#${id}-grid)`}/>
    {input&&model&&<PlacementLayer input={input} placements={placements} model={model} colorBy={colorBy} selectedSet={selectedSet} pinned={pinned} onHover={setHovered} onSelect={selectPiece}/>}
    {showWaste&&input&&model&&<WasteLayer input={input} placements={placements} model={model} id={id}/>}
    <rect width={L} height={W} fill='none' stroke='#9caf9e' strokeWidth='3' pointerEvents='none'/>
   </svg>{!placements.length&&<div className='canvas-empty'><Scissors size={24}/><strong>Sơ đồ của bạn sẽ xuất hiện ở đây</strong><span>Chọn bộ rập và nhấn “Chạy tối ưu”.</span></div>}
  </div>
  <div className='fabric-foot'><span><ZoomIn size={13}/> Cuộn để zoom · Kéo để di chuyển</span><span>{fmt(placements.length)} mảnh · Khe cắt ≥ 1 mm</span></div>
  {showWaste&&<div className='waste-key'><i/>Vùng chưa có mảnh, bao gồm khe cắt</div>}
  <section className='piece-inspector' aria-label='Thông tin mảnh'>{active&&info?<><div className='piece-inspector-heading'><strong>{active.piece_id}</strong><span>{activeIndex===pinned?'Đã ghim':'Thông tin mảnh'}</span>{pinned!==null&&<button className='icon-button' aria-label='Bỏ chọn mảnh' onClick={()=>{setPinned(null);setHovered(null)}}><X size={16}/></button>}</div><dl><div><dt>Loại mảnh</dt><dd>{active.piece_id}</dd></div><div><dt>Bộ sản phẩm</dt><dd>{active.set_id}</dd></div><div><dt>Diện tích{info.type?' (input)':''}</dt><dd>{info.area===null?'Không có dữ liệu':fmt(info.area,2)+' mm²'}</dd></div><div><dt>Góc xoay{info.rotation!==null?' (từ đỉnh JSON)':''}</dt><dd>{info.type?.piece.radius!==undefined?'Không áp dụng cho hình tròn':info.rotation===null?'Không xác định':fmt((Math.round(info.rotation*100)%36000)/100,2)+'°'}</dd></div></dl></>:<p>Rê chuột hoặc chạm vào một mảnh để xem chi tiết.</p>}</section>
  {legend.length>0&&<div className='layout-legend' aria-label={colorBy==='set'?'Chú giải màu theo set_id':'Chú giải màu theo piece_id'}>{legend.map(item=><span key={item.label}><i style={{background:item.color}}/>{item.label}</span>)}</div>}
  <details className='set-check' open={checksOpen} onToggle={e=>setChecksOpen(e.currentTarget.open)}><summary>Thành phần bộ sản phẩm{selectedSet!==null&&<span>Bộ {selectedSet}</span>}<ChevronDown size={16}/></summary>{checksOpen&&<div className='set-check-content'>{model?.sets.length?<>{selected?<><div className='set-check-heading'><strong>Bộ {selected.id}</strong><span className={'component-state '+(selected.complete?'complete':'incomplete')}>{setStatus(selected)}</span><button className='text-button' onClick={()=>selectSet('')}>Xem tất cả bộ</button></div><div className='table-scroll'><table aria-label={'Thành phần bộ '+selected.id}><thead><tr><th>Loại mảnh</th><th>Yêu cầu</th><th>Thực tế</th><th>Trạng thái</th></tr></thead><tbody>{selected.rows.map(row=><tr key={row.pieceId}><td>{row.pieceId}</td><td>{row.required}</td><td>{row.actual}</td><td><span className={'component-state '+(row.actual===row.required&&!row.unknown?'complete':'incomplete')}>{componentStatus(row)}</span></td></tr>)}</tbody></table></div></>:<div className='table-scroll'><table aria-label='Kiểm tra tất cả bộ sản phẩm'><thead><tr><th>Bộ</th><th>Yêu cầu</th><th>Thực tế</th><th>Thành phần</th><th/></tr></thead><tbody>{model.sets.map(set=><tr key={set.id}><td>Bộ {set.id}</td><td>{set.required}</td><td>{set.actual}</td><td><span className={'component-state '+(set.complete?'complete':'incomplete')}>{setStatus(set)}</span></td><td><button className='text-button' aria-label={'Xem thành phần bộ '+set.id} onClick={()=>selectSet(String(set.id))}>Xem</button></td></tr>)}</tbody></table></div>}</>:<p>Chưa có bộ sản phẩm trong JSON kết quả.</p>}</div>}</details>
 </div>;
});
