/** Takes pictures from the film studio in the browser and lets FFmpeg join them into runs/videos/<name>.mp4. */
import { spawn, type ChildProcessByStdio } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, renameSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Readable, Writable } from 'node:stream';
import ffmpeg from 'ffmpeg-static';
import type { Plugin } from 'vite';

const FFMPEG = ffmpeg as unknown as string;

const unfinished = (path: string) => path.replace('.mp4', '-unfinished.mp4');

/** A second, much smaller file for the website, for example learning-small.mp4. */
async function makeSmall(path: string) {
  const options = ['-y', '-i', path, '-vf', 'scale=1280:-2,fps=30', '-crf', '30', '-preset', 'slow'];
  options.push('-movflags', '+faststart', path.replace('.mp4', '-small.mp4'));
  const [exitCode] = await once(spawn(FFMPEG, options, { stdio: 'ignore' }), 'close');
  if (exitCode !== 0) throw new Error('The small version of the film failed');
}

export function filmServer(runs: string): Plugin {
  let film: { path: string; process: ChildProcessByStdio<Writable, null, Readable>; errors: string } | undefined;

  function start(name: string, speed: string) {
    if (!/^[\w-]+$/.test(name) || !/^\d+$/.test(speed)) throw new Error('Bad name or speed');
    film?.process.kill();
    mkdirSync(resolve(runs, 'videos'), { recursive: true });
    const path = resolve(runs, 'videos', `${name}.mp4`);
    const options = ['-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', speed, '-i', '-'];
    options.push('-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', unfinished(path));
    const process = spawn(FFMPEG, options, { stdio: ['pipe', 'ignore', 'pipe'] });
    const next = { path, process, errors: '' };
    process.stderr.on('data', (text) => (next.errors = (next.errors + text).slice(-1000)));
    process.stdin.on('error', () => {}); // stop() reports what went wrong
    film = next;
  }

  async function stop(): Promise<string> {
    if (!film) throw new Error('No film was started');
    const { path, process, errors } = film;
    film = undefined;
    process.stdin.end();
    if (process.exitCode === null) await once(process, 'close');
    if (process.exitCode !== 0) throw new Error(errors);
    renameSync(unfinished(path), path); // an old film is only replaced by a complete one
    await makeSmall(path);
    return path;
  }

  return {
    name: 'film-server',
    configureServer(server) {
      server.httpServer?.on('close', () => film?.process.kill());
      server.middlewares.use('/film-server', async (request, response) => {
        const address = new URL(request.url ?? '/', 'http://localhost');
        try {
          if (request.method !== 'POST') throw new Error('Only the film studio uses this address');
          if (address.pathname === '/start') {
            start(address.searchParams.get('name') ?? '', address.searchParams.get('speed') ?? '');
          } else if (address.pathname === '/picture') {
            if (!film) throw new Error('No film was started');
            for await (const part of request) {
              if (!film.process.stdin.write(part)) await once(film.process.stdin, 'drain');
            }
          } else if (address.pathname === '/stop') {
            response.end(await stop());
            return;
          }
          response.end();
        } catch (error) {
          response.statusCode = 500;
          response.end(String(error));
        }
      });
    },
  };
}
