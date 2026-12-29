# Pixel Adventure

- نام و نام خانوادگی: یلدا شعبانی
- شماره‌ی دانشجویی: 405118888
- زبان برنامه‌نویسی و نسخه: Python 3.13
- روش اجرای برنامه: در بخش Run it آمده است

![The game with the service panel](screenshot.png)

A small 3D browser game made of seven services. You mine ores, craft a sword,
trade in the shop and fight skeletons. Each place in the world is run by its own service.

## Run it

```
pip install -r requirements.txt
python run_local.py
```

Then open http://localhost:8000

## How to play

- Walk with WASD, the arrow keys or the mouse
- **E** does the action
- **1** attacks and **2** blocks
- **P** shows or hides the service panel

## Services

| Service   | What it does                              |
| --------- | ----------------------------------------- |
| gateway   | serves the page and connects the services |
| mining    | gives ores                                |
| crafting  | knows the sword recipes                   |
| shop      | knows the prices                          |
| battle    | runs the fights                           |
| score     | counts XP and gives a rank                |
| inventory | keeps the bag of every player             |

The services never import each other. They only talk through their APIs.

## Reuse

The mine, workshop, shop and arena all use the same inventory service.
The mine, workshop and arena also share the score service.

## Stop a service

Use the Stop and Start buttons in the panel.

- Stop battle: only the arena closes
- Stop inventory: the mine, workshop and shop close, because they share the bag
- Stop score: the game goes on, and the XP is added later

## Tests

```
pip install -r requirements-dev.txt
python -m pytest
```

3D models by Kay Lousberg (KayKit, CC0). Credits: `services/gateway/static/CREDITS.md`
