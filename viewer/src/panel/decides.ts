/** The decision as three bars. The middle of a bar means "don't move in this direction". */

const FASTEST = 6; // metres per second, the full length of a bar
const DIRECTIONS = [
  { plus: 'Forward', minus: 'Backward', side: 'right' },
  { plus: 'Left', minus: 'Right', side: 'left' },
  { plus: 'Up', minus: 'Down', side: 'right' },
];

export function showDecision(parent: HTMLElement) {
  const bars = DIRECTIONS.map(() => {
    const bar = document.createElement('div');
    bar.className = 'bar';
    bar.innerHTML = '<p><span></span><span></span></p><div><i></i></div>';
    parent.append(bar);
    const [name, value] = bar.querySelectorAll('span');
    return { name, value, fill: bar.querySelector('i')! };
  });

  return (wish: Float32Array) => {
    DIRECTIONS.forEach(({ plus, minus, side }, i) => {
      const { name, value, fill } = bars[i];
      const speed = wish[i];
      name.textContent = speed >= 0 ? plus : minus;
      value.textContent = `${Math.abs(speed).toFixed(1)} m/s`;
      // "Left" fills the bar to the left, everything else that is positive fills it to the right.
      const toTheRight = speed >= 0 === (side === 'right');
      fill.style.width = `${Math.min(Math.abs(speed) / FASTEST, 1) * 50}%`;
      fill.style.left = toTheRight ? '50%' : 'auto';
      fill.style.right = toTheRight ? 'auto' : '50%';
    });
  };
}
