import numpy as np
import pickle
import random

# Environment settings
GRID_SIZE = 10
ACTIONS = ["UP", "DOWN", "LEFT", "RIGHT"]
EPISODES = 10000  # Increased training for better learning
ALPHA = 0.1       # Learning rate
GAMMA = 0.9       # Discount factor
EPSILON = 1.0     # Start with full exploration
EPSILON_DECAY = 0.995
MIN_EPSILON = 0.01

# Helper: check if a move is safe
def is_safe(x, y, snake):
    return 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE and (x, y) not in snake

# State: direction of food + safety of moves
def get_state(snake, food):
    head = snake[0]
    food_dir_x = np.sign(food[0] - head[0])  # -1, 0, 1
    food_dir_y = np.sign(food[1] - head[1])

    safe_up = 1 if is_safe(head[0], head[1]-1, snake) else 0
    safe_down = 1 if is_safe(head[0], head[1]+1, snake) else 0
    safe_left = 1 if is_safe(head[0]-1, head[1], snake) else 0
    safe_right = 1 if is_safe(head[0]+1, head[1], snake) else 0

    return (food_dir_x, food_dir_y, safe_up, safe_down, safe_left, safe_right)

# Move function
def move(snake, direction):
    head = snake[0]
    if direction == "UP":
        new_head = (head[0], head[1]-1)
    elif direction == "DOWN":
        new_head = (head[0], head[1]+1)
    elif direction == "LEFT":
        new_head = (head[0]-1, head[1])
    else:
        new_head = (head[0]+1, head[1])
    return new_head

# Collision detection
def is_collision(head, snake):
    return (
        head[0] < 0 or head[0] >= GRID_SIZE or
        head[1] < 0 or head[1] >= GRID_SIZE or
        head in snake
    )

# Initialize Q-table
Q = {}

# Best action from Q-table
def get_best_action(state):
    if state not in Q:
        Q[state] = {a: 0 for a in ACTIONS}
    return max(Q[state], key=Q[state].get)

# ε-greedy action selection
def choose_action(state):
    if random.uniform(0, 1) < EPSILON:
        return random.choice(ACTIONS)
    return get_best_action(state)

# Training loop
for ep in range(EPISODES):
    snake = [(5, 5)]
    food = (random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1))
    total_reward = 0

    for step in range(200):  # Allow more steps
        state = get_state(snake, food)
        action = choose_action(state)

        new_head = move(snake, action)

        # Base reward
        reward = -0.1
        done = False

        # Old distance
        old_dist = abs(snake[0][0] - food[0]) + abs(snake[0][1] - food[1])
        new_dist = abs(new_head[0] - food[0]) + abs(new_head[1] - food[1])

        # Distance-based shaping
        if new_dist < old_dist:
            reward += 0.5
        else:
            reward -= 0.3

        # Check collision
        if is_collision(new_head, snake):
            reward = -10
            done = True
        elif new_head == food:
            reward = 10
            snake.insert(0, new_head)
            food = (random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1))
        else:
            snake.insert(0, new_head)
            snake.pop()

        new_state = get_state(snake, food)

        if state not in Q:
            Q[state] = {a: 0 for a in ACTIONS}
        if new_state not in Q:
            Q[new_state] = {a: 0 for a in ACTIONS}

        # Q-learning update
        Q[state][action] += ALPHA * (reward + GAMMA * max(Q[new_state].values()) - Q[state][action])
        total_reward += reward

        if done:
            break

    # Decay exploration rate
    if EPSILON > MIN_EPSILON:
        EPSILON = max(MIN_EPSILON, EPSILON * EPSILON_DECAY)

    if (ep + 1) % 500 == 0:
        print(f"Episode {ep + 1}/{EPISODES} - Total Reward: {total_reward:.2f} - Epsilon: {EPSILON:.3f}")

# Save trained Q-table
with open("qtable.pkl", "wb") as f:
    pickle.dump(Q, f)

print("✅ Training complete. Q-table saved to qtable.pkl")
