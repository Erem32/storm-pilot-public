/** What the drone feels, in words and units people know. */

export function showFeelings(parent: HTMLElement) {
  const names = ['Speed', 'Leaning', 'Side', 'Height', 'Push of the air'];
  const values = names.map((name) => {
    const label = document.createElement('dt');
    const value = document.createElement('dd');
    label.textContent = name;
    parent.append(label, value);
    return value;
  });
  const air = values[4];

  return ([forward, left, up, lean, side, height]: Float32Array, push?: Float32Array) => {
    air.hidden = (air.previousElementSibling as HTMLElement).hidden = !push;
    if (push) air.textContent = describePush(push);
    values[0].textContent = `${Math.hypot(forward, left, up).toFixed(1)} m/s`;
    values[1].textContent = `${lean.toFixed(0)}°`;
    const metres = Math.abs(side).toFixed(1);
    values[2].textContent = metres === '0.0' ? 'in the middle' : `${metres} m ${side > 0 ? 'left' : 'right'} of the middle`;
    values[3].textContent = `${height.toFixed(1)} m`;
  };
}

/** The strongest direction and how much of the drone's own weight that is. Below 5% nobody would notice it. */
function describePush([forward, left, up]: Float32Array): string {
  const directions: [string, number][] = [
    [forward > 0 ? 'forward' : 'back', forward],
    [left > 0 ? 'left' : 'right', left],
    [up > 0 ? 'up' : 'down', up],
  ];
  const [name, strength] = directions.reduce((a, b) => (Math.abs(b[1]) > Math.abs(a[1]) ? b : a));
  const part = Math.abs(strength) / 9.81;
  return part < 0.05 ? 'almost nothing' : `${(part * 100).toFixed(0)}% of its weight, ${name}`;
}
