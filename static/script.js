let questions = [], currentIndex = 0, xp = 0, hearts = 3, currentTopic = "Все";

function switchTab(tabName) {
    ['home', 'practice', 'course'].forEach(t => {
        document.getElementById(`tab-${t}`).classList.add('hidden');
        document.getElementById(`nav-${t}`).classList.remove('active');
    });
    document.getElementById(`tab-${tabName}`).classList.remove('hidden');
    document.getElementById(`nav-${tabName}`).classList.add('active');
    window.scrollTo(0, 0);
}

async function loadHomeStats() {
    const res = await fetch('/api/stats');
    const data = await res.json();
    document.getElementById('total-db-count').innerText = data.total;
    
    const grid = document.getElementById('topics-grid');
    grid.innerHTML = '';
    const icons = { "Клетка": "🧬", "Генетика": "🧪", "Анатомия": "🫀", "Эволюция": "🦴", "Экология": "🌿" };
    
    data.topics.forEach(t => {
        const card = document.createElement('div');
        card.className = "topic-card";
        card.innerHTML = `
            <div class="topic-info">
                <h4>${icons[t.name] || '🔬'} ${t.name}</h4>
                <span>Доступно ${t.count} заданий в базе</span>
            </div>
            <div class="topic-arrow">➔</div>
        `;
        card.onclick = () => startTopic(t.name);
        grid.appendChild(card);
    });
}

async function startTopic(topicName) {
    currentTopic = topicName;
    currentIndex = 0;
    const res = await fetch(`/api/questions?topic=${encodeURIComponent(topicName)}&limit=10`);
    questions = await res.json();
    switchTab('practice');
    renderQuestion();
}

function renderQuestion() {
    const q = questions[currentIndex];
    document.getElementById('game-screen').classList.remove('hidden');
    document.getElementById('finish-screen').classList.add('hidden');
    document.getElementById('topic-badge').innerText = q.topic;
    document.getElementById('q-counter').innerText = `${currentIndex + 1} / ${questions.length}`;
    document.getElementById('question-text').innerText = q.text;
    document.getElementById('progress-bar').style.width = `${(currentIndex / questions.length) * 100}%`;
    document.getElementById('mascot-name').innerText = q.char_name;
    document.getElementById('mascot-speech').innerText = q.char_phrase;

    document.getElementById('feedback-box').classList.add('hidden');
    document.getElementById('media-container').classList.add('hidden');
    document.getElementById('next-btn').classList.add('hidden');

    const container = document.getElementById('options-container');
    container.innerHTML = '';

    q.options.forEach((opt) => {
        const btn = document.createElement('button');
        btn.className = "acad-btn";
        btn.innerText = opt;
        btn.onclick = () => submitAnswer(q.id, opt, btn);
        container.appendChild(btn);
    });
}

async function submitAnswer(qId, option, clickedBtn) {
    document.querySelectorAll('#options-container button').forEach(b => b.disabled = true);
    const res = await fetch('/api/check', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question_id: qId, selected_option: option})
    });
    const result = await res.json();
    const fb = document.getElementById('feedback-box');
    fb.classList.remove('hidden', 'fb-win', 'fb-fail');
    
    if (result.is_correct) {
        xp += 50;
        document.getElementById('xp-score').innerText = xp;
        clickedBtn.classList.add('btn-win');
        fb.classList.add('fb-win');
        document.getElementById('mascot-speech').innerText = "Безупречно. Верное наблюдение.";
    } else {
        hearts = Math.max(0, hearts - 1);
        document.getElementById('hearts-count').innerText = hearts;
        clickedBtn.classList.add('btn-fail');
        fb.classList.add('fb-fail');
        document.getElementById('mascot-speech').innerText = "Неточность. Сверьтесь с архивом ниже.";
    }
    fb.innerText = result.explanation;

    const q = questions[currentIndex];
    const mediaBox = document.getElementById('media-container');
    const imgEl = document.getElementById('media-img');
    const vidEl = document.getElementById('media-video');
    const phEl = document.getElementById('media-placeholder');
    
    mediaBox.classList.remove('hidden');
    imgEl.classList.add('hidden');
    vidEl.classList.add('hidden');
    phEl.classList.add('hidden');

    if (q.media_url && q.media_url.endsWith('.mp4')) {
        vidEl.src = q.media_url;
        vidEl.classList.remove('hidden');
        vidEl.play();
    } else if (q.media_url) {
        imgEl.src = q.media_url;
        imgEl.classList.remove('hidden');
    } else {
        phEl.classList.remove('hidden');
    }

    document.getElementById('next-btn').classList.remove('hidden');
}

function nextQuestion() {
    currentIndex++;
    if (currentIndex < questions.length) { renderQuestion(); }
    else {
        document.getElementById('progress-bar').style.width = '100%';
        document.getElementById('game-screen').classList.add('hidden');
        document.getElementById('finish-screen').classList.remove('hidden');
        document.getElementById('final-xp').innerText = xp;
    }
}

function restartGame() {
    hearts = 3;
    document.getElementById('hearts-count').innerText = hearts;
    startTopic(currentTopic);
}

loadHomeStats();