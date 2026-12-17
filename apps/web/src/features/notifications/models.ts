export interface Notification {
  id: string;
  recipientId: string;
  messageKey: string;
  entityId: string | null;
  createdAt: string;
  readAt: string | null;
}
