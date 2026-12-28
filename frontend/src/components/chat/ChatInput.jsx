import React,{useState,useRef} from 'react'
import {Send, Loader2} from 'lucide-react'
import {Button} from '../ui/button'
import {Textarea} from '../ui/textarea'
export function ChatInput({onSendMessage,isQuerying,disabled=false}){
  const [input,setInput]=useState('')
  const textareaRef=useRef(null)
  const handleSubmit=e=>{e?.preventDefault();if(!input.trim()||isQuerying||disabled)return;onSendMessage(input.trim());setInput('');if(textareaRef.current)textareaRef.current.style.height='auto'}
  function change(e){setInput(e.target.value);if(textareaRef.current){textareaRef.current.style.height='auto';textareaRef.current.style.height=Math.min(textareaRef.current.scrollHeight,150)+'px'}}
  return <form onSubmit={handleSubmit} className="relative flex gap-3 bg-white p-2.5 rounded-2xl border border-[#cadbd0] shadow-sm">
    <Textarea aria-label="Your financial question" ref={textareaRef} value={input} rows={2} maxLength={2000} placeholder="Ask a question about FinBase policies…" disabled={disabled||isQuerying} onChange={change} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();handleSubmit()}}} className="flex-1 border-0 shadow-none resize-none py-2 pl-3 focus-visible:ring-0 min-h-[48px] text-sm"/>
    <Button type="submit" aria-label="Send question" disabled={!input.trim()||isQuerying||disabled} className="self-end bg-[#155b43] hover:bg-[#114b37] rounded-xl w-11 h-11">{isQuerying?<Loader2 size={18} className="animate-spin"/>:<Send size={18}/>}</Button>
  </form>
}

