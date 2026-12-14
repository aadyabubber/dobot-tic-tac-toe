<div align="center">

# 🤖 Dobot Tic-Tac-Toe

### Put down a block. The robot sees it, thinks, and plays back.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-vision-5C3EE8?logo=opencv&logoColor=white)
![Robot](https://img.shields.io/badge/Robot-Dobot_Magician_Lite-00A86B)
![AI](https://img.shields.io/badge/AI-Minimax-E4405F)

<img src="media/demo.gif" alt="Dobot arm playing tic-tac-toe with red blocks against a human using blue blocks" width="640">

*A full game against the robot, sped up. The human plays blue, the robot plays red.*

**[▶ Watch the full demo](https://www.linkedin.com/posts/aadyabubber_schoolofmanufacturingsystemsandnetworks-arizonastateuniversity-activity-7385180090663493632-hZk7)** · [Try it without a robot](#-try-it-without-a-robot) · [Run it on a Dobot](#-run-it-on-a-dobot)

</div>

---

## 🎮 Can you beat it?

You are **X** and you move first. Pick an opening and reveal the reply. These are the real answers from `find_best_move()` in [`game.py`](game.py).

<details>
<summary><b>I take the centre</b></summary>

```
 O |   |
-----------
   | X |
-----------
   |   |
```
The robot takes a corner. Any edge here would let you force a win.
</details>

<details>
<summary><b>I take the top-left corner</b></summary>

```
 X |   |
-----------
   | O |
-----------
   |   |
```
The robot takes the centre, the only reply that does not lose.
</details>

<details>
<summary><b>I take the top edge</b></summary>

```
 O | X |
-----------
   |   |
-----------
   |   |
```
The robot takes the corner next to you.
</details>

<details>
<summary><b>So how do I win?</b></summary>

You don't. Minimax searches every possible continuation, so the best you can get is a draw. 😄
</details>

## 🧠 How it works

```mermaid
flowchart LR
    A[📷 Overhead camera] --> B[Find red and blue blocks<br/>HSV colour masks]
    B --> C[Map each block<br/>to a 3x3 cell]
    C --> D{Valid move?}
    D -- no --> A
    D -- yes --> E[Minimax picks<br/>the reply]
    E --> F[🦾 Suction pick and place]
    F --> G{Win or draw?}
    G -- no --> A
    G -- yes --> H[🏁 Game over]
```

1. **You go first.** The colour of your first block becomes your colour, and the robot takes the other one.
2. **Press `SPACE`** after each move. The robot rejects a turn with two new blocks or with the wrong colour.
3. **The robot replies**, places its block with the suction cup, and returns home.

## 🧪 Try it without a robot

```bash
git clone https://github.com/aadyabubber/dobot-tic-tac-toe.git
cd dobot-tic-tac-toe
pip install -r requirements.txt

python smoke_run.py    # simulated game in the terminal
python -m pytest       # unit tests
```

With a webcam but no arm, play with real blocks and let the moves print instead:

```bash
python main.py --dry-run --camera 0
```

## 🦾 Run it on a Dobot

**You need:** a Dobot Magician Lite with suction cup, a USB camera mounted above the board, and red and blue blocks.

1. Frame the camera so that **the 3x3 board fills the whole picture**. The code splits the image into nine equal cells.
2. Find your camera number: `python tools/identify_dobot_camera.py`
3. Set your port, camera and positions in [`config.py`](config.py).
4. Put a block of the robot's colour at the pickup spot, and **refill it after every robot move**.
5. Run `python main.py --port COM14 --camera 1`

| Key | Action |
|---|---|
| `SPACE` | Confirm your move |
| `ESC` | Quit |

> [!WARNING]
> The positions in `config.py` were measured on one lab setup. Check them on yours at low speed, with a hand near the emergency stop.

<details>
<summary><b>⚙️ Settings worth changing</b></summary>

| Setting in `config.py` | What it does |
|---|---|
| `DEFAULT_DOBOT_PORT` | Serial port of the arm |
| `DEFAULT_CAMERA_INDEX` | Which camera to open |
| `CAMERA_ROTATE_180` | Flips the image if the camera is mounted upside down |
| `BLOCK_CENTERS` | Robot X/Y for each of the nine cells, in mm |
| `COLOR_PICK_SOURCES` | Where the robot picks up blocks. Add `x_increment` to pick from a row instead of one spot |
| `PLACE_Z` | Release height |
| `MIN_RECT_SIZE` | Smallest blob, in pixels, that counts as a block |

The HSV colour ranges are in the `ObjectDetect` class in `detection.py`.
</details>

<details>
<summary><b>🩺 Troubleshooting</b></summary>

| Problem | Try |
|---|---|
| Camera will not open | `python tools/simple_camera_check.py`, then pass `--camera N` |
| "Both colors detected" on the first move | Move spare blocks out of the camera's view |
| "No blocks detected" | Add light, lower `MIN_RECT_SIZE`, or widen the HSV ranges |
| Moves land in mirrored cells | Switch between `--rotate180` and `--no-rotate180` |
| `could not open port` | Check the port in Device Manager and close Dobot Studio |
</details>

<details>
<summary><b>📁 Project structure</b></summary>

```
main.py          game loop: camera, rules, robot turns
detection.py     red and blue block detection
game.py          board, win check, minimax, pixel-to-cell mapping
dobot.py         robot control, plus a mock robot for dry runs
config.py        ports, positions, heights
smoke_run.py     simulated game, no hardware
tests/           unit tests
tools/           camera checks (python -m tools.debug_camera)
legacy/          the original single-file version
```
</details>

---

<div align="center">

Built by **Aadya Bubber** for RAS 545, Robotics and Autonomous Systems, Arizona State University.

**Next challenge:** [a Dobot that solves mazes →](https://github.com/aadyabubber/dobot-maze-solver)

</div>
