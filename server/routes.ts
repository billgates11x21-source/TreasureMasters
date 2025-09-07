import express from 'express';
import { storage } from './storage';
import { insertGameStateSchema, insertBotCommandSchema, insertDeviceInfoSchema } from '@shared/schema';

const router = express.Router();

// Device management
router.post('/api/devices/register', async (req, res) => {
  try {
    const device = insertDeviceInfoSchema.parse(req.body);
    await storage.registerDevice(device);
    res.json({ success: true });
  } catch (error) {
    res.status(400).json({ error: 'Invalid device data' });
  }
});

router.get('/api/devices', async (req, res) => {
  try {
    const devices = await storage.getConnectedDevices();
    res.json(devices);
  } catch (error) {
    res.status(500).json({ error: 'Failed to get devices' });
  }
});

router.put('/api/devices/:deviceId/status', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const { isConnected } = req.body;
    await storage.updateDeviceStatus(deviceId, isConnected);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: 'Failed to update device status' });
  }
});

// Game state management
router.get('/api/game-state/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const state = await storage.getGameState(deviceId);
    res.json(state);
  } catch (error) {
    res.status(500).json({ error: 'Failed to get game state' });
  }
});

router.put('/api/game-state/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const state = insertGameStateSchema.parse(req.body);
    await storage.updateGameState(deviceId, state);
    res.json({ success: true });
  } catch (error) {
    res.status(400).json({ error: 'Invalid game state data' });
  }
});

// Bot commands
router.get('/api/commands/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const command = await storage.getLatestCommand(deviceId);
    res.json(command);
  } catch (error) {
    res.status(500).json({ error: 'Failed to get commands' });
  }
});

router.post('/api/commands/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const command = insertBotCommandSchema.parse(req.body);
    await storage.addCommand(deviceId, command);
    res.json({ success: true });
  } catch (error) {
    res.status(400).json({ error: 'Invalid command data' });
  }
});

router.delete('/api/commands/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    await storage.clearCommands(deviceId);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: 'Failed to clear commands' });
  }
});

export default router;