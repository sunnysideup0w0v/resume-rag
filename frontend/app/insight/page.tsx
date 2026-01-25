'use client';

import { useState, useRef, useEffect } from 'react';
import MarkdownRenderer from '../components/Markdown';
import { formatRole } from './utils/formatRole';
import Developer from './components/Developer';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  developers?: any[];
}

export interface Summary {
  experience_group: string;
  role: string;
  analysis: string;
}

export interface Developer {
  name: string;
  experience: number;
  role: string;
  skills: string;
  contact: string;
  email?: string;
}

export interface Response {
  summary_text: string;
  summary: Summary;
  developers: Developer[];
  cta: string;
}

export default function InsightPage() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID());
  const bottomRef = useRef<HTMLDivElement>(null);

  const send = async () => {
    if (loading || thinking) return;
    if (!input.trim()) return;

    const userMessage: Message = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setThinking(true);

    const res = await fetch('http://localhost:8000/insight', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ q: userMessage.content, session_id: sessionId }),
    });

    const result: Response = await res.json();

    const assistantMessage: Message = {
      role: 'assistant',
      content: result.summary.analysis ?? '',
      developers: result.developers ?? [],
    };

    setMessages((prev) => [...prev, assistantMessage]);
    setThinking(false);
    setLoading(false);
  };

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  return (
    <div className='flex h-screen flex-col bg-gradient-to-br from-emerald-50 via-sky-50 to-pink-50'>
      {/* Header */}
      <header className='sticky top-0 z-10 border-b bg-white/70 px-4 py-3 backdrop-blur'>
        <div className='mx-auto max-w-3xl text-sm font-semibold'>
          💬 개발자 커리어 인사이트
        </div>
      </header>

      {/* Chat Area */}
      <main className='flex-1 overflow-y-auto px-4 py-6'>
        <div className='mx-auto max-w-3xl space-y-4'>
          {messages.length === 0 && (
            <div className='rounded-2xl bg-white/70 p-4 text-sm text-gray-600 shadow'>
              안녕하세요 👋
              <br />
              현재 연차, 포지션, 고민을 자유롭게 입력해보세요.
            </div>
          )}

          {messages.map((m, i) => (
            <div
              key={i}
              className={`rounded-2xl px-4 py-3 text-sm leading-relaxed shadow backdrop-blur ${
                m.role === 'user'
                  ? 'ml-auto max-w-[85%] bg-gradient-to-br from-emerald-500 to-sky-500 text-white'
                  : 'mr-auto max-w-[85%] bg-white/80'
              }`}
            >
              {m.role === 'assistant' ? (
                <>
                  <MarkdownRenderer markdown={m.content} />

                  {m.developers && m.developers.length > 0 && (
                    <div className='mt-4 space-y-2'>
                      {m.developers.map((dev, idx) => (
                        <Developer
                          key={`${dev.name}-${dev.email}-${dev.contact}`}
                          dev={dev}
                          idx={idx}
                        />
                      ))}
                    </div>
                  )}
                </>
              ) : (
                m.content
              )}
            </div>
          ))}

          {thinking && (
            <div className='mr-auto max-w-[70%] rounded-2xl bg-white/80 px-4 py-3 text-sm shadow'>
              🔍 입력 내용을 분석하고 있어요...
              <div className='mt-2 flex gap-1'>
                <span className='h-2 w-2 animate-bounce rounded-full bg-emerald-400' />
                <span className='h-2 w-2 animate-bounce rounded-full bg-sky-400 [animation-delay:150ms]' />
                <span className='h-2 w-2 animate-bounce rounded-full bg-pink-400 [animation-delay:300ms]' />
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>
      </main>

      {/* Input */}
      <footer className='border-t bg-white/70 px-4 py-3 backdrop-blur'>
        <div className='mx-auto flex max-w-3xl gap-2'>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              thinking
                ? '분석이 완료될 때까지 잠시만 기다려주세요…'
                : '예: 나는 5년차 백엔드 개발자야'
            }
            rows={1}
            disabled={thinking}
            className='flex-1 resize-none rounded-xl border border-white/60 bg-white/80 px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-emerald-300 disabled:cursor-not-allowed disabled:opacity-60'
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                send();
              }
            }}
          />
          <button
            onClick={send}
            disabled={thinking}
            className='rounded-xl bg-gradient-to-r from-emerald-500 to-sky-500 px-4 text-sm font-medium text-white shadow disabled:cursor-not-allowed disabled:opacity-60'
          >
            전송
          </button>
        </div>
      </footer>
    </div>
  );
}
