# Endless Racing Game

A three-lane endless racing game built with Python and OpenGL. Dodge the traffic, collect coins and survive as the road keeps getting faster.

![Forest road in the rain](screenshots/forest-rain.png)

## Features

- Forest, desert and ocean scenery that changes as you drive
- First-person and third-person cameras
- Shield, magnet and slow-down power-ups
- A safe lane that no obstacle spawns in, so the game stays fair
- Rain you can switch on and off
- Live speed, time and score on screen

| Desert | Ocean | First person |
|---|---|---|
| ![Desert](screenshots/desert.png) | ![Ocean](screenshots/ocean.png) | ![First-person view](screenshots/first-person.png) |

## Run it

You need Python 3 and GLUT installed on your computer.

```bash
pip install -r requirements.txt
python endless_racing_game.py
```

If you see an error about `glutInit`, GLUT is missing. On Ubuntu or Debian, install it with `sudo apt install freeglut3-dev`. On Windows, add the freeglut DLL.

## Controls

| Key | Action |
|---|---|
| A / D | Move left / right |
| Arrow keys | Turn the camera and change its height |
| Right mouse button | Switch between first and third person |
| F | Rain on / off |
| P | Pause |
| R | Restart |
| Q / Esc | Quit |

## About

Idea and development by [Sara Moni](https://github.com/samia-sara). Made for CSE423 Computer Graphics at BRAC University, Summer 2025.
