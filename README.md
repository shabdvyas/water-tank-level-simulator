# Water Tank Level Simulator

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)

Water tank level simulator that models filling, usage, overflow and dry-run risk hour by hour.

## Features

- Hour-by-hour simulation with a realistic household usage profile (morning/evening peaks)
- Municipal supply windows and four pump strategies: auto, morning-only, always, never
- Tracks overflow waste, dry hours, low-level hours and unmet demand
- ASCII level bars and practical recommendations (float switch, bigger tank, evening pumping)
- Estimates how many days a full tank lasts with no supply

## How to run

```bash
python water_tank_level_simulator.py
```

The demo simulates a 1000L tank with 800L daily usage over 7 days for each pump strategy, then prints day 1 hour by hour. Adjust the `Tank(...)` values for your home.

## Author

Shabd Vyas — AI Engineer
Website: https://shabdvyas.in
LinkedIn: https://www.linkedin.com/in/shabdvyas
