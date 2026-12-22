/** What the drone feels, in words and units people know. */

export function showFeelings(parent: HTMLElement) {
  const names = ['Speed', 'Leaning', 'Side', 'Height'];
  const values = names.map((name) => {
    const label = document.createElement('dt');
    const value = document.createElement('dd');
    label.textContent = name;
    parent.append(label, value);
    return value;
  });

  return ([forward, left, up, lean, side, height]: Float32Array) => {
    values[0].textContent = `${Math.hypot(forward, left, up).toFixed(1)} m/s`;
    values[1].textContent = `${lean.toFixed(0)}°`;
    const metres = Math.abs(side).toFixed(1);
    values[2].textContent = metres === '0.0' ? 'in the middle' : `${metres} m ${side > 0 ? 'left' : 'right'} of the middle`;
    values[3].textContent = `${height.toFixed(1)} m`;
  };
}
