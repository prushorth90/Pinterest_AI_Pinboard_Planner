import { Card, CardContent, CardMedia, Chip, Stack, Typography } from '@mui/material';
import type { Pin } from '../types';

export function PinCard({ pin, onClick }: { pin: Pin; onClick?: () => void }) {
  return (
    <Card variant="outlined" onClick={onClick} sx={{ cursor: onClick ? 'pointer' : 'default' }}>
      {pin.image_url ? (
        <CardMedia component="img" height={180} image={pin.image_url} alt={pin.title} />
      ) : null}
      <CardContent>
        <Typography variant="subtitle1" noWrap title={pin.title} sx={{ fontWeight: 600 }}>
          {pin.title}
        </Typography>
        <Typography variant="body2" color="text.secondary" noWrap title={pin.description}>
          {pin.description}
        </Typography>
        <Stack direction="row" spacing={1} sx={{ mt: 1, flexWrap: 'wrap' }}>
          {pin.category ? <Chip size="small" label={pin.category} /> : null}
          {pin.tags?.slice(0, 3).map((t) => (
            <Chip key={t} size="small" label={t} />
          ))}
        </Stack>
      </CardContent>
    </Card>
  );
}
