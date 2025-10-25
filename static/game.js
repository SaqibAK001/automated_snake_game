const gridSize = 10;

function draw(state) {
    const board = document.getElementById("game-board");
    board.innerHTML = "";

    for (let y = 0; y < gridSize; y++) {
        for (let x = 0; x < gridSize; x++) {
            const cell = document.createElement("div");
            cell.classList.add("cell");
            if (state.snake.some(s => s[0] === x && s[1] === y)) cell.classList.add("snake");
            if (state.food[0] === x && state.food[1] === y) cell.classList.add("food");
            board.appendChild(cell);
        }
        const br = document.createElement("br");
        board.appendChild(br);
    }

    document.getElementById("score").innerText = state.score;
}

async function fetchState() {
    const res = await fetch("/state");
    const state = await res.json();
    draw(state);

    if (!state.game_over) {
        await fetch("/move", { method: "POST" });
    }

    setTimeout(fetchState, 400); // update loop
}

async function sendDir(dir) {
    await fetch("/direction", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ direction: dir })
    });
}

async function restartGame() {
    const res = await fetch("/restart", { method: "POST" });
    const data = await res.json();
    console.log(data.message);
}

fetchState();
