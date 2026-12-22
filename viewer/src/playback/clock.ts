/** The time bar: play, pause, speed and the slider. Time is counted in saved moments, not in seconds. */

const element = <T extends HTMLElement>(id: string) => document.querySelector<T>(`#${id}`)!;

/** A setting of the computer, for people who feel sick when things move. */
const wantsLessMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

export function createClock() {
  const button = element<HTMLButtonElement>('play');
  const slider = element<HTMLInputElement>('time');
  const text = element<HTMLSpanElement>('seconds');
  const speed = element<HTMLSelectElement>('speed');

  let moment = 0;
  let last = 0;
  let momentsPerSecond = 15;
  let playing = false;

  function setPlaying(value: boolean) {
    playing = value;
    button.textContent = playing ? 'Pause' : 'Play';
    // While paused, show exactly what Python saved and nothing in between.
    if (!playing) moment = Math.round(moment);
  }

  button.addEventListener('click', () => {
    if (!playing && moment >= last) moment = 0;
    setPlaying(!playing);
  });
  slider.addEventListener('input', () => {
    moment = Number(slider.value);
    setPlaying(false);
  });
  window.addEventListener('keydown', (event) => {
    if (event.code !== 'Space' || event.target instanceof HTMLButtonElement) return;
    event.preventDefault();
    button.click();
  });

  return {
    /** Starts a new flight from the beginning. */
    restart(moments: number, perSecond: number) {
      last = moments - 1;
      momentsPerSecond = perSecond;
      moment = 0;
      slider.max = String(last);
      setPlaying(last > 0 && !wantsLessMotion.matches);
    },
    finished: () => last > 0 && moment >= last,
    /** Moves the time forward and returns the moment to draw. 2.5 is halfway between moment 2 and 3. */
    tick(seconds: number): number {
      if (playing) moment = Math.min(last, moment + seconds * momentsPerSecond * Number(speed.value));
      if (playing && moment >= last) setPlaying(false);
      slider.value = String(moment);
      text.textContent = `${(moment / momentsPerSecond).toFixed(1)} s`;
      return moment;
    },
  };
}
