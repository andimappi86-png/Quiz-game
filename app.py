from flask import Flask, render_template, jsonify, request, session
from flask_socketio import SocketIO, emit
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Database soal (bisa diperluas)
questions = [
    {
        "question": "Ibu kota Indonesia adalah?",
        "options": ["Jakarta", "Bandung", "Surabaya", "Medan"],
        "correct": 0
    },
    {
        "question": "Berapa hasil dari 8 x 7?",
        "options": ["54", "56", "58", "60"],
        "correct": 1
    },
    {
        "question": "Planet terbesar di tata surya adalah?",
        "options": ["Mars", "Venus", "Jupiter", "Saturnus"],
        "correct": 2
    },
    {
        "question": "Siapa penemu bola lampu?",
        "options": ["Newton", "Einstein", "Tesla", "Edison"],
        "correct": 3
    },
    {
        "question": "Apa nama sungai terpanjang di dunia?",
        "options": ["Nil", "Amazon", "Yangtze", "Mississippi"],
        "correct": 0
    },
    {
        "question": "Hewan nasional Australia adalah?",
        "options": ["Koala", "Kanguru", "Emu", "Wombat"],
        "correct": 1
    },
    {
        "question": "Di mana letak Menara Eiffel?",
        "options": ["Roma", "Paris", "Berlin", "Madrid"],
        "correct": 1
    },
    {
        "question": "Siapa penulis novel \"Harry Potter\"?",
        "options": ["J.K. Rowling", "Suzanne Collins", "Stephen King", "George R.R. Martin"],
        "correct": 0
    },
    {
        "question": "Apa simbol kimia untuk air?",
        "options": ["H2O", "O2", "CO2", "H2SO4"],
        "correct": 0
    },
    {
        "question": "Berapa jumlah planet dalam tata surya?",
        "options": ["7", "8", "9", "10"],
        "correct": 1
    },
    {
        "question": "Siapa presiden pertama Indonesia?",
        "options": ["Soekarno", "Soeharto", "Habibie", "Megawati"],
        "correct": 0
    },
    {
        "question": "Bendera Indonesia terdiri dari warna apa saja?",
        "options": ["Merah dan Putih", "Putih dan Biru", "Merah dan Biru", "Hijau dan Kuning"],
        "correct": 0
    },
    {
        "question": "Berapa sisi pada segitiga?",
        "options": ["2", "3", "4", "5"],
        "correct": 1
    },
    {
        "question": "Apa nama ibu kota Jepang?",
        "options": ["Seoul", "Bangkok", "Beijing", "Tokyo"],
        "correct": 3
    },
    {
        "question": "Siapa penemu telepon?",
        "options": ["Alexander Graham Bell", "Thomas Edison", "Nikola Tesla", "James Watt"],
        "correct": 0
    },
    {
        "question": "Di mana Piramida Giza berada?",
        "options": ["Mexico", "Mesir", "India", "Cina"],
        "correct": 1
    },
    {
        "question": "Apa nama lautan terbesar di dunia?",
        "options": ["Atlantik", "Pasifik", "Hindia", "Arktik"],
        "correct": 1
    },
    {
        "question": "Siapa yang melukis \"Mona Lisa\"?",
        "options": ["Leonardo da Vinci", "Van Gogh", "Picasso", "Michelangelo"],
        "correct": 0
    },
    {
        "question": "Berapa jumlah warna dalam pelangi?",
        "options": ["5", "6", "7", "8"],
        "correct": 2
    },
    {
        "question": "Apa nama mata uang resmi Jepang?",
        "options": ["Won", "Yuan", "Yen", "Rupee"],
        "correct": 2
    },
    {
        "question": "Hewan apa yang dikenal sebagai \"raja hutan\"?",
        "options": ["Harimau", "Singa", "Beruang", "Serigala"],
        "correct": 1
    },
    {
        "question": "Apa nama sistem angka yang menggunakan simbol seperti I, V, dan X?",
        "options": ["Angka Arab", "Angka Romawi", "Angka Yunani", "Angka Maya"],
        "correct": 1
    },
    {
        "question": "Di negara mana Taj Mahal berada?",
        "options": ["India", "Pakistan", "Bangladesh", "Nepal"],
        "correct": 0
    },
    {
        "question": "Siapa penemu teori relativitas?",
        "options": ["Isaac Newton", "Galileo Galilei", "Albert Einstein", "Niels Bohr"],
        "correct": 2
    },
    {
        "question": "Berapa hasil dari 12 x 12?",
        "options": ["144", "154", "164", "174"],
        "correct": 0
    },
    {
        "question": "Di mana letak Patung Liberty?",
        "options": ["Los Angeles", "New York", "Washington D.C.", "Chicago"],
        "correct": 1
    },
    {
        "question": "Siapa dewa petir dalam mitologi Nordik?",
        "options": ["Loki", "Thor", "Odin", "Frey"],
        "correct": 1
    },
    {
        "question": "Apa nama benua terbesar di dunia?",
        "options": ["Afrika", "Asia", "Eropa", "Amerika Selatan"],
        "correct": 1
    },
    {
        "question": "Berapa hasil dari 25 + 30?",
        "options": ["50", "55", "60", "65"],
        "correct": 1
    },
    {
        "question": "Siapa presiden ke-16 Amerika Serikat?",
        "options": ["George Washington", "Thomas Jefferson", "Abraham Lincoln", "Theodore Roosevelt"],
        "correct": 2
    },
    {
        "question": "Apa nama zat yang memberikan warna hijau pada tumbuhan?",
        "options": ["Hemoglobin", "Melanin", "Klorofil", "Karoten"],
        "correct": 2
    },
    {
        "question": "Berapa jumlah huruf dalam alfabet Inggris?",
        "options": ["24", "25", "26", "27"],
        "correct": 2
    }
    
]
players = {}
game_state = {
    'players': {},
    'current_players': 0,
    'game_started': False
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/game')
def game():
    return render_template('game.html')

@socketio.on('connect')
def handle_connect():
    if game_state['current_players'] < 2:
        game_state['current_players'] += 1
        player_id = f'player{game_state["current_players"]}'
        game_state['players'][player_id] = {
            'score': 0,
            'answered': 0
        }
        emit('player_assigned', {'player_id': player_id})
        
        if game_state['current_players'] == 2:
            game_state['game_started'] = True
            emit('start_game', broadcast=True)

@socketio.on('request_question')
def handle_question_request(data):
    player_id = data['player_id']
    if player_id in game_state['players']:
        question = random.choice(questions)
        emit('new_question', {
            'question': question['question'],
            'options': question['options'],
            'correct': question['correct']
        }, room=request.sid)

@socketio.on('submit_answer')
def handle_answer(data):
    player_id = data['player_id']
    is_correct = data['is_correct']
    
    if player_id in game_state['players']:
        if is_correct:
            game_state['players'][player_id]['score'] += 10
        game_state['players'][player_id]['answered'] += 1
        
        emit('score_update', {
            'players': game_state['players']
        }, broadcast=True)

@socketio.on('disconnect')
def handle_disconnect():
    game_state['current_players'] -= 1
    if game_state['current_players'] < 0:
        game_state['current_players'] = 0

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5004)