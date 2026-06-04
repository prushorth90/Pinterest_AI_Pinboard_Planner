import { Box, Button, Divider, List, ListItem, ListItemText, TextField, Typography } from '@mui/material';
import { useMemo, useState } from 'react';
import { api } from '../api';
import type { AgentChatResponse } from '../types';

type Msg = { role: 'user' | 'assistant'; text: string };

export function ChatSidebar({ onAfterMessage }: { onAfterMessage?: () => void }) {
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);

  const canSend = useMemo(() => input.trim().length > 0 && !sending, [input, sending]);

  async function send() {
    if (!canSend) return;
    const text = input.trim();
    setInput('');
    setMessages((m) => [...m, { role: 'user', text }]);
    setSending(true);

    try {
      const resp = await api.post<AgentChatResponse>('/agent/chat', { message: text });
      setMessages((m) => [...m, { role: 'assistant', text: resp.data.message }]);
      onAfterMessage?.();
    } catch (e: any) {
      const detail = e?.response?.data?.detail || e?.message || 'Request failed';
      setMessages((m) => [...m, { role: 'assistant', text: `Error: ${detail}` }]);
    } finally {
      setSending(false);
    }
  }

  return (
    <Box sx={{ width: 360, borderLeft: 1, borderColor: 'divider', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Box sx={{ p: 2 }}>
        <Typography variant="h6">AI Chat</Typography>
        <Typography variant="body2" color="text.secondary">
          Ask: create boards, find similar pins, summarize.
        </Typography>
      </Box>
      <Divider />
      <Box sx={{ flex: 1, overflow: 'auto' }}>
        <List dense>
          {messages.map((m, idx) => (
            <ListItem key={idx} alignItems="flex-start">
              <ListItemText
                primary={m.role === 'user' ? 'You' : 'AI'}
                secondary={<span style={{ whiteSpace: 'pre-wrap' }}>{m.text}</span>}
              />
            </ListItem>
          ))}
        </List>
      </Box>
      <Divider />
      <Box sx={{ p: 2, display: 'flex', gap: 1 }}>
        <TextField
          fullWidth
          size="small"
          placeholder="Type a message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              void send();
            }
          }}
        />
        <Button variant="contained" onClick={send} disabled={!canSend}>
          Send
        </Button>
      </Box>
    </Box>
  );
}
