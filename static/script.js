const socket = io();
let playerId = null;
let gameTimer = null;
let timeLeft = 30;

socket.on('player_assigned', (data) => {
    playerId = data.player_id;
    document.getElementById('waiting-screen').style.display = 'block';
    document.getElementById('game-screen').style.display = 'none';
});

socket.on('start_game', () => {
    document.getElementById('waiting-screen').style.display = 'none';
    document.getElementById('game-screen').style.display = 'block';
    startGame();
});

socket.on('new_question', (data) => {
    displayQuestion(data);
});

socket.on('score_update', (data) => {
    updateScores(data.players);
});

function startGame() {
    timeLeft = 30;
    gameTimer = setInterval(() => {
        timeLeft--;
        document.getElementById('timer').textContent = timeLeft;
        
        if (timeLeft <= 0) {
            clearInterval(gameTimer);
            endGame();
        }
    }, 1000);
    
    requestNewQuestion();
}

function requestNewQuestion() {
    socket.emit('request_question', { player_id: playerId });
}

function displayQuestion(data) {
    const questionEl = document.getElementById('question');
    const optionsContainer = document.getElementById('options');
    
    questionEl.textContent = data.question;
    optionsContainer.innerHTML = '';
    
    data.options.forEach((option, index) => {
        const button = document.createElement('button');
        button.className = 'option-btn';
        button.textContent = option;
        button.onclick = () => checkAnswer(index, data.correct);
        optionsContainer.appendChild(button);
    });
}

function checkAnswer(selectedIndex, correctIndex) {
    const isCorrect = selectedIndex === correctIndex;
    const options = document.querySelectorAll('.option-btn');
    
    options[selectedIndex].classList.add(isCorrect ? 'correct' : 'incorrect');
    options[correctIndex].classList.add('correct');
    
    socket.emit('submit_answer', {
        player_id: playerId,
        is_correct: isCorrect
    });
    
    setTimeout(() => {
        requestNewQuestion();
    }, 1000);
}

function updateScores(players) {
    document.getElementById('player1-score').textContent = `Player 1: ${players.player1.score}`;
    document.getElementById('player2-score').textContent = `Player 2: ${players.player2.score}`;
}

function endGame() {
    document.getElementById('game-screen').style.display = 'none';
    document.getElementById('result-screen').style.display = 'block';
    
    const finalScores = document.getElementById('final-scores');
    const winner = document.getElementById('winner');
    
    const player1Score = parseInt(document.getElementById('player1-score').textContent.split(': ')[1]);
    const player2Score = parseInt(document.getElementById('player2-score').textContent.split(': ')[1]);
    
    finalScores.innerHTML = `
        <h3>Skor Akhir:</h3>
        <p>Player 1: ${player1Score}</p>
        <p>Player 2: ${player2Score}</p>
    `;
    
    if (player1Score > player2Score) {
        winner.textContent = 'Player 1 Menang!';
    } else if (player2Score > player1Score) {
        winner.textContent = 'Player 2 Menang!';
    } else {
        winner.textContent = 'Permainan Seri!';
    }
}