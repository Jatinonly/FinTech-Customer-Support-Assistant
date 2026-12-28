import React,{useEffect,useRef,useState} from 'react'
import {Landmark, Wallet, CreditCard, Receipt, ShieldCheck, CircleDollarSign, MessageCircle, ChevronRight, Plus, BookOpen, Menu, X, ArrowUpRight, Layers, Info} from 'lucide-react'
import {ChatInput} from './components/chat/ChatInput'
import {MessageBubble} from './components/chat/MessageBubble'
import {api} from './services/api'
const topics=[
 {name:'Fixed deposits & wealth',icon:Landmark,question:'What interest rate applies to a senior citizen fixed deposit?' },
 {name:'Payments & UPI',icon:Wallet,question:'My UPI payment failed but my account was debited. When will I receive a refund?'},
 {name:'Credit cards',icon:CreditCard,question:'What are the annual fees and cashback benefits of the Neo credit card?'},
 {name:'Savings & banking',icon:CircleDollarSign,question:'Is there a minimum balance requirement for savings accounts?'},
 {name:'Personal loans',icon:Receipt,question:'What is the foreclosure charge for closing my personal loan after 18 months?'},
 {name:'KYC & security',icon:ShieldCheck,question:'What documents are required for video KYC?'},
]
const session=()=>crypto.randomUUID()
export default function App(){
 const [messages,setMessages]=useState([]),[category,setCategory]=useState(null),[id,setId]=useState(session),[busy,setBusy]=useState(false),[err,setErr]=useState(''),[docs,setDocs]=useState(null),[health,setHealth]=useState(null),[mobile,setMobile]=useState(false)
 const bottom=useRef(null)
 function load(){api.documents().then(setDocs).catch(()=>{});api.health().then(setHealth).catch(()=>setHealth({ready:false,gemini_configured:false}))}
 useEffect(()=>{load();const interval=setInterval(load,15000);return()=>clearInterval(interval)},[])
 useEffect(()=>{bottom.current?.scrollIntoView({behavior:'smooth',block:'end'})},[messages,busy])
 async function ask(question,scope=category){if(busy)return;setErr('');setMessages(m=>[...m,{role:'user',content:question}]);setBusy(true);try{const res=await api.chat({conversation_id:id,question,category:scope});setMessages(m=>[...m,{role:'assistant',content:res.answer,...res}])}catch(e){setErr(e.message)}finally{setBusy(false)}}
 function reset(){if(busy)return;api.clear(id).catch(()=>{});setId(session());setMessages([]);setCategory(null);setErr('');setMobile(false)}
 return <div className="min-h-screen md:grid md:grid-cols-[260px_1fr]">
  {mobile&&<button aria-label="Close navigation" onClick={()=>setMobile(false)} className="fixed inset-0 bg-black/35 z-20 md:hidden"/>}
  <aside className={'bg-[#153d31] text-white p-5 flex-col fixed md:sticky top-0 h-dvh w-[260px] z-30 md:flex '+(mobile?'flex':'hidden')}>
   <div className="flex items-center gap-3 pb-7 border-b border-white/15"><div className="bg-[#e1f0df] rounded-xl h-10 w-10 grid place-items-center text-[#1a4b37]"><Landmark size={24}/></div><div><div className="text-xl font-semibold tracking-tight">FinBase</div><div className="text-[11px] text-[#bed3c4]">Customer support</div></div></div>
   <button disabled={busy} onClick={reset} className="mt-6 border border-white/25 bg-white/10 rounded-lg flex items-center justify-center gap-2 py-3 text-sm font-medium hover:bg-white/15"><Plus size={16}/> New conversation</button>
   <div className="mt-8 text-[10px] font-semibold tracking-[.14em] text-[#a9c5b0] uppercase flex gap-2 items-center"><BookOpen size={13}/> Knowledge base</div>
   <div className="mt-3 space-y-1 flex-1 overflow-y-auto">{topics.map(({name,icon:Icon})=><button key={name} disabled={busy} onClick={()=>{setCategory(c=>c===name?null:name);setMobile(false)}} className={'w-full flex gap-2.5 text-xs text-left items-center px-3 py-2.5 rounded-md '+(category===name?'bg-white/15 text-white':'text-[#d4e1d7] hover:bg-white/10')}><Icon size={15} className="shrink-0"/><span className="flex-1">{name}</span><ChevronRight size={13}/></button>)}</div>
   <div className="border-t border-white/15 pt-4 text-xs text-[#b7cfbe] space-y-2"><div className="flex items-center gap-2"><span className={'w-2 h-2 rounded-full '+(health?.ready?'bg-[#94e5a7]':'bg-[#eac184]')}/>{health?.ready?'Knowledge base ready':'Backend not ready'}</div><p>{docs?docs.documents.length+' documents · '+docs.documents.reduce((n,d)=>n+d.pages,0)+' pages':'Six financial policy documents'}</p></div>
  </aside>
  <main className="min-w-0 flex flex-col min-h-screen">
   <header className="sticky top-0 z-10 flex justify-between items-center bg-[#f8faf6]/95 backdrop-blur px-5 md:px-10 py-4 border-b border-[#e0e7df]"><div className="flex gap-3 items-center"><button onClick={()=>setMobile(true)} aria-label="Open navigation" className="md:hidden"><Menu size={21}/></button><span className="text-sm text-[#455f50] font-semibold">Customer support assistant</span></div><span className="inline-flex gap-1.5 items-center text-xs text-[#4b6554]"><ShieldCheck size={15}/> Knowledge-base grounded</span></header>
   <div className="w-full max-w-5xl mx-auto px-5 md:px-10 flex-1">
    {messages.length===0?<section className="pt-12 md:pt-16 pb-8"><div className="w-13 h-13 rounded-2xl bg-[#dceede] text-[#155b43] flex items-center justify-center mb-5"><MessageCircle size={26}/></div><h1 className="text-4xl md:text-[46px] font-semibold tracking-tight leading-[1.12] text-[#173e31] max-w-xl">How can we help you today?</h1><p className="mt-4 max-w-xl text-[#5c7564] leading-relaxed">Ask about FinBase products, payments, loans and account policies. Every supported answer includes the original document references.</p>
    <div className="mt-9 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">{topics.map(({name,icon:Icon,question})=><button disabled={busy} key={name} onClick={()=>{setCategory(name);ask(question,name)}} className="group bg-white text-left p-4 rounded-xl border border-[#dce6dc] hover:border-[#82af91] hover:shadow-sm transition"><div className="flex justify-between mb-3"><Icon size={20} className="text-[#287450]"/><ArrowUpRight size={13} className="text-[#71927b] group-hover:translate-x-0.5 transition"/></div><h2 className="font-semibold text-sm">{name}</h2><p className="mt-1.5 text-xs text-[#64806c] leading-relaxed">{question}</p></button>)}</div>
    <div className="mt-6 flex items-center gap-2 text-xs text-[#698070]"><Layers size={15}/> Six policy documents with citations, not general financial advice.</div></section>
    :<div className="py-6">{messages.map((m,i)=><MessageBubble key={i} message={m}/>)}{busy&&<div className="text-xs text-[#67806d] flex gap-2 items-center mb-6"><span className="animate-pulse h-2 w-2 rounded-full bg-[#3c9061]"/>Searching FinBase policies…</div>}<div ref={bottom}/></div>}
    {err&&<div role="alert" className="my-4 bg-red-50 border border-red-200 rounded-lg p-3 text-sm text-red-800">{err}</div>}
   </div>
   <div className="sticky bottom-0 z-10 bg-[#f5f7f3] border-t border-[#e1e8e0]"><div className="w-full max-w-5xl mx-auto px-5 md:px-10 py-4">
    <div className="mb-2 flex items-center gap-2 text-xs text-[#637e6a]"><BookOpen size={14}/>{category||'All financial policies'}{category&&<button aria-label="Clear category" onClick={()=>setCategory(null)}><X size={14}/></button>}</div>
    <ChatInput onSendMessage={ask} isQuerying={busy}/>
    <p className="mt-2 text-[11px] text-[#75877b] text-center">Policy information from the provided sample documents. Do not enter sensitive personal information.</p>
    {health&&!health.gemini_configured&&<p className="mt-2 text-xs text-[#936c33] text-center"><Info size={12} className="inline"/> Gemini API key may need to be configured in the backend.</p>}
   </div></div>
  </main>
 </div>
}

