import { GameState, BotCommand, DeviceInfo, InsertGameState, InsertBotCommand, InsertDeviceInfo } from '@shared/schema';

export interface IStorage {
  // Game state management
  getGameState(deviceId: string): Promise<GameState | null>;
  updateGameState(deviceId: string, state: InsertGameState): Promise<void>;
  
  // Bot commands
  getLatestCommand(deviceId: string): Promise<BotCommand | null>;
  addCommand(deviceId: string, command: InsertBotCommand): Promise<void>;
  clearCommands(deviceId: string): Promise<void>;
  
  // Device management
  registerDevice(device: InsertDeviceInfo): Promise<void>;
  getConnectedDevices(): Promise<DeviceInfo[]>;
  updateDeviceStatus(deviceId: string, isConnected: boolean): Promise<void>;
}

export class MemStorage implements IStorage {
  private gameStates = new Map<string, GameState>();
  private commands = new Map<string, BotCommand[]>();
  private devices = new Map<string, DeviceInfo>();

  async getGameState(deviceId: string): Promise<GameState | null> {
    return this.gameStates.get(deviceId) || null;
  }

  async updateGameState(deviceId: string, state: InsertGameState): Promise<void> {
    this.gameStates.set(deviceId, state);
  }

  async getLatestCommand(deviceId: string): Promise<BotCommand | null> {
    const deviceCommands = this.commands.get(deviceId) || [];
    return deviceCommands.length > 0 ? deviceCommands[deviceCommands.length - 1] : null;
  }

  async addCommand(deviceId: string, command: InsertBotCommand): Promise<void> {
    if (!this.commands.has(deviceId)) {
      this.commands.set(deviceId, []);
    }
    this.commands.get(deviceId)!.push(command);
  }

  async clearCommands(deviceId: string): Promise<void> {
    this.commands.set(deviceId, []);
  }

  async registerDevice(device: InsertDeviceInfo): Promise<void> {
    this.devices.set(device.deviceId, device);
  }

  async getConnectedDevices(): Promise<DeviceInfo[]> {
    return Array.from(this.devices.values()).filter(d => d.isConnected);
  }

  async updateDeviceStatus(deviceId: string, isConnected: boolean): Promise<void> {
    const device = this.devices.get(deviceId);
    if (device) {
      device.isConnected = isConnected;
      device.lastSeen = new Date().toISOString();
    }
  }
}

export const storage = new MemStorage();