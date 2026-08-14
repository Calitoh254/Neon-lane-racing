# 🏎️ Neon Lane Racer

**Dodge. Boost. Risk it. Survive.**

Neon Lane Racer is a fast-paced **2D arcade racing game** built from scratch using **Python, PyOpenGL, and GLFW**.

The goal is simple: survive the highway for as long as possible, dodge incoming traffic, perform risky near misses, build combos, collect power-ups, use nitro strategically, and chase your highest score.

No game engine is used — the cars, road, HUD, effects, animations, particles, and environment are rendered using OpenGL.

---

## 🎮 Gameplay Preview

<p align="center">
  <img src="Screenshot%20(505).png" width="47%" />
  <img src="Screenshot%20(506).png" width="47%" />
</p>

<p align="center">
  <img src="Screenshot%20(507).png" width="47%" />
  <img src="Screenshot%20(509).png" width="47%" />
</p>

---

## ✨ Features

### 🛣️ Arcade Racing

* 4-lane highway gameplay
* Smooth lane switching
* Progressive difficulty
* Increasing vehicle speed
* Dynamic enemy traffic
* Fullscreen gameplay
* Animated road and environment

### ⚡ Nitro System

Hold **SPACE** to activate Nitro.

Nitro gives:

* Increased vehicle speed
* Faster distance progression
* Increased score gain
* Nitro exhaust effects
* Speed streaks
* Enhanced arcade feel

Nitro is limited and must be used strategically.

---

## 🔥 Near-Miss Combo System

Passing dangerously close to enemy vehicles rewards the player with a **Near Miss**.

Successful near misses:

* Increase your combo multiplier
* Award bonus points
* Recharge Nitro
* Reward aggressive driving

Example:

```text
NEAR MISS X2
NEAR MISS X3
NEAR MISS X4
```

Keep performing near misses before the combo timer expires to maintain your multiplier.

---

## 🛡️ Shield Power-Up

A Shield power-up can occasionally appear on the highway.

Collecting it gives the player protection from **one collision**.

Instead of immediately ending the race:

* The collision is absorbed
* The shield is destroyed
* Crash particles are generated
* The player receives temporary protection
* The race continues

---

## ⚡ Nitro Pickups

Nitro pickups appear during gameplay.

Collecting one:

* Restores Nitro
* Awards bonus score
* Allows longer boost sequences

---

## 🏁 Level Progression

Every **500 meters**, the player reaches a new level.

With each level:

* Traffic becomes more challenging
* Vehicle speed increases
* More enemies can appear
* A checkpoint bonus is awarded
* Nitro is partially restored

The longer you survive, the harder the highway becomes.

---

## 💥 Crash Effects

Collisions feature:

* Particle effects
* Screen shake
* Vehicle impact effects
* Animated crash feedback
* Game-over statistics

---

## 🏆 High Score System

Your best score is saved locally.

The game tracks:

* Distance travelled
* Current score
* Best score
* Total near misses
* Maximum combo reached
* Current level

Your high score remains available between game sessions.

---

## 🎮 Controls

| Key       | Action              |
| --------- | ------------------- |
| `←` / `A` | Move Left           |
| `→` / `D` | Move Right          |
| `SPACE`   | Nitro Boost         |
| `P`       | Pause / Resume      |
| `R`       | Restart after crash |
| `F11`     | Toggle Fullscreen   |
| `ESC`     | Exit Game           |

---

## ☠️ Game Over

After crashing, the game displays your run statistics along with:

```text
CLICK R TO PLAY AGAIN
```

Press:

```text
R
```

to immediately start another run.

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Rishikeshsanin/Neon-Lane-Racer.git
```

### 2. Enter the project directory

```bash
cd Neon-Lane-Racer
```

### 3. Install dependencies

```bash
pip install glfw PyOpenGL PyOpenGL_accelerate
```

### 4. Run the game

```bash
python Neon-Lane-Racer.py
```

The game launches in **fullscreen mode** by default.

---

## 🧰 Requirements

* Python 3.x
* GLFW
* PyOpenGL
* PyOpenGL_accelerate

Install everything using:

```bash
python -m pip install glfw PyOpenGL PyOpenGL_accelerate
```

---

## 🛠️ Technologies Used

| Technology | Purpose                                       |
| ---------- | --------------------------------------------- |
| Python     | Game logic                                    |
| PyOpenGL   | Graphics rendering                            |
| GLFW       | Window management and keyboard input          |
| OpenGL     | Cars, road, HUD, particles and visual effects |
| JSON       | Local high-score storage                      |

---

## 📁 Project Structure

```text
Neon-Lane-Racer/
│
├── Neon-Lane-Racer.py
├── README.md
├── LICENSE
├── .gitignore
│
├── Screenshot (505).png
├── Screenshot (506).png
├── Screenshot (507).png
└── Screenshot (509).png
```

---

## 🧠 Game Mechanics

The game combines simple controls with risk-versus-reward gameplay.

Playing safely can keep you alive.

Playing aggressively can give you much higher scores.

A strong run involves:

```text
Dodge Traffic
      ↓
Perform Near Misses
      ↓
Build Combo
      ↓
Recharge Nitro
      ↓
Use Nitro
      ↓
Increase Score
      ↓
Collect Power-Ups
      ↓
Reach Checkpoints
      ↓
Survive Faster Traffic
      ↓
Beat Your High Score
```

---

## 🎯 Objective

There is no finish line.

Your objective is to:

> **Survive as long as possible and achieve the highest score you can.**

As distance increases, the highway becomes faster and increasingly difficult.

---

## 💡 What Makes This Project Different?

Neon Lane Racer was created without relying on a full game engine such as Unity, Unreal Engine, or Godot.

The project directly demonstrates concepts including:

* Real-time rendering
* OpenGL primitives
* Animation
* Collision detection
* Delta-time movement
* Keyboard input handling
* Procedural traffic generation
* Particle effects
* Game-state management
* Scoring systems
* Power-up systems
* Progressive difficulty
* Local persistence

---

## 🔮 Possible Future Improvements

Future versions could include:

* Multiple playable cars
* Different highway environments
* Day/night modes
* Weather effects
* Sound effects and music
* More traffic vehicle types
* Main menu
* Difficulty modes
* Additional power-ups
* Achievement system
* More advanced enemy behaviour

---

## 📜 License

This project is licensed under the **MIT License**.

See the `LICENSE` file for more information.

---

## ⭐ Support

If you like the project, consider giving the repository a **star ⭐**.

Contributions, suggestions, and improvements are welcome.

---

<p align="center">
  <b>NEON LANE RACER</b>
</p>

<p align="center">
  <i>Dodge. Boost. Risk it. Survive.</i>
</p>

<p align="center">
  Made with Python + OpenGL 🏎️💨
</p>
