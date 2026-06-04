import { AppBar, Box, Button, Container, Toolbar, Typography } from '@mui/material';
import { useState } from 'react';
import { Link as RouterLink, Route, Routes } from 'react-router-dom';
import { ChatSidebar } from './components/ChatSidebar';
import { BoardPage } from './pages/BoardPage';
import { BoardsPage } from './pages/BoardsPage';
import { PinsPage } from './pages/PinsPage';

export default function App() {
  const [refreshKey, setRefreshKey] = useState(0);

  return (
    <Box sx={{ display: 'flex' }}>
      <Box sx={{ flex: 1, height: '100vh', overflow: 'auto' }}>
        <AppBar position="sticky" color="default" elevation={0}>
          <Toolbar>
            <Typography variant="h6" sx={{ flex: 1 }}>
              AI Pinboard Planner
            </Typography>
            <Button component={RouterLink} to="/" color="inherit">
              Pins
            </Button>
            <Button component={RouterLink} to="/boards" color="inherit">
              Boards
            </Button>
          </Toolbar>
        </AppBar>

        <Container sx={{ py: 2 }} maxWidth="lg">
          <Routes>
            <Route path="/" element={<PinsPage refreshKey={refreshKey} />} />
            <Route path="/boards" element={<BoardsPage refreshKey={refreshKey} />} />
            <Route path="/boards/:id" element={<BoardPage refreshKey={refreshKey} />} />
          </Routes>
        </Container>
      </Box>

      <ChatSidebar onAfterMessage={() => setRefreshKey((k) => k + 1)} />
    </Box>
  );
}
