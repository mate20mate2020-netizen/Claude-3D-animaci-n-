// Servidor estático mínimo para cargar módulos ES desde /src, /audio y /node_modules
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wav': 'audio/wav', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg' };
export function serve(root, port = 0) {
  return new Promise((res) => {
    const srv = http.createServer((req, resp) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p === '/') p = '/src/index.html';
      if (!p.startsWith('/node_modules') && !p.startsWith('/audio') && !p.startsWith('/src')) p = '/src' + p;
      const f = path.join(root, p);
      if (!f.startsWith(root) || !fs.existsSync(f)) { resp.writeHead(404); return resp.end(); }
      resp.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
      fs.createReadStream(f).pipe(resp);
    });
    srv.listen(port, '127.0.0.1', () => res(srv));
  });
}
if (process.argv[1] && process.argv[1].endsWith('server.mjs')) {
  const s = await serve(path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), 8080);
  console.log('http://127.0.0.1:8080/?play');
}
