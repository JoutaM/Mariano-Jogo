from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
import random
import json
import os
import uuid

app = FastAPI(title="Jokenpô API", version="1.0.0")

# Servir arquivos estáticos e templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Arquivo para persistência simples
DATA_FILE = "game_data.json"


# Modelos de dados
class PlayerCreate(BaseModel):
    name: str


class Player(BaseModel):
    player_id: str
    name: str


class GamePlay(BaseModel):
    player_id: str
    move: str


class GameResult(BaseModel):
    player_id: str
    player_move: str
    cpu_move: str
    result: str
    message: str


class GameHistory(BaseModel):
    player_move: str
    cpu_move: str
    result: str


# Carregar dados existentes
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"players": [], "games": []}
    return {"players": [], "games": []}


# Salvar dados
def save_data(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Erro ao salvar dados: {e}")


# Inicializar dados
data = load_data()


# Funções auxiliares
def generate_player_id():
    return str(uuid.uuid4())[:8]


def determine_winner(player_move, cpu_move):
    moves = ["PEDRA", "PAPEL", "TESOURA"]

    if player_move.upper() not in moves:
        raise ValueError("Movimento inválido")

    player_move = player_move.upper()

    if player_move == cpu_move:
        return "DRAW", "Empate!"

    wins = {
        "PEDRA": "TESOURA",
        "PAPEL": "PEDRA",
        "TESOURA": "PAPEL"
    }

    if wins[player_move] == cpu_move:
        return "WIN", f"{player_move} vence {cpu_move}. Você ganhou!"
    else:
        return "LOSE", f"{cpu_move} vence {player_move}. Você perdeu!"


# Rotas da API

@app.get("/")
async def read_root(request: Request):
    """Página principal do jogo"""
    return templates.TemplateResponse("index.html", {"request": request})


# 1. Criar jogador
@app.post("/players", response_model=Player)
def create_player(player: PlayerCreate):
    # Verificar se nome já existe
    existing_player = next((p for p in data["players"] if p["name"].upper() == player.name.upper()), None)

    if existing_player:
        # Retornar jogador existente
        return existing_player

    new_player = {
        "player_id": generate_player_id(),
        "name": player.name
    }
    data["players"].append(new_player)
    save_data(data)
    return new_player


# 2. Listar jogadores
@app.get("/players")
def get_players():
    return data["players"]


# 3. Buscar jogador por ID
@app.get("/players/{player_id}")
def get_player(player_id: str):
    player = next((p for p in data["players"] if p["player_id"] == player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Jogador não encontrado")
    return player


# 4. Jogar
@app.post("/jokenpo/play", response_model=GameResult)
def play_game(game: GamePlay):
    # Verificar se jogador existe
    player = next((p for p in data["players"] if p["player_id"] == game.player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Jogador não encontrado")

    # Validar movimento
    valid_moves = ["PEDRA", "PAPEL", "TESOURA"]
    if game.move.upper() not in valid_moves:
        raise HTTPException(
            status_code=400,
            detail=f"Movimento inválido. Use: {', '.join(valid_moves)}"
        )

    player_move = game.move.upper()
    cpu_move = random.choice(valid_moves)

    result, message = determine_winner(player_move, cpu_move)

    # Salvar jogo no histórico
    game_record = {
        "game_id": str(uuid.uuid4())[:8],
        "player_id": game.player_id,
        "player_name": player["name"],
        "player_move": player_move,
        "cpu_move": cpu_move,
        "result": result,
        "timestamp": str(os.times().elapsed)  # Timestamp simples
    }
    data["games"].append(game_record)
    save_data(data)

    return GameResult(
        player_id=game.player_id,
        player_move=player_move,
        cpu_move=cpu_move,
        result=result,
        message=message
    )


# 5. Histórico do jogador
@app.get("/jokenpo/history/{player_id}")
def get_player_history(player_id: str):
    player_games = [game for game in data["games"] if game["player_id"] == player_id]

    if not player_games:
        raise HTTPException(status_code=404, detail="Nenhum jogo encontrado para este jogador")

    return {
        "player_id": player_id,
        "player_name": player_games[0]["player_name"] if player_games else "Unknown",
        "total_games": len(player_games),
        "history": player_games
    }


# 6. Placar geral
@app.get("/jokenpo/scoreboard")
def get_scoreboard():
    scoreboard = {}

    for player in data["players"]:
        player_id = player["player_id"]
        player_games = [game for game in data["games"] if game["player_id"] == player_id]

        wins = len([g for g in player_games if g["result"] == "WIN"])
        losses = len([g for g in player_games if g["result"] == "LOSE"])
        draws = len([g for g in player_games if g["result"] == "DRAW"])

        scoreboard[player["name"]] = {
            "player_id": player_id,
            "wins": wins,
            "losses": losses,
            "draws": draws,
            "total_games": len(player_games),
            "win_rate": round((wins / len(player_games)) * 100, 1) if player_games else 0
        }

    return scoreboard


# 7. Estatísticas do jogador
@app.get("/jokenpo/stats/{player_id}")
def get_player_stats(player_id: str):
    player = next((p for p in data["players"] if p["player_id"] == player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Jogador não encontrado")

    player_games = [game for game in data["games"] if game["player_id"] == player_id]

    wins = len([g for g in player_games if g["result"] == "WIN"])
    losses = len([g for g in player_games if g["result"] == "LOSE"])
    draws = len([g for g in player_games if g["result"] == "DRAW"])

    # Estatísticas de movimentos
    moves_count = {
        "PEDRA": len([g for g in player_games if g["player_move"] == "PEDRA"]),
        "PAPEL": len([g for g in player_games if g["player_move"] == "PAPEL"]),
        "TESOURA": len([g for g in player_games if g["player_move"] == "TESOURA"])
    }

    # Últimos jogos
    last_games = player_games[-5:]  # Últimos 5 jogos

    return {
        "player_id": player_id,
        "player_name": player["name"],
        "stats": {
            "wins": wins,
            "losses": losses,
            "draws": draws,
            "total_games": len(player_games),
            "win_rate": round((wins / len(player_games)) * 100, 1) if player_games else 0
        },
        "moves": moves_count,
        "last_games": last_games
    }


# 8. Limpar dados (apenas para desenvolvimento)
@app.delete("/jokenpo/clear")
def clear_data():
    global data
    data = {"players": [], "games": []}
    save_data(data)
    return {"message": "Todos os dados foram limpos"}


# 9. Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "players_count": len(data["players"]),
        "games_count": len(data["games"]),
        "timestamp": str(os.times().elapsed)
    }


# 10. Informações da API
@app.get("/info")
def api_info():
    return {
        "name": "Jokenpô Flash Game API",
        "version": "1.0.0",
        "description": "API para o jogo interativo de Pedra, Papel e Tesoura",
        "endpoints": {
            "web": "/ (interface gráfica)",
            "create_player": "POST /players",
            "play_game": "POST /jokenpo/play",
            "scoreboard": "GET /jokenpo/scoreboard",
            "player_history": "GET /jokenpo/history/{player_id}",
            "player_stats": "GET /jokenpo/stats/{player_id}"
        }
    }


# Middleware para CORS (caso queira acessar de outros domínios)
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    import uvicorn

    print("🎮 Iniciando Jokenpô Flash Game API...")
    print("📍 Acesse: http://localhost:8000")
    print("📚 Documentação: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)