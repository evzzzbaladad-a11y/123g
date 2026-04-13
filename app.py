
from flask import Flask, render_template, request, jsonify
import random, string

app = Flask(__name__)

rooms = {}

def generate_room():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create_room", methods=["POST"])
def create_room():
    room = generate_room()
    rooms[room] = {
        "players": 1,
        "secret": random.randint(1,100),
        "lives": {"p1":10,"p2":10}
    }
    return jsonify({"room": room, "player":"p1"})

@app.route("/join_room", methods=["POST"])
def join_room():
    code = request.json["room"]
    if code in rooms and rooms[code]["players"] < 2:
        rooms[code]["players"] += 1
        return jsonify({"status":"joined","player":"p2"})
    return jsonify({"status":"failed"})

@app.route("/guess", methods=["POST"])
def guess():
    code = request.json["room"]
    guess = int(request.json["guess"])
    player = request.json["player"]

    room = rooms[code]
    secret = room["secret"]

    if guess < 1 or guess > 100:
        return jsonify({"result":"invalid","lives":room["lives"][player]})

    room["lives"][player] -= 1

    if guess < secret:
        result = "higher"
    elif guess > secret:
        result = "lower"
    else:
        result = "correct"

    response = {
        "result": result,
        "lives": room["lives"][player]
    }

    if result == "correct":
        response["number"] = secret
    elif room["lives"][player] <= 0:
        response["result"] = "lost"
        response["number"] = secret

    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)
