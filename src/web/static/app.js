// AI Humanizer - Frontend logic

document.addEventListener('DOMContentLoaded', () => {
    initDarkMode();
    checkHealth();
    setupListeners();
});

function setupListeners() {
    const input = document.getElementById('input-text');
    const slider = document.getElementById('strength-slider');

    input.addEventListener('input', () => {
        const words = input.value.trim().split(/\s+/).filter(w => w.length > 0);
        document.getElementById('input-word-count').textContent = `${words.length} words`;
    });

    slider.addEventListener('input', () => {
        document.getElementById('strength-value').textContent = slider.value;
    });

    // Ctrl+Enter to humanize
    input.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            humanize();
        }
    });
}

async function humanize() {
    const text = document.getElementById('input-text').value.trim();
    if (!text) return;

    const tone = document.getElementById('tone-select').value;
    const strength = parseInt(document.getElementById('strength-slider').value);
    const engine = document.getElementById('engine-select').value || null;

    const btn = document.getElementById('humanize-btn');
    const overlay = document.getElementById('loading-overlay');

    btn.disabled = true;
    overlay.classList.remove('hidden');

    try {
        const response = await fetch('/api/humanize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text,
                tone,
                strength,
                engine,
                no_llm: engine === 'rules-only',
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            showError(data.error || 'Something went wrong');
            return;
        }

        displayResult(data);
    } catch (err) {
        showError(`Connection error: ${err.message}`);
    } finally {
        btn.disabled = false;
        overlay.classList.add('hidden');
    }
}

async function scoreOnly() {
    const text = document.getElementById('input-text').value.trim();
    if (!text) return;

    try {
        const response = await fetch('/api/score', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text }),
        });

        const data = await response.json();
        if (!response.ok) {
            showError(data.error || 'Failed to score');
            return;
        }

        const panel = document.getElementById('score-panel');
        panel.classList.remove('hidden');

        document.getElementById('pre-score-value').textContent = data.overall;
        document.getElementById('pre-score-bar').querySelector('div').style.width = `${data.overall}%`;
        document.getElementById('pre-score-label').textContent = data.label;

        document.getElementById('post-score-value').textContent = '--';
        document.getElementById('post-score-bar').querySelector('div').style.width = '0%';
        document.getElementById('post-score-label').textContent = 'Not yet humanized';

        showBreakdown(data.breakdown, null);
    } catch (err) {
        showError(`Connection error: ${err.message}`);
    }
}

function displayResult(data) {
    const outputEl = document.getElementById('output-text');
    outputEl.innerHTML = '';
    outputEl.textContent = data.humanized_text;

    const words = data.humanized_text.trim().split(/\s+/).filter(w => w.length > 0);
    document.getElementById('output-word-count').textContent = `${words.length} words`;
    document.getElementById('engine-info').textContent = `Engine: ${data.engine_used} | Iterations: ${data.iterations}`;

    document.getElementById('copy-btn').classList.remove('hidden');

    // Score panel
    const panel = document.getElementById('score-panel');
    panel.classList.remove('hidden');

    const preScore = data.pre_score.overall;
    const postScore = data.post_score.overall;

    document.getElementById('pre-score-value').textContent = preScore;
    document.getElementById('pre-score-bar').querySelector('div').style.width = `${preScore}%`;
    document.getElementById('pre-score-label').textContent = data.pre_score.label;

    document.getElementById('post-score-value').textContent = postScore;
    document.getElementById('post-score-bar').querySelector('div').style.width = `${postScore}%`;
    document.getElementById('post-score-label').textContent = data.post_score.label;

    // Color the post-score based on improvement
    const postEl = document.getElementById('post-score-value');
    if (postScore <= 30) {
        postEl.className = 'text-2xl font-bold text-green-500';
    } else if (postScore <= 50) {
        postEl.className = 'text-2xl font-bold text-yellow-500';
    } else {
        postEl.className = 'text-2xl font-bold text-orange-500';
    }

    showBreakdown(data.pre_score.breakdown, data.post_score.breakdown);
}

function showBreakdown(preBd, postBd) {
    const container = document.getElementById('score-breakdown');
    const grid = document.getElementById('breakdown-grid');
    container.classList.remove('hidden');
    grid.innerHTML = '';

    const metrics = [
        { key: 'vocabulary_diversity', label: 'Vocabulary' },
        { key: 'sentence_variance', label: 'Sentence Var.' },
        { key: 'transition_density', label: 'Transitions' },
        { key: 'perplexity', label: 'Perplexity' },
        { key: 'structure_uniformity', label: 'Structure' },
        { key: 'contraction_usage', label: 'Contractions' },
        { key: 'first_person', label: 'First Person' },
        { key: 'pattern_penalty', label: 'Patterns' },
    ];

    metrics.forEach(({ key, label }) => {
        const preVal = preBd ? preBd[key] : '--';
        const postVal = postBd ? postBd[key] : '--';
        const card = document.createElement('div');
        card.className = 'bg-gray-50 dark:bg-gray-700/50 rounded-lg p-3';
        card.innerHTML = `
            <div class="text-xs text-gray-500 dark:text-gray-400 mb-1">${label}</div>
            <div class="flex items-baseline gap-2">
                <span class="text-sm font-medium text-red-500">${preVal}</span>
                ${postBd ? `<span class="text-xs text-gray-400">&rarr;</span><span class="text-sm font-medium text-green-500">${postVal}</span>` : ''}
            </div>
        `;
        grid.appendChild(card);
    });
}

function copyOutput() {
    const output = document.getElementById('output-text').textContent;
    navigator.clipboard.writeText(output).then(() => {
        const btn = document.getElementById('copy-btn');
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = 'Copy'; }, 2000);
    });
}

function clearInput() {
    document.getElementById('input-text').value = '';
    document.getElementById('input-word-count').textContent = '0 words';
}

function showError(message) {
    const outputEl = document.getElementById('output-text');
    outputEl.innerHTML = `<p class="text-red-500">${message}</p>`;
}

async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        const badge = document.getElementById('health-badge');

        if (data.llm_available) {
            badge.textContent = `LLM: ${data.active_backend}`;
            badge.className = 'px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400';
        } else {
            badge.textContent = 'Rules only';
            badge.className = 'px-3 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400';
        }
    } catch {
        const badge = document.getElementById('health-badge');
        badge.textContent = 'Offline';
        badge.className = 'px-3 py-1 rounded-full text-xs font-medium bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400';
    }
}

// Dark mode
function initDarkMode() {
    if (localStorage.getItem('dark-mode') === 'true' ||
        (!localStorage.getItem('dark-mode') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.documentElement.classList.add('dark');
    }
}

function toggleDarkMode() {
    const isDark = document.documentElement.classList.toggle('dark');
    localStorage.setItem('dark-mode', isDark);
}
