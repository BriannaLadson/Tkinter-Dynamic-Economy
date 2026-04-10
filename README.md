# Tkinter Dynamic Economy
A simulation-driven town economy system built with Python and Tkinter.

This project models how resources flow through a town based on professions, production chains, and dynamic pricing—forming the foundation for more complex simulation or RPG systems.

***
## Requirements
Uses the [CQCalendar](https://github.com/BriannaLadson/CQCalendar) library for the time/date system.

You can install it by using:

```
pip install cqcalendar
```

***
## Features
* Tile-Based Map
  - Procedurally places towns on a grid
  - Click to inspect individual towns
* Town Simulation
  - Each town has:
    - Resources (trees, minerals)
    - Professions (miners, blacksmiths, etc.)
    - Inventory system
    - Dynamic pricing
* Production Chains
  - Wood → Coal → Metal → Weapons
  - Interdependent systems create emergent behavior
* Dynamic Economy
  - Prices increase when items are scarce
  - Prices decrease when production is stable
  - Fully simulation-driven (no hardcoding outcomes)
* Time System
  - Powered by a custom calendar (CQCalendar)
  - Daily updates trigger production cycles
* Interactive UI
  - Tabs for:
    - Citizens
    - Resources
    - Items
    - Prices

***
## How It Works
Each in-game day:
1. Professions attempt to produce goods based on:
  - Available resources
  - Current inventory
2. If required materials are missing:
  - Prices increase (scarcity)
3. If production succeeds:
  - Resources are consumed
  - New goods are created
  - Prices stabilize or decrease

This creates emergent economic behavior across towns.

***
## TkTrading Game
[Here](https://github.com/BriannaLadson/TkTrading-Game) is a simple trading game made with Python & Tkinter that uses the same dynamic economy system.
