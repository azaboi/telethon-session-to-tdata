# Telethon Session to TData Launcher

Converts Telethon `.session` files into Telegram Desktop `tdata` format using `opentele` and automatically launches portable `Telegram.exe` for each session sequentially.

## Structure

- `bot.py` — Main converter & launcher script
- `och.bat` — Windows batch launcher (`py -3.12 bot.py`)
- `sessions/` — Place your `.session` files here (kept empty in repo)
- `requirements.txt` — Python dependencies

## Setup & Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Download `Telegram.exe` from the [**Releases (`v1.0.0`)**](https://github.com/azaboi/telethon-session-to-tdata/releases/tag/v1.0.0) page and place it in the project root folder (hosted in Releases because it exceeds GitHub's 100 MB Git file limit).
3. Put your Telethon `.session` files inside the `sessions/` folder.
4. Run `och.bat` or `python bot.py`.
5. After inspecting an opened Telegram session, type `1` in the console to close it and move to the next session.
