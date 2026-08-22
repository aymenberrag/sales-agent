import { useEffect, useRef, useState } from "react";
import { Send, Bot, User, Wrench, Plus, MessageSquare, Circle } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Select from "../components/ui/Select";
import Spinner from "../components/ui/Spinner";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

function ToolTrace({ tools }) {
  if (!tools || tools.length === 0) return null;
  return (
    <div className="mt-1.5 flex items-center gap-1.5 flex-wrap">
      <Wrench size={11} className="text-[var(--text-muted)]" />
      {tools.map((t, i) => (
        <span
          key={i}
          className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-[var(--paper)] border border-[var(--border)] text-[var(--text-muted)]"
        >
          {t}
        </span>
      ))}
    </div>
  );
}

export default function Agent() {
  const toast = useToast();
  const { store } = useAuth();
  const [customers, setCustomers] = useState([]);
  const [customerId, setCustomerId] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [debugMode, setDebugMode] = useState(true);
  const scrollRef = useRef(null);

  useEffect(() => {
    api.getCustomers().then((res) => setCustomers(res.data)).catch(() => {});
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  const startNewConversation = () => {
    setConversationId(null);
    setMessages([]);
  };

  const handleSend = async (e) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || sending) return;

    setMessages((m) => [...m, { role: "user", content: text, id: `local-${Date.now()}` }]);
    setInput("");
    setSending(true);

    try {
      const res = await api.sendAgentMessage({
        message: text,
        conversation_id: conversationId,
        customer_id: customerId || null,
      });
      setConversationId(res.data.conversation_id);
      setMessages((m) => [
        ...m,
        { role: "assistant", content: res.data.reply, tools_used: res.data.tools_used, id: `local-${Date.now()}-r` },
      ]);
    } catch (err) {
      const errMsg = err.response?.data?.error || "The AI agent hit an error. Please try again.";
      setMessages((m) => [
        ...m,
        { role: "assistant", content: `⚠️ ${errMsg}`, error: true, id: `local-${Date.now()}-e` },
      ]);
      toast.error(errMsg);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="h-[calc(100vh-4rem)] lg:h-[calc(100vh-6rem)] flex flex-col">
      <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
        <div>
          <h1 className="font-display font-semibold text-2xl">AI Sales Agent</h1>
          <p className="text-sm text-[var(--text-muted)]">Talk to {store?.agent_name || "the agent"} as a customer would.</p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <Select className="w-48" value={customerId} onChange={(e) => setCustomerId(e.target.value)}>
            <option value="">Guest customer</option>
            {customers.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </Select>
          <label className="flex items-center gap-1.5 text-xs text-[var(--text-muted)] px-2">
            <input type="checkbox" checked={debugMode} onChange={(e) => setDebugMode(e.target.checked)} />
            Debug
          </label>
          <Button variant="outline" size="sm" onClick={startNewConversation}>
            <Plus size={14} /> New chat
          </Button>
        </div>
      </div>

      <Card className="flex-1 flex flex-col overflow-hidden">
        <div className="flex items-center gap-2 px-5 py-3 border-b border-[var(--border)]">
          <div className="w-8 h-8 rounded-full bg-[var(--accent)] flex items-center justify-center">
            <Bot size={16} className="text-[var(--ink)]" />
          </div>
          <div>
            <p className="text-sm font-semibold font-display">{store?.agent_name || "AI Sales Agent"}</p>
            <p className="text-[11px] text-[var(--success)] flex items-center gap-1">
              <Circle size={6} fill="currentColor" /> Online
            </p>
          </div>
        </div>

        <div ref={scrollRef} className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {messages.length === 0 && (
            <EmptyState
              icon={MessageSquare}
              title="Start the conversation"
              description={store?.welcome_message || "Ask about products, sizes, colors, or place an order."}
            />
          )}

          {messages.map((m) => (
            <div key={m.id} className={`flex gap-2.5 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              {m.role === "assistant" && (
                <div className="w-7 h-7 rounded-full bg-[var(--accent-soft)] flex items-center justify-center shrink-0 mt-0.5">
                  <Bot size={13} className="text-[var(--accent-dark)]" />
                </div>
              )}
              <div className={`max-w-[75%] ${m.role === "user" ? "order-1" : ""}`}>
                <div
                  className={`rounded-2xl px-4 py-2.5 text-sm whitespace-pre-wrap ${
                    m.role === "user"
                      ? "bg-[var(--ink)] text-white rounded-br-sm"
                      : m.error
                      ? "bg-[var(--danger-soft)] text-[var(--danger)] rounded-bl-sm"
                      : "bg-[var(--paper)] text-[var(--text)] rounded-bl-sm"
                  }`}
                >
                  {m.content}
                </div>
                {debugMode && m.role === "assistant" && <ToolTrace tools={m.tools_used} />}
              </div>
              {m.role === "user" && (
                <div className="w-7 h-7 rounded-full bg-[var(--ink)] flex items-center justify-center shrink-0 mt-0.5">
                  <User size={13} className="text-white" />
                </div>
              )}
            </div>
          ))}

          {sending && (
            <div className="flex gap-2.5 justify-start">
              <div className="w-7 h-7 rounded-full bg-[var(--accent-soft)] flex items-center justify-center shrink-0">
                <Bot size={13} className="text-[var(--accent-dark)]" />
              </div>
              <div className="bg-[var(--paper)] rounded-2xl rounded-bl-sm px-4 py-2.5 flex items-center gap-2 text-[var(--text-muted)]">
                <Spinner size={14} />
                <span className="text-xs">Thinking...</span>
              </div>
            </div>
          )}
        </div>

        <form onSubmit={handleSend} className="border-t border-[var(--border)] p-3 flex items-center gap-2">
          <input
            className="flex-1 px-4 py-2.5 rounded-full border border-[var(--border)] text-sm outline-none focus:border-[var(--accent-dark)] focus:ring-2 focus:ring-[var(--accent-soft)]"
            placeholder="Type your message..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={sending}
          />
          <Button type="submit" variant="accent" disabled={sending || !input.trim()} className="!rounded-full !p-2.5" size="sm">
            <Send size={16} />
          </Button>
        </form>
      </Card>
    </div>
  );
}
