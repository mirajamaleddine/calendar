import { z } from "zod";

export const EventStatusSchema = z.enum(["confirmed", "tentative", "cancelled"]);

export const EventSchema = z.object({
  id: z.string().uuid(),
  title: z.string().min(1).max(255),
  description: z.string().max(4000).optional(),
  startAt: z.string().datetime(),
  endAt: z.string().datetime(),
  allDay: z.boolean(),
  status: EventStatusSchema,
  location: z.string().max(500).optional(),
  userId: z.string(),
  createdAt: z.string().datetime(),
  updatedAt: z.string().datetime(),
});

export const CreateEventSchema = z.object({
  title: z.string().min(1, "Title is required").max(255),
  description: z.string().max(4000).optional(),
  startAt: z.string().datetime({ message: "Invalid start date" }),
  endAt: z.string().datetime({ message: "Invalid end date" }),
  allDay: z.boolean().default(false),
  status: EventStatusSchema.default("confirmed"),
  location: z.string().max(500).optional(),
});

export const UpdateEventSchema = CreateEventSchema.partial();

export const ParseEventSchema = z.object({
  text: z.string().min(1, "Text is required").max(1000),
  timezone: z.string().optional().default("UTC"),
});

export const ParsedEventResultSchema = z.object({
  title: z.string(),
  description: z.string().optional(),
  startAt: z.string().datetime(),
  endAt: z.string().datetime(),
  allDay: z.boolean(),
  location: z.string().optional(),
  durationMinutes: z.number().int().positive().optional(),
  confidence: z.number().min(0).max(1),
});

export type CreateEventInput = z.infer<typeof CreateEventSchema>;
export type UpdateEventInput = z.infer<typeof UpdateEventSchema>;
export type ParseEventInput = z.infer<typeof ParseEventSchema>;
export type ParsedEventResultOutput = z.infer<typeof ParsedEventResultSchema>;
