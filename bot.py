import os
import shutil
import subprocess
import asyncio
import time
import tempfile
import sqlite3
from opentele.tl import TelegramClient
from opentele.api import UseCurrentSession

SESSIONS_DIR = "sessions"
TDATA_DIR = "tdata"
TELEGRAM_EXE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Telegram.exe")

os.makedirs(SESSIONS_DIR, exist_ok=True)

def safe_rmtree(path, retries=5, delay=1):
    for _ in range(retries):
        try:
            if os.path.exists(path):
                shutil.rmtree(path)
            return
        except PermissionError:
            time.sleep(delay)
    pass


def build_opentele_compatible_session(session_path):
    tmp_dir = tempfile.mkdtemp(prefix="opentele_fix_")
    fixed_path = os.path.join(tmp_dir, "fixed.session")

    src = sqlite3.connect(session_path)
    dst = sqlite3.connect(fixed_path)
    try:
        s_cur = src.cursor()
        d_cur = dst.cursor()

        d_cur.execute(
            """
            CREATE TABLE version (
                version INTEGER PRIMARY KEY
            )
            """
        )
        d_cur.execute(
            """
            CREATE TABLE sessions (
                dc_id INTEGER PRIMARY KEY,
                server_address TEXT,
                port INTEGER,
                auth_key BLOB,
                takeout_id INTEGER
            )
            """
        )
        d_cur.execute(
            """
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY,
                hash INTEGER NOT NULL,
                username TEXT,
                phone INTEGER,
                name TEXT,
                date INTEGER
            )
            """
        )

        # Copy version (if missing, use 7 which is Telethon default for sqlite sessions)
        row = s_cur.execute("SELECT version FROM version LIMIT 1").fetchone()
        d_cur.execute("INSERT INTO version(version) VALUES (?)", ((row[0] if row else 7),))

        # Copy only columns opentele expects from sessions
        for item in s_cur.execute(
            "SELECT dc_id, server_address, port, auth_key, takeout_id FROM sessions"
        ).fetchall():
            d_cur.execute(
                "INSERT INTO sessions(dc_id, server_address, port, auth_key, takeout_id) "
                "VALUES (?, ?, ?, ?, ?)",
                item,
            )

        # Copy entities if present (optional)
        try:
            entities = s_cur.execute(
                "SELECT id, hash, username, phone, name, date FROM entities"
            ).fetchall()
            if entities:
                d_cur.executemany(
                    "INSERT INTO entities(id, hash, username, phone, name, date) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    entities,
                )
        except sqlite3.Error:
            pass

        dst.commit()
        return fixed_path, tmp_dir
    finally:
        src.close()
        dst.close()

async def create_tdata(session_path):
    tmp_dir = None
    client = None
    try:
        compatible_session, tmp_dir = build_opentele_compatible_session(session_path)
        client = TelegramClient(compatible_session)
        tdesk = await client.ToTDesktop(flag=UseCurrentSession)
        os.makedirs(TDATA_DIR, exist_ok=True)
        tdesk.SaveTData(TDATA_DIR)
        return True
    except Exception as e:
        print(f"[XATO] {session_path} => {e}")
        return False
    finally:
        try:
            if client:
                await client.disconnect()
        except Exception:
            pass
        if tmp_dir:
            safe_rmtree(tmp_dir, retries=2, delay=0.2)

async def process_sessions():
    session_files = [f for f in os.listdir(SESSIONS_DIR) if f.endswith(".session")]
    if not session_files:
        print("[!] sessions papkasida session yo'q.")
        return

    for session_file in session_files:
        session_path = os.path.join(SESSIONS_DIR, session_file)

        # Eski tdata ni tozalash
        safe_rmtree(TDATA_DIR)

        print(f"[~] {session_file} -> TData yaratilmoqda...")
        success = await create_tdata(session_path)
        if not success:
            print("[!] Xato boldi, keyingisiga otiladi.")
            continue

        # Telegram.exe ni tdata bilan ochish
        try:
            subprocess.Popen([TELEGRAM_EXE_PATH, f"-workdir={os.path.abspath(TDATA_DIR)}"])
            print("[+] Telegram ochildi.")
        except Exception as e:
            print(f"[Xato] Telegram ochilmadi: {e}")
            continue

        # Foydalanuvchi "1" yozguncha kutadi
        while True:
            cmd = input("Keyingisiga o'tish uchun '1' deb yozing: ").strip().lower()
            if cmd == "1":
                try:
                    subprocess.call("taskkill /f /im Telegram.exe", shell=True)
                except:
                    pass
                time.sleep(1)  # Telegram to'liq yopilishi uchun kutish
                break

    print("[OK] Barcha sessionlar korib chiqildi.")

if __name__ == "__main__":
    asyncio.run(process_sessions())
