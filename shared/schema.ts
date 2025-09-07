import { z } from 'zod';

// Game state and bot control schemas
export const gameStateSchema = z.object({
  isRunning: z.boolean(),
  tokensEarned: z.number(),
  shotsCount: z.number(),
  gameTime: z.number(),
  strategy: z.enum(['conservative', 'balanced', 'aggressive']),
  targetDetected: z.boolean(),
  lastAction: z.string().optional(),
});

export const botCommandSchema = z.object({
  action: z.enum(['start', 'stop', 'pause', 'resume', 'screenshot', 'click']),
  coordinates: z.object({
    x: z.number(),
    y: z.number(),
  }).optional(),
  strategy: z.enum(['conservative', 'balanced', 'aggressive']).optional(),
});

export const deviceInfoSchema = z.object({
  deviceId: z.string(),
  screenWidth: z.number(),
  screenHeight: z.number(),
  isConnected: z.boolean(),
  lastSeen: z.string(),
});

// Types
export type GameState = z.infer<typeof gameStateSchema>;
export type BotCommand = z.infer<typeof botCommandSchema>;
export type DeviceInfo = z.infer<typeof deviceInfoSchema>;

// Insert schemas
export const insertGameStateSchema = gameStateSchema.omit({});
export const insertBotCommandSchema = botCommandSchema.omit({});
export const insertDeviceInfoSchema = deviceInfoSchema.omit({});

// Insert types
export type InsertGameState = z.infer<typeof insertGameStateSchema>;
export type InsertBotCommand = z.infer<typeof insertBotCommandSchema>;
export type InsertDeviceInfo = z.infer<typeof insertDeviceInfoSchema>;