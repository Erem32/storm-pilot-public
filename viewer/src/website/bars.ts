/** Two bars for every difficulty: our drone in yellow, the one it is compared with in grey. */
import { GAPS, type Finished, type Results } from './results';

const percent = (part: number) => `${Math.round(part * 100)}%`;

export function drawBars(parent: HTMLElement, results: Results, ours: [string, Finished], other: [string, Finished]) {
  parent.classList.add('bars');
  parent.replaceChildren(
    ...GAPS.map((gap) => {
      const group = document.createElement('div');
      const title = document.createElement('p');
      title.textContent = `Gaps of ${results.gaps[gap]} m`;
      group.append(title, bar(...ours, gap, results.courses, true), bar(...other, gap, results.courses, false));
      return group;
    }),
  );
}

function bar(name: string, finished: Finished, gap: keyof Finished, courses: number, isOurs: boolean): HTMLElement {
  const row = document.createElement('div');
  row.className = isOurs ? 'row ours' : 'row';
  row.title = `${name}: finished ${Math.round(finished[gap] * courses)} of ${courses} courses`;
  const track = document.createElement('i');
  const fill = document.createElement('b');
  fill.style.width = percent(finished[gap]);
  track.append(fill);
  const [label, value] = [document.createElement('span'), document.createElement('span')];
  label.textContent = name;
  value.textContent = percent(finished[gap]);
  row.append(label, track, value);
  return row;
}

/** The same numbers and all others, for everybody who wants to read them exactly. */
export function drawTable(table: HTMLTableElement, results: Results, rows: [string, Finished][]) {
  const addRow = (parent: HTMLTableSectionElement, cells: string[], tag: 'th' | 'td') => {
    const row = parent.insertRow();
    cells.forEach((text, i) => {
      const cell = document.createElement(i === 0 ? 'th' : tag);
      cell.textContent = text;
      row.append(cell);
    });
  };
  addRow(table.createTHead(), ['Pilot', ...GAPS.map((gap) => `${results.gaps[gap]} m gaps`)], 'th');
  const body = table.createTBody();
  for (const [name, finished] of rows) addRow(body, [name, ...GAPS.map((gap) => percent(finished[gap]))], 'td');
}
