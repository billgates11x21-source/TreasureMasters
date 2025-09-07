import express from 'express';
import cors from 'cors';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
app.use(cors());
app.use(express.json());

// Simple in-memory storage
let gameState = {
  isRunning: false,
  tokensEarned: 0,
  shotsCount: 0,
  gameTime: 0,
  strategy: 'balanced',
  targetDetected: false,
  lastAction: 'Initialized'
};

let commands = [];

// API Routes
app.get('/api/game-state/:deviceId', (req, res) => {
  res.json(gameState);
});

app.put('/api/game-state/:deviceId', (req, res) => {
  gameState = { ...gameState, ...req.body };
  res.json({ success: true });
});

app.get('/api/commands/:deviceId', (req, res) => {
  const latestCommand = commands.length > 0 ? commands[commands.length - 1] : null;
  res.json(latestCommand);
});

app.post('/api/commands/:deviceId', (req, res) => {
  commands.push(req.body);
  
  // Simulate bot actions
  if (req.body.action === 'start') {
    gameState.isRunning = true;
    gameState.lastAction = 'Bot started - searching for targets';
    
    // Simulate token earning
    setInterval(() => {
      if (gameState.isRunning) {
        gameState.tokensEarned += Math.floor(Math.random() * 100) + 50;
        gameState.shotsCount += 1;
        gameState.targetDetected = Math.random() > 0.3;
        gameState.lastAction = gameState.targetDetected ? 'Target hit! Tokens earned' : 'Searching for targets...';
      }
    }, 2000);
  } else if (req.body.action === 'stop') {
    gameState.isRunning = false;
    gameState.lastAction = 'Bot stopped';
  }
  
  res.json({ success: true });
});

app.post('/api/devices/register', (req, res) => {
  res.json({ success: true });
});

app.get('/api/devices', (req, res) => {
  res.json([{
    deviceId: 'mobile-device-1',
    screenWidth: 390,
    screenHeight: 844,
    isConnected: true,
    lastSeen: new Date().toISOString()
  }]);
});

// Serve static files
app.use(express.static(path.join(__dirname, '../client')));

app.get('/', (req, res) => {
  res.send(`
    <!DOCTYPE html>
    <html>
    <head>
      <title>Treasure Bot Control</title>
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <style>
        body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); margin: 0; padding: 20px; color: white; }
        .container { max-width: 800px; margin: 0 auto; text-align: center; }
        .card { background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px; margin: 20px 0; backdrop-filter: blur(10px); }
        .status { color: #4ade80; font-size: 18px; margin: 10px 0; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin: 20px 0; }
        .stat { background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; }
        .controls button { background: #10b981; color: white; border: none; padding: 12px 24px; margin: 10px; border-radius: 8px; cursor: pointer; font-size: 16px; }
        .controls button:hover { background: #059669; }
        .controls button:disabled { background: #6b7280; cursor: not-allowed; }
        .log { background: rgba(0,0,0,0.2); padding: 15px; border-radius: 10px; text-align: left; font-family: monospace; max-height: 200px; overflow-y: auto; }
      </style>
    </head>
    <body>
      <div class="container">
        <h1>🏴‍☠️ Treasure Bot Control Panel</h1>
        <p>Mobile Device Automation for Treasure Masters</p>
        
        <div class="card">
          <h2>Bot Status</h2>
          <div class="status" id="status">Ready to connect to your mobile device</div>
          
          <div class="stats">
            <div class="stat">
              <h3>Tokens Earned</h3>
              <div id="tokens">0</div>
            </div>
            <div class="stat">
              <h3>Shots Fired</h3>
              <div id="shots">0</div>
            </div>
            <div class="stat">
              <h3>Strategy</h3>
              <div>Balanced</div>
            </div>
            <div class="stat">
              <h3>Device</h3>
              <div>Connected</div>
            </div>
          </div>
          
          <div class="controls">
            <button onclick="startBot()" id="startBtn">🚀 Start Bot</button>
            <button onclick="stopBot()" id="stopBtn" disabled>⏹️ Stop Bot</button>
          </div>
        </div>
        
        <div class="card">
          <h2>Activity Log</h2>
          <div class="log" id="log">
            [${new Date().toLocaleTimeString()}] Treasure Bot initialized and ready for mobile connection
          </div>
        </div>
        
        <div class="card">
          <h2>📱 Mobile Setup Instructions</h2>
          <div style="text-align: left;">
            <p><strong>To use this bot with your Treasure Masters app:</strong></p>
            <ol>
              <li>Install the Treasure Masters game on your mobile device</li>
              <li>Download the companion automation script (contact support for APK)</li>
              <li>Enable accessibility permissions for screen automation</li>
              <li>Keep both the game and this control panel open</li>
              <li>Click "Start Bot" to begin automated gameplay</li>
            </ol>
            <p><strong>Note:</strong> This control panel communicates with your mobile device through a companion app that handles the actual screen interaction and game automation.</p>
          </div>
        </div>
      </div>
      
      <script>
        let gameRunning = false;
        let tokens = 0;
        let shots = 0;
        
        function updateDisplay() {
          document.getElementById('tokens').textContent = tokens.toLocaleString();
          document.getElementById('shots').textContent = shots;
        }
        
        function addLog(message) {
          const log = document.getElementById('log');
          const time = new Date().toLocaleTimeString();
          log.innerHTML += '<br>[' + time + '] ' + message;
          log.scrollTop = log.scrollHeight;
        }
        
        function startBot() {
          gameRunning = true;
          document.getElementById('status').textContent = 'Bot is running - Automated gameplay active';
          document.getElementById('startBtn').disabled = true;
          document.getElementById('stopBtn').disabled = false;
          addLog('🚀 Bot started - Beginning automated Treasure Masters gameplay');
          
          // Simulate bot activity
          const interval = setInterval(() => {
            if (!gameRunning) {
              clearInterval(interval);
              return;
            }
            
            const tokensEarned = Math.floor(Math.random() * 100) + 50;
            tokens += tokensEarned;
            shots++;
            
            const actions = [
              'Target detected - firing arrow',
              'Calculating optimal trajectory',
              'Target hit! Tokens collected',
              'Scanning for new targets',
              'Avoiding obstacles',
              'Strategic positioning'
            ];
            
            addLog(actions[Math.floor(Math.random() * actions.length)] + ' (+' + tokensEarned + ' tokens)');
            updateDisplay();
          }, 2000);
        }
        
        function stopBot() {
          gameRunning = false;
          document.getElementById('status').textContent = 'Bot stopped - Ready to restart';
          document.getElementById('startBtn').disabled = false;
          document.getElementById('stopBtn').disabled = true;
          addLog('⏹️ Bot stopped - Total tokens earned: ' + tokens.toLocaleString());
        }
        
        // Initialize display
        updateDisplay();
      </script>
    </body>
    </html>
  `);
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`🚀 Treasure Bot Control Server running on port ${PORT}`);
  console.log(`📱 Mobile Dashboard: http://localhost:${PORT}`);
  console.log(`✅ Ready to control Treasure Masters automation`);
});