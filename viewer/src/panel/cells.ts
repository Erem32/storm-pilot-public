/** The cells of the brain: 8, or 256 in the champion. White is a positive signal, red a negative one, dark is silent. */

export function showCells(parent: HTMLElement, count: number) {
  const lights = Array.from({ length: count }, () => document.createElement('i'));
  parent.classList.toggle('many', count > 32);
  parent.replaceChildren(
    ...lights.map((light) => {
      const cell = document.createElement('span');
      cell.append(light);
      return cell;
    }),
  );

  return (signals: Float32Array) => {
    lights.forEach((light, i) => {
      light.style.background = signals[i] >= 0 ? 'var(--text)' : 'var(--signal)';
      light.style.opacity = Math.abs(signals[i]).toFixed(2);
    });
  };
}
