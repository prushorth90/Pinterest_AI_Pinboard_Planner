import { Box, Button, Stack, TextField, Typography } from '@mui/material';
import { useEffect, useState } from 'react';
import { api } from '../api';
import { PinGrid } from '../components/PinGrid';
import type { Pin } from '../types';

export function PinsPage({ refreshKey }: { refreshKey: number }) {
  const [pins, setPins] = useState<Pin[]>([]);

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('');
  const [tags, setTags] = useState('');
  const [creating, setCreating] = useState(false);

  async function load() {
    const resp = await api.get<Pin[]>('/pins');
    setPins(resp.data);
  }

  useEffect(() => {
    void load();
  }, [refreshKey]);

  async function createPin() {
    if (!title.trim()) return;
    setCreating(true);
    try {
      await api.post('/pins', {
        title: title.trim(),
        description: description.trim(),
        category: category.trim(),
        tags: tags
          .split(',')
          .map((t) => t.trim())
          .filter(Boolean),
      });
      setTitle('');
      setDescription('');
      setCategory('');
      setTags('');
      await load();
    } finally {
      setCreating(false);
    }
  }

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 2 }}>
        Pins
      </Typography>

      <Stack direction={{ xs: 'column', md: 'row' }} spacing={1} sx={{ mb: 2 }}>
        <TextField label="Title" value={title} onChange={(e) => setTitle(e.target.value)} fullWidth size="small" />
        <TextField label="Description" value={description} onChange={(e) => setDescription(e.target.value)} fullWidth size="small" />
        <TextField label="Category" value={category} onChange={(e) => setCategory(e.target.value)} fullWidth size="small" />
        <TextField label="Tags (comma)" value={tags} onChange={(e) => setTags(e.target.value)} fullWidth size="small" />
        <Button variant="contained" onClick={createPin} disabled={!title.trim() || creating}>
          Add
        </Button>
      </Stack>

      <PinGrid pins={pins} />
    </Box>
  );
}
