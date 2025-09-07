import { createServer as createViteServer } from 'vite';
import { Express } from 'express';
import path from 'path';
import { Server } from 'http';

export async function setupVite(app: Express, server: Server) {
  const vite = await createViteServer({
    server: { middlewareMode: true },
    appType: 'spa',
    root: path.resolve(process.cwd(), 'client'),
  });

  app.use(vite.ssrFixStacktrace);
  app.use(vite.middlewares);
}

export function serveStatic(app: Express) {
  const path = require('path');
  const express = require('express');
  
  app.use(express.static(path.join(process.cwd(), 'dist/client')));
  
  app.get('*', (req, res) => {
    res.sendFile(path.join(process.cwd(), 'dist/client/index.html'));
  });
}