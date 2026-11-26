export interface User {
  id: number;
  name: string;
  email: string;
  role: "customer" | "admin";
  created_at: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface RegisterData {
  name: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface Order {
  id: number;
  user_id: number;
  product_name: string;
  amount: string;
  status: string;
  created_at: string | null;
}

export interface Ticket {
  id: number;
  user_id: number;
  order_id: number | null;
  subject: string;
  description: string;
  status: string;
  priority: string;
  created_at: string | null;
  updated_at: string | null;
}

export interface Message {
  id: number;
  ticket_id: number;
  sender_id: number | null;
  sender_type: string;
  content: string;
  created_at: string | null;
}

export interface AIChatResponse {
  success: boolean;
  ticket_id: number;
  intent: string;
  response: string;
  tool_used: string | null;
  sources: string[];
  requires_confirmation: boolean;
}

export interface Refund {
  id: number;
  order_id: number;
  user_id: number;
  ticket_id: number | null;
  amount: string;
  reason: string;
  status: string;
  requires_approval: boolean;
  approved_by: number | null;
  created_at: string | null;
  updated_at: string | null;
}