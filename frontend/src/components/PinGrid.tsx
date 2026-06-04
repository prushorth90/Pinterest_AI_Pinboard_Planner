import { Box } from '@mui/material';
import type { Pin } from '../types';
import { PinCard } from './PinCard';

export function PinGrid({ pins }: { pins: Pin[] }) {
  return (
    <Box
      sx={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
        gap: 2,
      }}
    >
      {pins.map((p) => (
        <PinCard key={p.id} pin={p} />
      ))}
    </Box>
  );
}
