export interface Notification {
  notification_id: string;
  notification_type: string;
  recipient: string;
  message: string;
  status: string;
  created_at: string;

  // optional future-safe fields
  case_id?: string;
  case_status?: string;
  priority?: string;
  read_at?: string | null;
}