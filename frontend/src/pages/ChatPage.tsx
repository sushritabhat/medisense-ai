import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { MessageCircle, Send, Bot, User, Lightbulb } from 'lucide-react'
import { chatService } from '../services'
import { useLanguage } from '../context/LanguageContext'
import Spinner from '../components/Spinner'

interface Message { role: 'user' | 'assistant'; content: string; timestamp: Date }

const SUGGESTED = [
  'What are common symptoms of diabetes?',
  'How can I lower my blood pressure naturally?',
  'What should I eat when I have a fever?',
  'When should I see a doctor for a headache?',
  'How much water should I drink daily?',
]

export default function ChatPage() {
  const { language } = useLanguage()
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Hello! I\'m MediSense-AI, your health information assistant. I can answer general health questions and provide educational guidance. How can I help you today?\n\n*Remember: I provide educational information only — always consult a doctor for personal medical advice.*', timestamp: new Date() }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [suggested, setSuggested] = useState<string[]>([])
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const sendMessage = async (text?: string) => {
    const msg = text ?? input.trim()
    if (!msg || loading) return
    setInput('')
    const userMsg: Message = { role: 'user', content: msg, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)
    try {
      const history = messages.slice(-8).map(m => ({ role: m.role, content: m.content }))
      const res = await chatService.send(msg, language, history)
      const { reply, suggested_questions } = res.data
      setMessages(prev => [...prev, { role: 'assistant', content: reply, timestamp: new Date() }])
      if (suggested_questions) setSuggested(suggested_questions)
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'I\'m having trouble connecting right now. Please try again shortly. For medical emergencies, call emergency services immediately.', timestamp: new Date() }])
    } finally { setLoading(false) }
  }

  const formatContent = (text: string) => {
    return text.split('\n').map((line, i) => (
      <span key={i}>{line.replace(/\*\*(.*?)\*\*/g, '$1').replace(/\*(.*?)\*/g, '$1')}<br /></span>
    ))
  }

  return (
    <div className="max-w-3xl mx-auto flex flex-col h-[calc(100vh-10rem)]">
      <div className="mb-4">
        <h1 className="section-heading flex items-center gap-2"><MessageCircle className="w-6 h-6 text-indigo-600" /> AI Health Assistant</h1>
        <p className="section-subheading">Ask health questions in English, Hindi, or Kannada.</p>
      </div>

      <div className="flex gap-4 flex-1 min-h-0">
        {/* Suggestions sidebar */}
        <div className="hidden lg:flex flex-col w-56 flex-shrink-0">
          <div className="card flex-1 overflow-y-auto">
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-3 flex items-center gap-1">
              <Lightbulb className="w-3.5 h-3.5" /> Suggested
            </p>
            <div className="space-y-2">
              {(suggested.length ? suggested : SUGGESTED).map((q, i) => (
                <button key={i} onClick={() => sendMessage(q)}
                  className="text-left w-full text-xs text-gray-600 hover:text-teal-700 hover:bg-teal-50 p-2 rounded-lg transition-colors">
                  {q}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Chat area */}
        <div className="flex-1 flex flex-col min-h-0">
          <div className="flex-1 overflow-y-auto space-y-4 card mb-3">
            {messages.map((msg, i) => (
              <motion.div key={i} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}
                className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${msg.role === 'user' ? 'bg-teal-600' : 'bg-indigo-100'}`}>
                  {msg.role === 'user' ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-indigo-600" />}
                </div>
                <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${msg.role === 'user' ? 'bg-teal-600 text-white rounded-tr-sm' : 'bg-gray-100 text-gray-800 rounded-tl-sm'}`}>
                  {formatContent(msg.content)}
                  <span className={`text-xs mt-1 block ${msg.role === 'user' ? 'text-teal-200' : 'text-gray-400'}`}>
                    {msg.timestamp.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </motion.div>
            ))}
            {loading && (
              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center"><Bot className="w-4 h-4 text-indigo-600" /></div>
                <div className="bg-gray-100 rounded-2xl rounded-tl-sm px-4 py-3">
                  <div className="flex gap-1 items-center h-5">
                    {[0, 1, 2].map(i => <div key={i} className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />)}
                  </div>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Mobile suggested */}
          <div className="lg:hidden flex gap-2 overflow-x-auto pb-2 mb-2">
            {SUGGESTED.slice(0, 3).map((q, i) => (
              <button key={i} onClick={() => sendMessage(q)}
                className="whitespace-nowrap text-xs bg-teal-50 text-teal-700 border border-teal-200 px-3 py-1.5 rounded-full hover:bg-teal-100 flex-shrink-0">
                {q}
              </button>
            ))}
          </div>

          <form onSubmit={e => { e.preventDefault(); sendMessage() }} className="flex gap-2">
            <input value={input} onChange={e => setInput(e.target.value)}
              placeholder="Ask a health question…"
              className="input-field flex-1" disabled={loading} />
            <button type="submit" disabled={loading || !input.trim()}
              className="btn-primary flex items-center justify-center w-12 h-12 !px-0 !py-0">
              {loading ? <Spinner size="sm" /> : <Send className="w-4 h-4" />}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
