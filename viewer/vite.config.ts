import { createReadStream, existsSync, statSync } from 'node:fs';
import { resolve, sep } from 'node:path';
import { pipeline } from 'node:stream';
import { defineConfig, type Plugin } from 'vite';
import { filmServer } from './film-server';

const RUNS = resolve(import.meta.dirname, '../runs');

/** Lets the browser read the files that Python wrote, under the address /runs/. */
function serveRuns(): Plugin {
  return {
    name: 'serve-runs',
    configureServer(server) {
      server.middlewares.use('/runs', (request, response) => {
        const address = new URL(request.url ?? '/', 'http://localhost');
        const file = resolve(RUNS, '.' + decodeURIComponent(address.pathname));
        const allowed = file.startsWith(RUNS + sep) && existsSync(file) && statSync(file).isFile();
        if (!allowed) {
          response.statusCode = 404;
          response.end();
          return;
        }
        response.setHeader('Cache-Control', 'no-store');
        // Unlike pipe, pipeline also closes the file when the browser cancels. An open file would block the training.
        pipeline(createReadStream(file), response, () => {});
      });
    },
  };
}

export default defineConfig({
  plugins: [serveRuns(), filmServer(RUNS)],
  base: './', // the public page works in any folder of a website
  build: { rolldownOptions: { input: 'website.html' } }, // only the public page is published, not the viewer
});
