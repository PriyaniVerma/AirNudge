# AirNudge
Telegram bot that turns outdoor air quality into one clear action, then measures whether people say they did it.


## Files
- `bot.py`: commands, buttons and timed tips
- `messages.py`: every message, in English and Hindi
- `air.py`: outdoor PM2.5 from aqicn, converted to India's scale
- `store.py`: saves consent, choices and button taps
- `python air.py`: lists every station and how old its reading is
- `results.py`: prints totals for the report (`python results.py`)
- `TEST_PLAN.md`: how to test with 15-30 people


## Known limits
- Some aqicn stations run hours behind. When readings are old or too few, the bot says so and plays safe: keep windows shut.
- The AQI is an estimate from PM2.5. India's official AQI uses 24-hour averages and more pollutants.
- "Done" is self-reported.
- Outdoor data: World Air Quality Index Project (aqicn.org), unvalidated.

## How we used AI
We used Claude, an AI assistant, to help write the code. Our team studied the data, wrote the findings and first tips, and set up and ran the bot.We also edited the code based on the requirements and iterations. 
