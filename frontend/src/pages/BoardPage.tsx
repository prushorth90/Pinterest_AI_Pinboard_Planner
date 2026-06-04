import { Box, Typography } from '@mui/material';
import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { api } from '../api';
import { PinGrid } from '../components/PinGrid';
import type { BoardDetail } from '../types';

export function BoardPage({ refreshKey }: { refreshKey: number }) {
  const { id } = useParams();
  const [board, setBoard] = useState<BoardDetail | null>(null);

  async function load() {
    if (!id) return;
    const resp = await api.get<BoardDetail>(`/boards/${id}`);
    setBoard(resp.data);
  }

  useEffect(() => {
    void load();
  }, [id, refreshKey]);

  if (!board) {
    return <Typography>Loading...</Typography>;
  }

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 1 }}>
        {board.name}
      </Typography>
      {board.description ? (
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          {board.description}
        </Typography>
      ) : null}

      <PinGrid pins={board.pins} />
    </Box>
  );
}
