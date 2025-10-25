from flask import Flask, render_template, jsonify, request
import pickle, random, numpy as np

app = Flask(__name__)

# Load trained Q-table
with open("qtable.pkl", "rb") as f:
    Q = pickle.load(f)

GRID_SIZE = 10

game_state = {
    "snake": [(5, 5)],
    "food": (7, 7),
    "score": 0,
    "direction": "RIGHT",
    "game_over": False
}

def reset_game():
    game_state["snake"] = [(5, 5)]
    game_state["food"] = (random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1))
    game_state["score"] = 0
    game_state["direction"] = "RIGHT"
    game_state["game_over"] = False

def is_safe(x, y, snake):
    return 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE and (x, y) not in snake

def get_state():
    snake = game_state["snake"]
    food = game_state["food"]
    head = snake[0]

    food_dir_x = np.sign(food[0] - head[0])
    food_dir_y = np.sign(food[1] - head[1])

    safe_up = 1 if is_safe(head[0], head[1]-1, snake) else 0
    safe_down = 1 if is_safe(head[0], head[1]+1, snake) else 0
    safe_left = 1 if is_safe(head[0]-1, head[1], snake) else 0
    safe_right = 1 if is_safe(head[0]+1, head[1], snake) else 0

    return (food_dir_x, food_dir_y, safe_up, safe_down, safe_left, safe_right)

def get_best_action(state):
    if state in Q:
        return max(Q[state], key=Q[state].get)
    return random.choice(["UP", "DOWN", "LEFT", "RIGHT"])

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/state")
def get_state_api():
    return jsonify(game_state)

@app.route("/move", methods=["POST"])
def move():
    if game_state["game_over"]:
        return jsonify(game_state)

    state = get_state()
    action = get_best_action(state)
    game_state["direction"] = action

    head = game_state["snake"][0]

    if action == "UP":
        new_head = (head[0], head[1]-1)
    elif action == "DOWN":
        new_head = (head[0], head[1]+1)
    elif action == "LEFT":
        new_head = (head[0]-1, head[1])
    else:
        new_head = (head[0]+1, head[1])

    # Collision
    if (new_head[0] < 0 or new_head[0] >= GRID_SIZE or
        new_head[1] < 0 or new_head[1] >= GRID_SIZE or
        new_head in game_state["snake"]):
        game_state["game_over"] = True
        return jsonify(game_state)

    # Move
    game_state["snake"].insert(0, new_head)

    # Eat food
    if new_head == game_state["food"]:
        game_state["score"] += 1
        game_state["food"] = (random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1))
    else:
        game_state["snake"].pop()

    return jsonify(game_state)

@app.route("/restart", methods=["POST"])
def restart():
    reset_game()
    return jsonify(success=True)

if __name__ == "__main__":
    app.run(debug=True)
