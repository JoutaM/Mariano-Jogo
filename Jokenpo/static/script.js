let currentPlayer = null;

// Elementos DOM
const startScreen = document.getElementById('start-screen');
const gameScreen = document.getElementById('game-screen');
const scoreboardScreen = document.getElementById('scoreboard-screen');
const playerNameInput = document.getElementById('player-name');
const currentPlayerSpan = document.getElementById('current-player');
const playerMoveDisplay = document.getElementById('player-move');
const cpuMoveDisplay = document.getElementById('cpu-move');
const playerMoveName = document.getElementById('player-move-name');
const cpuMoveName = document.getElementById('cpu-move-name');
const resultMessage = document.getElementById('result-message');
const winsSpan = document.getElementById('wins');
const lossesSpan = document.getElementById('losses');
const drawsSpan = document.getElementById('draws');

// Mapeamento de emojis para movimentos
const moveEmojis = {
    'PEDRA': '✊',
    'PAPEL': '✋',
    'TESOURA': '✌️'
};

// Função para criar jogador
async function createPlayer() {
    const name = playerNameInput.value.trim();
    if (!name) {
        alert('Por favor, digite seu nome!');
        return;
    }

    try {
        const response = await fetch('/players', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name: name })
        });

        if (!response.ok) {
            throw new Error('Erro ao criar jogador');
        }

        const player = await response.json();
        currentPlayer = player;

        // Atualizar interface
        currentPlayerSpan.textContent = player.name;

        // Mudar para tela do jogo
        showScreen('game-screen');

        // Carregar estatísticas iniciais
        updateStats();

    } catch (error) {
        alert('Erro ao criar jogador: ' + error.message);
    }
}

// Função para fazer jogada
async function makeMove(move) {
    if (!currentPlayer) return;

    // Resetar displays
    playerMoveDisplay.textContent = moveEmojis[move];
    playerMoveName.textContent = move;
    cpuMoveDisplay.textContent = '🤔';
    cpuMoveName.textContent = 'Pensando...';
    resultMessage.textContent = '';

    // Desabilitar botões durante a jogada
    disableMoveButtons(true);

    try {
        // Pequeno delay para drama
        await new Promise(resolve => setTimeout(resolve, 1000));

        const response = await fetch('/jokenpo/play', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                player_id: currentPlayer.player_id,
                move: move
            })
        });

        if (!response.ok) {
            throw new Error('Erro ao fazer jogada');
        }

        const result = await response.json();

        // Atualizar interface com resultado
        cpuMoveDisplay.textContent = moveEmojis[result.cpu_move];
        cpuMoveName.textContent = result.cpu_move;
        resultMessage.textContent = result.message;

        // Aplicar animação baseada no resultado
        applyResultAnimation(result.result);

        // Mostrar botão "Jogar Novamente"
        document.querySelector('.btn-play-again').style.display = 'block';

        // Atualizar estatísticas
        updateStats();

    } catch (error) {
        alert('Erro ao fazer jogada: ' + error.message);
        resetGameState();
    }
}

// Aplicar animação baseada no resultado
function applyResultAnimation(result) {
    const playerElement = document.querySelector('.player-side');
    const cpuElement = document.querySelector('.cpu-side');

    // Remover animações anteriores
    playerElement.classList.remove('win-animation', 'lose-animation', 'draw-animation');
    cpuElement.classList.remove('win-animation', 'lose-animation', 'draw-animation');

    // Aplicar nova animação
    setTimeout(() => {
        if (result === 'WIN') {
            playerElement.classList.add('win-animation');
            cpuElement.classList.add('lose-animation');
        } else if (result === 'LOSE') {
            playerElement.classList.add('lose-animation');
            cpuElement.classList.add('win-animation');
        } else {
            playerElement.classList.add('draw-animation');
            cpuElement.classList.add('draw-animation');
        }
    }, 100);
}

// Atualizar estatísticas do jogador
async function updateStats() {
    if (!currentPlayer) return;

    try {
        const response = await fetch('/jokenpo/scoreboard');
        const scoreboard = await response.json();

        const playerStats = scoreboard[currentPlayer.name];
        if (playerStats) {
            winsSpan.textContent = playerStats.wins;
            lossesSpan.textContent = playerStats.losses;
            drawsSpan.textContent = playerStats.draws;
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

// Jogar novamente
function playAgain() {
    resetGameState();
}

// Resetar estado do jogo
function resetGameState() {
    playerMoveDisplay.textContent = '❓';
    cpuMoveDisplay.textContent = '❓';
    playerMoveName.textContent = 'Escolha sua jogada';
    cpuMoveName.textContent = 'Pensando...';
    resultMessage.textContent = '';
    document.querySelector('.btn-play-again').style.display = 'none';
    disableMoveButtons(false);

    // Remover animações
    document.querySelector('.player-side').classList.remove('win-animation', 'lose-animation', 'draw-animation');
    document.querySelector('.cpu-side').classList.remove('win-animation', 'lose-animation', 'draw-animation');
}

// Desabilitar/habilitar botões de movimento
function disableMoveButtons(disabled) {
    const moveButtons = document.querySelectorAll('.move-btn');
    moveButtons.forEach(btn => {
        btn.disabled = disabled;
        btn.style.opacity = disabled ? '0.5' : '1';
    });
}

// Mostrar placar
async function showScoreboard() {
    try {
        const response = await fetch('/jokenpo/scoreboard');
        const scoreboard = await response.json();

        const scoreboardContent = document.getElementById('scoreboard-content');
        scoreboardContent.innerHTML = '';

        // Ordenar por vitórias
        const sortedPlayers = Object.entries(scoreboard)
            .sort(([,a], [,b]) => b.wins - a.wins);

        if (sortedPlayers.length === 0) {
            scoreboardContent.innerHTML = '<p style="text-align: center;">Nenhum jogo registrado ainda.</p>';
            return;
        }

        sortedPlayers.forEach(([playerName, stats], index) => {
            const playerDiv = document.createElement('div');
            playerDiv.className = `player-score ${index === 0 ? 'winner' : ''}`;

            playerDiv.innerHTML = `
                <div class="player-info">
                    <strong>${index === 0 ? '🥇 ' : ''}${playerName}</strong>
                    <div class="player-stats">
                        🎯 ${stats.wins} wins | 💔 ${stats.losses} losses | 🤝 ${stats.draws} draws
                    </div>
                </div>
                <div class="total-games">
                    Total: ${stats.total_games}
                </div>
            `;

            scoreboardContent.appendChild(playerDiv);
        });

        showScreen('scoreboard-screen');
    } catch (error) {
        alert('Erro ao carregar placar: ' + error.message);
    }
}

// Funções de navegação entre telas
function showScreen(screenId) {
    // Esconder todas as telas
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });

    // Mostrar tela especificada
    document.getElementById(screenId).classList.add('active');
}

function backToGame() {
    showScreen('game-screen');
}

function resetGame() {
    currentPlayer = null;
    playerNameInput.value = '';
    showScreen('start-screen');
}

// Event listeners para teclado
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && startScreen.classList.contains('active')) {
        createPlayer();
    }
});

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    // Focar no input de nome ao carregar
    playerNameInput.focus();
});