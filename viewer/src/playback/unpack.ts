/** Unpacks the numbers of a flight. simulation/storm_pilot/flights/pack.py explains how they were packed. */

export interface PackedArray {
  name: string;
  shape: [moments: number, drones: number, numbers: number];
  step: number; // the numbers are saved as whole steps of this size
}

export async function unpack(file: Response, arrays: PackedArray[]): Promise<Record<string, Float32Array>> {
  const unzipped = file.body!.pipeThrough(new DecompressionStream('gzip'));
  const changes = new Int16Array(await new Response(unzipped).arrayBuffer());

  const unpacked: Record<string, Float32Array> = {};
  let next = 0;
  for (const { name, shape, step } of arrays) {
    const [moments, drones, numbers] = shape;
    const values = new Float32Array(moments * drones * numbers);
    // In the file, all moments of one number stand together. Here they are sorted by moment, as the viewer needs them.
    for (let number = 0; number < numbers; number++) {
      for (let drone = 0; drone < drones; drone++) {
        let steps = 0;
        for (let moment = 0; moment < moments; moment++) {
          steps += changes[next++];
          values[(moment * drones + drone) * numbers + number] = steps * step;
        }
      }
    }
    unpacked[name] = values;
  }
  return unpacked;
}
