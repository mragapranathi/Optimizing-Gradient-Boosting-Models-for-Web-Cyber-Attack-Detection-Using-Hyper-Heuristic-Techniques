import { spawn, type ChildProcess } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express from 'express';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT || 3000);
const FASTAPI_HOST = '127.0.0.1';
const FASTAPI_PORT = Number(process.env.FASTAPI_PORT || 8001);
const EXTERNAL_BACKEND_URL = process.env.FASTAPI_URL || '';

let fastApiProc: ChildProcess | null = null;
let fastApiReady = false;

function findPythonExecutable(): string | null {
  const candidates = [
    path.join(__dirname, 'backend', '.venv', 'bin', 'python'),
    path.join(__dirname, 'backend', '.venv', 'bin', 'python3'),
    'python3',
  ];
  for (const candidate of candidates) {
    if (candidate === 'python3' || fs.existsSync(candidate)) {
      return candidate;
    }
  }
  return null;
}

async function waitForFastApi(maxWaitMs = 30000): Promise<boolean> {
  const start = Date.now();
  while (Date.now() - start < maxWaitMs) {
    try {
      const res = await fetch(`http://${FASTAPI_HOST}:${FASTAPI_PORT}/api/health`);
      if (res.ok) {
        fastApiReady = true;
        return true;
      }
    } catch {
      // Backend still warming up
    }
    await new Promise((r) => setTimeout(r, 350));
  }
  return false;
}

function startFastApiBackend(): void {
  if (EXTERNAL_BACKEND_URL) {
    fastApiReady = true;
    return;
  }
  const py = findPythonExecutable();
  if (!py) {
    console.warn('Python executable not found; FastAPI subprocess skipped.');
    return;
  }

  const backendDir = path.join(__dirname, 'backend');
  fastApiProc = spawn(
    py,
    ['-m', 'uvicorn', 'app.main:app', '--host', FASTAPI_HOST, '--port', String(FASTAPI_PORT)],
    {
      cwd: backendDir,
      stdio: ['ignore', 'pipe', 'pipe'],
      env: { ...process.env, PYTHONUNBUFFERED: '1' },
    }
  );

  fastApiProc.stdout?.on('data', (chunk) => {
    process.stdout.write(`[FastAPI] ${chunk}`);
  });
  fastApiProc.stderr?.on('data', (chunk) => {
    process.stderr.write(`[FastAPI] ${chunk}`);
  });
  fastApiProc.on('exit', (code) => {
    fastApiReady = false;
    console.error(`[FastAPI] exited with code ${code}`);
  });
}

function proxyToFastApi(req: express.Request, res: express.Response): void {
  const targetUrl = EXTERNAL_BACKEND_URL
    ? new URL(req.originalUrl, EXTERNAL_BACKEND_URL)
    : null;

  const options: http.RequestOptions = {
    hostname: targetUrl ? targetUrl.hostname : FASTAPI_HOST,
    port: targetUrl ? Number(targetUrl.port || (targetUrl.protocol === 'https:' ? 443 : 80)) : FASTAPI_PORT,
    path: req.originalUrl,
    method: req.method,
    headers: {
      ...req.headers,
      host: targetUrl ? targetUrl.host : `${FASTAPI_HOST}:${FASTAPI_PORT}`,
    },
  };

  const proxyReq = http.request(options, (proxyRes) => {
    res.status(proxyRes.statusCode || 500);
    for (const [key, value] of Object.entries(proxyRes.headers)) {
      if (value !== undefined) {
        res.setHeader(key, value);
      }
    }
    proxyRes.pipe(res);
  });

  proxyReq.on('error', (err) => {
    console.error('FastAPI proxy error:', err.message);
    if (!res.headersSent) {
      res.status(502).json({
        detail: 'ML inference service is unavailable. Ensure FastAPI backend is running.',
      });
    }
  });

  req.pipe(proxyReq);
}

async function createServer() {
  startFastApiBackend();
  const fastApiPromise = EXTERNAL_BACKEND_URL
    ? Promise.resolve(true)
    : waitForFastApi(30000).then((ok) => {
        console.log(
          ok
            ? `FastAPI ML backend ready on port ${FASTAPI_PORT}.`
            : `FastAPI ML backend did not report healthy in time.`
        );
        return ok;
      });

  const app = express();

  app.use(['/api', '/docs', '/redoc', '/openapi.json'], async (req, res) => {
    if (!fastApiReady && !EXTERNAL_BACKEND_URL) {
      await fastApiPromise;
    }
    proxyToFastApi(req, res);
  });

  let viteInstance: { close: () => Promise<void> } | null = null;
  if (process.env.NODE_ENV !== 'production') {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true, hmr: false, ws: false },
      appType: 'spa',
    });
    viteInstance = vite;
    app.use(vite.middlewares);
  } else {
    const distDir = path.join(__dirname, 'dist');
    app.use(express.static(distDir));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(distDir, 'index.html'));
    });
  }

  const server = app.listen(PORT, '0.0.0.0', () => {
    console.log(`CyberSentinel IDS listening on http://0.0.0.0:${PORT}`);
  });

  const shutdown = async () => {
    if (fastApiProc && !fastApiProc.killed) {
      fastApiProc.kill('SIGTERM');
    }
    if (viteInstance) {
      await viteInstance.close().catch(() => {});
    }
    server.close(() => process.exit(0));
  };

  process.on('SIGINT', () => {
    void shutdown();
  });
  process.on('SIGTERM', () => {
    void shutdown();
  });
}

createServer().catch((err) => {
  console.error('Failed to start server:', err);
  process.exit(1);
});
