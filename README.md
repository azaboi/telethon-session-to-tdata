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
2. Download **Telegram Desktop Portable** and place `Telegram.exe` in the project root folder (excluded from repo due to GitHub's 100 MB file size limit).
3. Put your Telethon `.session` files inside the `sessions/` folder.
4. Run `och.bat` or `python bot.py`.
5. After inspecting an opened Telegram session, type `1` in the console to close it and move to the next session.
