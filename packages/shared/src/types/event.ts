export type EventStatus = "confirmed" | "tentative" | "cancelled";

export interface Event {
  id: string;
  title: string;
  description?: string;
  startAt: string; // ISO 8601 UTC
  endAt: string; // ISO 8601 UTC
  allDay: boolean;
  status: EventStatus;
  location?: string;
  userId: string;
  createdAt: string;
  updatedAt: string;
}

export interface CreateEventPayload {
  title: string;
  description?: string;
  startAt: string;
  endAt: string;
  allDay?: boolean;
  status?: EventStatus;
  location?: string;
}

export interface UpdateEventPayload extends Partial<CreateEventPayload> {}

export interface ParseEventPayload {
  text: string;
  timezone?: string;
}

export interface ParsedEventResult {
  title: string;
  description?: string;
  startAt: string;
  endAt: string;
  allDay: boolean;
  location?: string;
  durationMinutes?: number;
  confidence: number;
}
