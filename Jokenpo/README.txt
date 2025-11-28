🎮 Jokenpô Flash Game - API Interativa
📋 Descrição
Um jogo interativo de Pedra, Papel e Tesoura (Jokenpô) com interface web estilo "joguinho Flash", desenvolvido com FastAPI e JavaScript. Perfeito para a atividade final de Desenvolvimento Rápido!

🎯 Opção Escolhida: Jokenpô (Pedra, Papel, Tesoura) contra a CPU

🛠 Tecnologias Utilizadas
Backend:
Python 3.8+ - Linguagem principal

FastAPI - Framework web moderno e rápido

Uvicorn - Servidor ASGI de alta performance

Pydantic - Validação de dados

Jinja2 - Templates HTML

Frontend:
HTML5 - Estrutura da página

CSS3 - Estilos e animações

JavaScript - Interatividade e consumo de API

Design Responsivo - Funciona em desktop e mobile

🚀 Como Executar o Projeto
Pré-requisitos:
Python 3.8 ou superior instalado

Pip (gerenciador de pacotes do Python)

Passo a Passo:
Baixe ou clone os arquivos do projeto

bash
# Crie a estrutura de pastas
mkdir jokenpo_api
cd jokenpo_api
Coloque todos os arquivos na estrutura correta:

text
jokenpo_api/
├── main.py
├── requirements.txt
├── static/
│   ├── style.css
│   └── script.js
└── templates/
    └── index.html
Instale as dependências:

bash
pip install -r requirements.txt
Execute a aplicação:

bash
python main.py
Acesse o jogo:

Interface Web: http://localhost:8000

Documentação API: http://localhost:8000/docs

Health Check: http://localhost:8000/health

🎯 Como Jogar
Pela Interface Web (Recomendado):
Digite seu nome na tela inicial

Clique em "Começar Jogo!"

Escolha sua jogada: Pedra ✊, Papel ✋ ou Tesoura ✌️

Veja o resultado com animações especiais!

Acompanhe seu placar em tempo real

Verifique o ranking no placar geral

Pela API (Postman/Insomnia):
1. Criar Jogador
http
POST http://localhost:8000/players
Content-Type: application/json

{
  "name": "Seu Nome"
}
2. Fazer Jogada
http
POST http://localhost:8000/jokenpo/play
Content-Type: application/json

{
  "player_id": "ID_DO_JOGADOR",
  "move": "PEDRA"
}
3. Ver Placar
http
GET http://localhost:8000/jokenpo/scoreboard
4. Ver Histórico
http
GET http://localhost:8000/jokenpo/history/ID_DO_JOGADOR
📡 Endpoints da API
Método	Endpoint	Descrição
GET	/	Interface web do jogo
POST	/players	Criar novo jogador
GET	/players	Listar todos os jogadores
POST	/jokenpo/play	Fazer uma jogada
GET	/jokenpo/scoreboard	Placar geral
GET	/jokenpo/history/{player_id}	Histórico do jogador
GET	/jokenpo/stats/{player_id}	Estatísticas do jogador
GET	/health	Status da API
GET	/info	Informações da API
🎨 Funcionalidades do Frontend
✅ Interface estilo Flash com animações suaves

✅ Personagens animados com efeito de flutuação

✅ Feedback visual para vitórias, derrotas e empates

✅ Placar em tempo real atualizado automaticamente

✅ Ranking competitivo com medalhas

✅ Design responsivo para mobile e desktop

✅ Transições entre telas com efeitos

✅ Sons visuais (cores e animações substituem áudio)

💾 Persistência de Dados
Os dados são salvos automaticamente em:

Arquivo JSON: game_data.json (criado automaticamente)

Armazena: Jogadores, histórico de partidas, placares

Sobrevive entre reinicializações do servidor

🛡 Tratamento de Erros
A API retorna códigos HTTP apropriados:

200 - Sucesso

400 - Movimento inválido

404 - Jogador não encontrado

500 - Erro interno do servidor

Exemplo de resposta de erro:

json
{
  "error": "Jogador não encontrado",
  "code": 404
}
🎮 Regras do Jogo
Pedra 🪨 quebra Tesoura ✂️

Tesoura ✂️ corta Papel 📄

Papel 📄 embrulha Pedra 🪨

Empate quando as jogadas são iguais

📝 Exemplos de Requisições/Respostas
Criar Jogador:
Request:

json
{
  "name": "Maria"
}
Response:

json
{
  "player_id": "a1b2c3d4",
  "name": "Maria"
}
Fazer Jogada:
Request:

json
{
  "player_id": "a1b2c3d4",
  "move": "PAPEL"
}
Response:

json
{
  "player_id": "a1b2c3d4",
  "player_move": "PAPEL",
  "cpu_move": "PEDRA",
  "result": "WIN",
  "message": "PAPEL embrulha PEDRA. Você venceu!"
}
🔧 Solução de Problemas
Erro "Connection Refused":
bash
# Verifique se o servidor está rodando
python main.py

# Ou use uvicorn diretamente
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
Porta ocupada:
bash
# Use outra porta
python main.py  # Altere no código para port=8080
Dependências não instaladas:
bash
pip install fastapi uvicorn
📞 Suporte
Durante a demonstração, o professor pode:

✅ Testar todos os endpoints ao vivo

✅ Verificar a interface web interativa

✅ Validar a persistência de dados

✅ Conferir o tratamento de erros

✅ Analisar o código fonte