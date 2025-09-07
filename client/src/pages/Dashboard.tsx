import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Play, Pause, Square, Smartphone, Target, Coins, Zap } from 'lucide-react';
import { GameState, BotCommand } from '@shared/schema';

function Dashboard() {
  const [deviceId] = useState(() => localStorage.getItem('deviceId') || 'mobile-device-1');
  const queryClient = useQueryClient();

  // Get game state
  const { data: gameState, isLoading } = useQuery({
    queryKey: ['gameState', deviceId],
    queryFn: async (): Promise<GameState | null> => {
      const response = await fetch(`/api/game-state/${deviceId}`);
      if (!response.ok) return null;
      return response.json();
    },
    refetchInterval: 1000, // Update every second
  });

  // Send bot command
  const sendCommand = useMutation({
    mutationFn: async (command: BotCommand) => {
      const response = await fetch(`/api/commands/${deviceId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(command),
      });
      if (!response.ok) throw new Error('Failed to send command');
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gameState', deviceId] });
    },
  });

  // Auto-start simulation if no game state exists
  useEffect(() => {
    if (!gameState && !isLoading) {
      // Initialize default game state
      const initialState: GameState = {
        isRunning: false,
        tokensEarned: 0,
        shotsCount: 0,
        gameTime: 0,
        strategy: 'balanced',
        targetDetected: false,
        lastAction: 'Initialized',
      };
      
      fetch(`/api/game-state/${deviceId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(initialState),
      });
    }
  }, [gameState, isLoading, deviceId]);

  const handleStart = () => {
    sendCommand.mutate({ action: 'start', strategy: 'balanced' });
  };

  const handleStop = () => {
    sendCommand.mutate({ action: 'stop' });
  };

  const handlePause = () => {
    sendCommand.mutate({ action: 'pause' });
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-white text-xl">Loading Treasure Bot...</div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">🏴‍☠️ Treasure Bot Control</h1>
        <p className="text-blue-200">Automated Treasure Masters Gaming</p>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 text-center">
          <Coins className="w-8 h-8 text-yellow-400 mx-auto mb-2" />
          <h3 className="text-white font-semibold">Tokens Earned</h3>
          <p className="text-2xl font-bold text-yellow-400">{gameState?.tokensEarned?.toLocaleString() || 0}</p>
        </div>

        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 text-center">
          <Target className="w-8 h-8 text-red-400 mx-auto mb-2" />
          <h3 className="text-white font-semibold">Shots Fired</h3>
          <p className="text-2xl font-bold text-red-400">{gameState?.shotsCount || 0}</p>
        </div>

        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 text-center">
          <Zap className="w-8 h-8 text-green-400 mx-auto mb-2" />
          <h3 className="text-white font-semibold">Strategy</h3>
          <p className="text-lg font-bold text-green-400 capitalize">{gameState?.strategy || 'balanced'}</p>
        </div>

        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 text-center">
          <Smartphone className="w-8 h-8 text-blue-400 mx-auto mb-2" />
          <h3 className="text-white font-semibold">Status</h3>
          <p className={`text-lg font-bold ${gameState?.isRunning ? 'text-green-400' : 'text-gray-400'}`}>
            {gameState?.isRunning ? 'Running' : 'Stopped'}
          </p>
        </div>
      </div>

      {/* Control Panel */}
      <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 mb-8">
        <h2 className="text-2xl font-bold text-white mb-6">Bot Controls</h2>
        
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button
            onClick={handleStart}
            disabled={gameState?.isRunning || sendCommand.isPending}
            className="flex items-center justify-center gap-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
            data-testid="button-start"
          >
            <Play className="w-5 h-5" />
            Start Bot
          </button>

          <button
            onClick={handlePause}
            disabled={!gameState?.isRunning || sendCommand.isPending}
            className="flex items-center justify-center gap-2 bg-yellow-600 hover:bg-yellow-700 disabled:bg-gray-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
            data-testid="button-pause"
          >
            <Pause className="w-5 h-5" />
            Pause
          </button>

          <button
            onClick={handleStop}
            disabled={!gameState?.isRunning || sendCommand.isPending}
            className="flex items-center justify-center gap-2 bg-red-600 hover:bg-red-700 disabled:bg-gray-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
            data-testid="button-stop"
          >
            <Square className="w-5 h-5" />
            Stop Bot
          </button>
        </div>
      </div>

      {/* Activity Log */}
      <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8">
        <h2 className="text-2xl font-bold text-white mb-6">Activity Log</h2>
        <div className="space-y-2">
          <div className="text-gray-300">
            <span className="text-blue-400">[{new Date().toLocaleTimeString()}]</span> {gameState?.lastAction || 'Waiting for commands...'}
          </div>
          {gameState?.targetDetected && (
            <div className="text-gray-300">
              <span className="text-green-400">[{new Date().toLocaleTimeString()}]</span> Target detected - calculating shot
            </div>
          )}
        </div>
      </div>

      {/* Instructions */}
      <div className="bg-white/5 backdrop-blur-lg rounded-xl p-6 mt-8">
        <h3 className="text-xl font-bold text-white mb-4">📱 Mobile Device Setup</h3>
        <div className="text-gray-300 space-y-2">
          <p>1. Open Treasure Masters app on your mobile device</p>
          <p>2. Install the companion script (download from settings)</p>
          <p>3. Enable accessibility permissions for automation</p>
          <p>4. Keep both the game and this dashboard open</p>
          <p>5. Click "Start Bot" to begin automated gameplay</p>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;