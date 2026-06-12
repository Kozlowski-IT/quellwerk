import './style.css';
import { listDocuments, search, type SearchHit } from './api';

const EXAMPLES = [
  'Wie viele Urlaubstage habe ich?',
  'Wie lange werden Backups aufbewahrt?',
  'Was gilt für private Gerätenutzung?',
  'Wer genehmigt Dienstreisen?',
];

const form = document.getElementById('search-form') as HTMLFormElement;
const input = document.getElementById('query') as HTMLInputElement;
const results = document.getElementById('results') as HTMLElement;
const status = document.getElementById('status') as HTMLElement;
const chips = document.getElementById('chips') as HTMLElement;
const hero = document.getElementById('hero') as HTMLElement;

// ── theme (system default, remembered choice) ─────────────────────
const themeButton = document.getElementById('theme-toggle') as HTMLButtonElement;
let theme =
  localStorage.getItem('qw.theme') ??
  (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
const applyTheme = () => {
  document.documentElement.setAttribute('data-theme', theme);
  themeButton.textContent = theme === 'dark' ? '☀' : '☾';
  themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
};
applyTheme();
themeButton.addEventListener('click', () => {
  theme = theme === 'dark' ? 'light' : 'dark';
  localStorage.setItem('qw.theme', theme);
  applyTheme();
});

// ── '/' focuses the search box ────────────────────────────────────
document.addEventListener('keydown', (event) => {
  if (event.key === '/' && document.activeElement !== input) {
    event.preventDefault();
    input.focus();
  }
});

// ── example chips ─────────────────────────────────────────────────
for (const example of EXAMPLES) {
  const chip = document.createElement('button');
  chip.type = 'button';
  chip.className = 'chip';
  chip.textContent = example;
  chip.addEventListener('click', () => {
    input.value = example;
    void runSearch(example);
  });
  chips.appendChild(chip);
}

// ── document inventory ────────────────────────────────────────────
void (async () => {
  try {
    const docs = await listDocuments();
    (document.getElementById('doc-count') as HTMLElement).textContent =
      `· ${docs.length} Dokumente`;
    const grid = document.getElementById('doc-grid') as HTMLElement;
    grid.innerHTML = docs
      .map(
        (doc) => `
        <article class="doc-card">
          <span class="doc-tag">DOKUMENT</span>
          <h3>${escapeHtml(doc.title)}</h3>
          <span class="doc-meta">${doc.sections} Abschnitte</span>
        </article>`,
      )
      .join('');
  } catch {
    /* inventory is decorative — search still works */
  }
})();

// ── search flow ───────────────────────────────────────────────────
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const query = input.value.trim();
  if (query.length >= 2) void runSearch(query);
});

async function runSearch(query: string): Promise<void> {
  hero.classList.add('compact');
  status.textContent = 'Durchsuche den Bestand …';
  results.innerHTML = skeletons(3);
  try {
    const result = await search(query);
    renderHits(result.hits, query);
  } catch (error) {
    results.innerHTML = '';
    status.textContent =
      error instanceof Error && error.message === 'rate-limit'
        ? 'Zu viele Anfragen, bitte einen Moment warten.'
        : 'Der Server ist gerade nicht erreichbar.';
  }
}

function renderHits(hits: SearchHit[], query: string): void {
  if (hits.length === 0) {
    status.textContent = '';
    results.innerHTML = `
      <div class="none">
        <p>Zu „${escapeHtml(query)}" wurde keine passende Stelle gefunden.</p>
        <p class="hint">Die Suche versteht ganze Fragen, formuliere konkreter oder anders.</p>
      </div>`;
    return;
  }
  const documents = new Set(hits.map((hit) => hit.document)).size;
  status.textContent = `${hits.length} Fundstellen in ${documents} ${documents === 1 ? 'Dokument' : 'Dokumenten'}`;
  results.innerHTML = `<ol class="hits">${hits
    .map((hit, index) => hitCard(hit, index, query))
    .join('')}</ol>`;
}

function hitCard(hit: SearchHit, index: number, query: string): string {
  const percent = Math.round(hit.score * 100);
  const high = hit.score >= 0.8 ? ' high' : '';
  return `
    <li class="hit" id="quelle-${index + 1}" style="--i:${index}">
      <header>
        <span class="hit-number">${index + 1}</span>
        <span class="hit-doc">${escapeHtml(hit.title)}</span>
        <span class="hit-path">${escapeHtml(hit.section)}</span>
      </header>
      <p class="passage">${highlight(hit.text, query)}</p>
      <footer>
        <span class="score mono" aria-label="Relevanz ${percent} Prozent">
          <span class="score-track"><span class="score-fill${high}" style="--score:${percent}%"></span></span>
          ${percent}&thinsp;%
        </span>
      </footer>
    </li>`;
}

/** mark sentences that share meaningful words with the query */
function highlight(text: string, query: string): string {
  const words = query
    .toLowerCase()
    .replace(/[?!.,]/g, '')
    .split(/\s+/)
    .filter((word) => word.length > 3);
  return text
    .split(/(?<=[.!?])\s+/)
    .map((sentence) => {
      const safe = escapeHtml(sentence);
      const lower = sentence.toLowerCase();
      const isRelevant = words.some((word) => lower.includes(word.slice(0, 5)));
      return isRelevant ? `<mark>${safe}</mark>` : safe;
    })
    .join(' ');
}

function skeletons(count: number): string {
  return Array.from({ length: count })
    .map(
      () => `
      <div class="skeleton">
        <span class="bone" style="width:40%"></span>
        <span class="bone" style="width:100%"></span>
        <span class="bone" style="width:85%"></span>
        <span class="bone" style="width:60%"></span>
      </div>`,
    )
    .join('');
}

function escapeHtml(value: string): string {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}
