import { Box, Button, List, ListItemButton, ListItemText, Stack, TextField, Typography } from '@mui/material';
import { useEffect, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { api } from '../api';
import type { Board } from '../types';

export function BoardsPage({ refreshKey }: { refreshKey: number }) {
  const [boards, setBoards] = useState<Board[]>([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');

  async function load() {
    const resp = await api.get<Board[]>('/boards');
    setBoards(resp.data);
  }

  useEffect(() => {
    void load();
  }, [refreshKey]);

  async function createBoard() {
    if (!name.trim()) return;
    await api.post('/boards', { name: name.trim(), description: description.trim() || null });
    setName('');
    setDescription('');
    await load();
  }

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 2 }}>
        Boards
      </Typography>

      <Stack direction={{ xs: 'column', md: 'row' }} spacing={1} sx={{ mb: 2 }}>
        <TextField label="Name" value={name} onChange={(e) => setName(e.target.value)} fullWidth size="small" />
        <TextField label="Description" value={description} onChange={(e) => setDescription(e.target.value)} fullWidth size="small" />
        <Button variant="contained" onClick={createBoard} disabled={!name.trim()}>
          Create
        </Button>
      </Stack>

      <List dense>
        {boards.map((b) => (
          <ListItemButton key={b.id} component={RouterLink} to={`/boards/${b.id}`}>
            <ListItemText primary={b.name} secondary={b.description || undefined} />
          </ListItemButton>
        ))}
      </List>
    </Box>
  );
}
