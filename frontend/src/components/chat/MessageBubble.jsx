import React from 'react'
import ReactMarkdown from 'react-markdown'
import {ShieldCheck, User, AlertTriangle} from 'lucide-react'
import {SourceList} from './SourceList'
export function MessageBubble({message}){
 const user=message.role==='user'
 return <div className={'flex gap-3 py-4 '+(user?'justify-end':'justify-start')}>
  {!user&&<span className="w-9 h-9 shrink-0 flex items-center justify-center rounded-xl bg-[#dceede] text-[#155b43]"><ShieldCheck size={18}/></span>}
  <div className={'max-w-[90%] md:max-w-[84%] rounded-2xl px-4 py-3.5 text-sm leading-relaxed '+(user?'bg-[#173e31] text-white rounded-tr-sm':'bg-white border border-[#e0e8e0] rounded-tl-sm')}>
    <div className={'text-[10px] font-semibold uppercase tracking-wider mb-2 '+(user?'text-[#d1e5d9]':'text-[#60796a]')}>{user?'You':'FinBase assistant'}</div>
    {message.status==='insufficient_evidence'&&<div className="mb-2 flex gap-1.5 text-[#9b621b] text-xs items-center"><AlertTriangle size={14}/> Insufficient information</div>}
    {user?<p className="whitespace-pre-wrap">{message.content}</p>:<div className="prose-sm [&_p]:mb-3 [&_p:last-child]:mb-0 [&_ul]:list-disc [&_ul]:pl-5"><ReactMarkdown>{message.content}</ReactMarkdown></div>}
    {!user&&<SourceList sources={message.sources}/>}
    {!user&&message.latency_ms!=null&&<p className="mt-2 text-[10px] text-[#6e8074]">{(message.latency_ms/1000).toFixed(1)} s response</p>}
  </div>
  {user&&<span className="w-9 h-9 shrink-0 flex items-center justify-center rounded-xl bg-[#e6ece4] text-[#496658]"><User size={18}/></span>}
 </div>
}

