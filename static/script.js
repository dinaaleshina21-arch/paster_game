let questions = [], currentIndex = 0, xp = 0, hearts = 3;

async function initGame() {
    const res = await fetch('/api/questions');
    questions = await res.json();
    renderQuestion();
}

function renderQuestion() {
    const q = questions[currentIndex];
    document.getElementById('game-screen').classList.remove('hidden');
    document.getElementById('finish-screen').classList.add('hidden');
    document.getElementById('topic-badge').innerText = q.topic;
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
        document.getElementById('topic-badge').innerText = "ИТОГ ПРАКТИКУМА";
        document.getElementById('game-screen').classList.add('hidden');
        document.getElementById('finish-screen').classList.remove('hidden');
        document.getElementById('final-xp').innerText = xp;
        document.getElementById('final-hearts').innerText = hearts;
    }
}

function restartGame() {
    currentIndex = 0; xp = 0; hearts = 3;
    document.getElementById('xp-score').innerText = xp;
    document.getElementById('hearts-count').innerText = hearts;
    renderQuestion();
}

initGame();
