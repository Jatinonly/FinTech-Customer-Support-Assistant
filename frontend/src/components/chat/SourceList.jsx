import React, {useState} from 'react'
import {ChevronDown, ChevronRight, FileText, ExternalLink} from 'lucide-react'
import {baseURL} from '../../services/api'
export function SourceList({sources}) {
  const [expandedIndex,setExpandedIndex]=useState(null)
  if (!sources?.length) return null
  return <div className="mt-5 border-t border-[#e4ebe5] pt-4">
    <p className="text-[11px] font-semibold uppercase tracking-[.14em] text-[#536e61] mb-2">Supporting evidence · {sources.length}</p>
    <div className="space-y-2">{sources.map((source,index)=>{
      const expanded=expandedIndex===index
      return <div key={source.id} className="border border-[#dce8e0] rounded-lg bg-[#f8fbf8] overflow-hidden">
        <button type="button" onClick={()=>setExpandedIndex(expanded?null:index)} aria-expanded={expanded} className="w-full flex items-start gap-3 p-3 text-left">
          <span className="rounded bg-[#dfeee3] text-[#155b43] w-6 h-6 flex items-center justify-center font-semibold text-xs shrink-0">{source.citation_number}</span>
          <div className="flex-1 min-w-0"><div className="font-semibold text-sm">{source.source} · p. {source.page}{source.end_page>source.page?'–'+source.end_page:''}</div><p className="text-xs text-[#587165] mt-1">{source.section}</p>{source.clause&&<p className="text-[10px] text-[#6c8074] mt-1 truncate">{source.clause}</p>}</div>
          {expanded?<ChevronDown size={15}/>:<ChevronRight size={15}/>}
        </button>
        {expanded&&<div className="px-3 pb-3 border-t border-[#dce8e0] text-xs space-y-3">
          <div className="mt-3 whitespace-pre-line text-[#324b3e]">{source.quotes?.join('\n\n')||source.text}</div>
          {typeof source.rerank_score==='number'&&<p className="text-xs text-[#587165]">Raw relevance score: {source.rerank_score.toFixed(2)} (not answer confidence)</p>}
          <a href={baseURL+'/api/documents/'+encodeURIComponent(source.source)+'#page='+source.page} target="_blank" rel="noreferrer" className="inline-flex gap-1.5 items-center text-[#145a43] font-semibold"><FileText size={13}/> Open PDF <ExternalLink size={12}/></a>
        </div>}
      </div>
    })}</div>
  </div>
}

