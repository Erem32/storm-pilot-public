/** The viewer starts here. It only draws what Python wrote into runs/. */
import { createStage } from './scene/stage';

const stage = createStage(document.querySelector<HTMLCanvasElement>('#stage')!);
const message = document.querySelector<HTMLParagraphElement>('#message')!;

const answer = await fetch('/runs/hello.json');
if (answer.ok) {
  const hello: { written_at: string } = await answer.json();
  message.textContent = `Python wrote this at ${hello.written_at}`;
} else {
  message.textContent = 'No file yet. Run: python -m storm_pilot hello';
}

stage.start();
