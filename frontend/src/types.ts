export type Pin = {
  id: string;
  title: string;
  description: string;
  category: string;
  tags: string[];
  image_url?: string | null;
  created_at: string;
};

export type Board = {
  id: string;
  name: string;
  description?: string | null;
  created_at: string;
};

export type BoardDetail = Board & { pins: Pin[] };

export type AgentChatResponse = {
  message: string;
  created_board_id?: string | null;
  moved_pin_ids?: string[];
};
