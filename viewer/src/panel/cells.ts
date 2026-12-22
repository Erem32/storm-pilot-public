/** The 8 cells of the brain. White is a positive signal, red a negative one, dark is silent. */

export function showCells(parent: HTMLElement) {
  const lights = Array.from({ length: 8 }, () => {
    const cell = document.createElement('span');
    const light = document.createElement('i');
    cell.append(light);
    parent.append(cell);
    return light;
  });

  return (signals: Float32Array) => {
    lights.forEach((light, i) => {
      light.style.background = signals[i] >= 0 ? 'var(--text)' : 'var(--signal)';
      light.style.opacity = Math.abs(signals[i]).toFixed(2);
    });
  };
}
