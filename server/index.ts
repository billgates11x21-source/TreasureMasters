import express from 'express';
import cors from 'cors';
import { WebSocketServer } from 'ws';
import http from 'http';
import routes from './routes';
import { setupVite, serveStatic } from './vite';

const app = express();
const server = http.createServer(app);

// WebSocket for real-time communication
const wss = new WebSocketServer({ server });

app.use(cors());
app.use(express.json());

// API routes
app.use(routes);

// Setup Vite dev server or static files
if (process.env.NODE_ENV === 'production') {
  serveStatic(app);
} else {
  setupVite(app, server);
}

// WebSocket connection handling
wss.on('connection', (ws) => {
  console.log('New WebSocket connection');
  
  ws.on('message', (message) => {
    try {
      const data = JSON.parse(message.toString());
      
      // Broadcast to all connected clients (for real-time updates)
      wss.clients.forEach((client) => {
        if (client !== ws && client.readyState === ws.OPEN) {
          client.send(message);
        }
      });
    } catch (error) {
      console.error('WebSocket message error:', error);
    }
  });
  
  ws.on('close', () => {
    console.log('WebSocket connection closed');
  });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, '0.0.0.0', () => {
  console.log(`🚀 Treasure Bot Control Server running on port ${PORT}`);
  console.log(`📱 Mobile Dashboard: http://localhost:${PORT}`);
});