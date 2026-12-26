import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Maximize2,
  MessageSquare,
  Minimize2,
  RotateCcw,
  Send,
  Trash2,
  X,
} from 'lucide-react';
import { VelaMascot } from './VelaMascot';
import { api, extractErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';

const WELCOME_MESSAGE = {
  id: 'welcome-local',
  sender: 'vela',
  mode: 'python_fsm',
  content:
    "Hi! I'm VELA, your transparent Python finite-state machine career assistant.\n\nI can guide you to any page, collect your 14-step resume draft, coach your missing skills, or answer interview & career questions — no paid AI API required!",
};

const QUICK_CHIPS = [
  "I don't have a resume",
  'Go to Roadmap',
  'Analyse my skills',
  'Interview prep',
];

export function VelaPanel({ open, onClose }) {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [sessionId, setSessionId] = useState(null);
  const [publicState, setPublicState] = useState('welcome');
  const [publicCollected, setPublicCollected] = useState({});
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [minimized, setMinimized] = useState(false);
  const [error, setError] = useState('');
  const [navToast, setNavToast] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    if (!open || !user) return;
    api
      .get('/chat/history')
      .then(({ data }) => {
        if (data.session_id) setSessionId(data.session_id);
        if (data.messages?.length) {
          setMessages(data.messages);
        } else {
          setMessages([WELCOME_MESSAGE]);
        }
      })
      .catch(() => {});
  }, [open, user]);

  useEffect(() => {
    if (!minimized) {
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, open, minimized, sending]);

  async function handleClear() {
    setError('');
    if (user) {
      try {
        await api.delete('/chat/clear');
      } catch (err) {
        setError(extractErrorMessage(err));
        return;
      }
    }
    setSessionId(null);
    setPublicState('welcome');
    setPublicCollected({});
    setMessages([WELCOME_MESSAGE]);
  }

  async function handleSend(textOverride) {
    const text = (textOverride ?? input).trim();
    if (!text || sending) return;
    setError('');
    setInput('');
    setMessages((prev) => [
      ...prev,
      { id: `u-${Date.now()}`, sender: 'user', content: text },
    ]);
    setSending(true);
    try {
      const endpoint = user ? '/chat' : '/chat/public';
      const payload = user
        ? { session_id: sessionId, message: text }
        : { message: text, state: publicState, collected_data: publicCollected };

      const { data } = await api.post(endpoint, payload);
      if (user) {
        setSessionId(data.session_id);
      } else {
        setPublicState(data.state || 'welcome');
        setPublicCollected(data.collected_data || {});
      }

      setMessages((prev) => [
        ...prev,
        {
          id: `v-${Date.now()}`,
          sender: 'vela',
          content: data.reply,
          mode: data.mode || 'python_fsm',
        },
      ]);

      if (data.navigate_to) {
        setNavToast(`Navigated to ${data.highlight_label || data.navigate_to}`);
        setTimeout(() => setNavToast(''), 3000);
        navigate(data.navigate_to);
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSending(false);
    }
  }

  if (!open) return null;

  return (
    <aside
      aria-label="VELA Career Companion chat panel"
      className={`fixed right-0 z-50 flex w-full max-w-sm flex-col border-l border-[#DCE3EC] bg-white shadow-2xl transition-all duration-200 ${
        minimized ? 'bottom-0 h-16 rounded-tl-2xl border-t' : 'inset-y-0'
      }`}
    >
      {/* Header */}
      <div className="flex h-16 shrink-0 items-center justify-between border-b border-[#E5EBF2] bg-[#0B1628] px-4 text-white">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="rounded-xl bg-white/10 p-1 shrink-0">
            <VelaMascot size={34} />
          </div>
          <div className="min-w-0">
            <p className="text-sm font-bold leading-tight">VELA</p>
            <p className="truncate text-[10px] text-[#93C5FD]">
              Python FSM • {user ? 'Synced to DB' : 'Guest Mode'}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-1">
          {!minimized && (
            <>
              <button
                type="button"
                title="Restart 14-step intake"
                onClick={() => handleSend('reset')}
                className="rounded-lg p-1.5 text-[#CBD5E1] hover:bg-white/10 hover:text-white cursor-pointer"
              >
                <RotateCcw className="h-4 w-4" />
              </button>
              <button
                type="button"
                title="Clear conversation"
                onClick={handleClear}
                className="rounded-lg p-1.5 text-[#CBD5E1] hover:bg-white/10 hover:text-white cursor-pointer"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </>
          )}
          <button
            type="button"
            aria-label={minimized ? 'Maximize VELA' : 'Minimize VELA'}
            onClick={() => setMinimized((m) => !m)}
            className="rounded-lg p-1.5 text-[#CBD5E1] hover:bg-white/10 hover:text-white cursor-pointer"
          >
            {minimized ? (
              <Maximize2 className="h-4 w-4" />
            ) : (
              <Minimize2 className="h-4 w-4" />
            )}
          </button>
          <button
            type="button"
            aria-label="Close VELA panel"
            onClick={onClose}
            className="rounded-lg p-1.5 text-[#CBD5E1] hover:bg-white/10 hover:text-white cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {!minimized && (
        <>
          {navToast && (
            <div className="bg-[#ECFEFF] border-b border-[#A5F3FC] px-4 py-1.5 text-xs font-semibold text-[#0E7490]">
              {navToast}
            </div>
          )}

          {/* Messages */}
          <div className="flex-1 space-y-3 overflow-y-auto bg-[#F4F6F9] p-4">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[86%] whitespace-pre-wrap rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed ${
                    m.sender === 'user'
                      ? 'bg-[#1D63ED] text-white rounded-br-sm'
                      : 'bg-white text-[#0B1628] border border-[#DCE3EC] rounded-bl-sm'
                  }`}
                >
                  {m.content}
                </div>
              </div>
            ))}

            {sending && (
              <div className="flex justify-start">
                <div className="inline-flex items-center gap-1.5 rounded-2xl border border-[#DCE3EC] bg-white px-3.5 py-2.5 text-xs text-[#64748B]">
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#1D63ED]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#06B6D4] [animation-delay:120ms]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#1D63ED] [animation-delay:240ms]" />
                  VELA is thinking…
                </div>
              </div>
            )}

            {error && (
              <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
                {error}
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input */}
          <div className="border-t border-[#E5EBF2] bg-white p-3">
            <div className="mb-2 flex flex-wrap gap-1.5">
              {QUICK_CHIPS.map((chip) => (
                <button
                  key={chip}
                  type="button"
                  onClick={() => handleSend(chip)}
                  className="rounded-full border border-[#DCE3EC] bg-[#F8FAFC] px-2.5 py-1 text-[11px] font-medium text-[#334155] hover:border-[#1D63ED] hover:text-[#1D63ED] cursor-pointer"
                >
                  {chip}
                </button>
              ))}
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
              className="flex items-center gap-2"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask VELA or say 'go to Roadmap'…"
                className="flex-1 rounded-xl border border-[#DCE3EC] px-3.5 py-2 text-sm text-[#0B1628] outline-none focus:border-[#1D63ED]"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-[#1D63ED] text-white hover:bg-[#1752C9] disabled:opacity-50 cursor-pointer"
                aria-label="Send message to VELA"
              >
                <Send className="h-4 w-4" />
              </button>
            </form>
          </div>
        </>
      )}
    </aside>
  );
}

export function VelaFloatingButton({ onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2 rounded-full bg-[#0B1628] px-4 py-2.5 text-sm font-semibold text-white shadow-xl border border-[#1D63ED]/50 hover:bg-[#12233D] transition cursor-pointer"
    >
      <MessageSquare className="h-4 w-4 text-[#22D3EE]" />
      Ask VELA
    </button>
  );
}
