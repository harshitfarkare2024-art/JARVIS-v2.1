import asyncio, base64, os, re, subprocess, time, webbrowser, winreg
from urllib.parse import quote, quote_plus
import requests

DEFAULTS = {"model": "qwen3.5:4b", "voice": True, "speaker": "en-GB-RyanNeural", "rate": 5, "pitch": 0,
            "address": "Sir", "accent": "#00f0ff", "bg": "#030b16", "panel": "#071625", "font": 14, "spin": 5}
NOWINDOW = 0x08000000
PROCESSES = {"chrome": "chrome", "edge": "msedge", "firefox": "firefox", "vs code": "Code", "vscode": "Code",
             "notepad": "notepad", "calculator": "CalculatorApp", "terminal": "WindowsTerminal",
             "word": "WINWORD", "excel": "EXCEL", "spotify": "Spotify"}
FOLDERS = {"desktop": "Desktop", "documents": "Personal", "pictures": "My Pictures",
           "downloads": "{374DE290-123F-4565-9164-39C4925E467B}"}
pending = None  # (description, action, time) waiting for "yes"

def clean(text):
    """Remove markdown, links and emoji so they are never read aloud."""
    text = re.sub(r"```.*?```", " The code is on screen. ", text, flags=re.S)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "the link", text)
    return re.sub(r"[*_`#>|~]|[\U0001F000-\U0001FAFF\u2600-\u27BF]", "", text).strip()

def synth(text, cfg):
    import edge_tts
    async def go():
        speech = edge_tts.Communicate(text, cfg["speaker"], rate=f"{int(cfg['rate']):+d}%",
                                      pitch=f"{int(cfg['pitch']):+d}Hz")
        return b"".join([c["data"] async for c in speech.stream() if c["type"] == "audio"])
    return base64.b64encode(asyncio.run(asyncio.wait_for(go(), 20))).decode()

def folder(name):
    key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
        return os.path.expandvars(winreg.QueryValueEx(k, FOLDERS[name])[0])

def shell(*args):
    return subprocess.run(args, capture_output=True, creationflags=NOWINDOW).returncode == 0

def confirm(description, action):
    global pending
    pending = (description, action, time.time())
    return f"Shall I {description}, Sir? Say yes or no."

def close(name):
    exe = PROCESSES.get(name, name) + ".exe"
    # no /F: the app can still ask to save unsaved work
    return f"Asked {name} to close, Sir." if shell("taskkill", "/IM", exe) else f"I couldn't close {name}, Sir."

def create(kind, name, place, content):
    if re.search(r'[\\/:*?"<>|]', name) or name.strip(". ") == "":
        return "That name isn't allowed, Sir."
    if kind == "file" and "." not in name:
        name += ".txt"
    path = os.path.join(folder(place), name)
    try:
        if kind == "folder":
            os.mkdir(path)
        else:
            with open(path, "x", encoding="utf-8") as f: f.write(content)
    except FileExistsError:
        return f"{name} already exists, Sir. I left it untouched."
    except OSError as e:
        return f"I couldn't create it: {e.strerror}"
    return f"Created the {kind} {name} in {place}, Sir."

def song(title, service):
    if service == "spotify":
        os.startfile("spotify:search:" + quote(title))
        return f"Searching Spotify for {title}, Sir."
    url = "https://www.youtube.com/results?search_query=" + quote_plus(title)
    try:
        found = re.search(r'"videoId":"([\w-]{11})"', requests.get(url, timeout=6).text)
        if found: url = "https://www.youtube.com/watch?v=" + found[1]
    except requests.RequestException:
        pass
    webbrowser.open(url)
    return f"Here's {title} on YouTube, Sir."

def run(api, t):
    global pending
    low = t.lower()
    if pending:
        description, action, when = pending
        pending = None
        if low in ("yes", "yes please", "confirm", "do it") and time.time() - when < 30:
            return action()
        if low in ("no", "cancel"):
            return "Cancelled, Sir."
    if m := re.match(r"(?:create|make) (?:a |an )?(?:new )?(folder|file)(?: named| called)? (.+?)"
                     r"(?: (?:in|on) (?:my |the )?(desktop|documents|downloads|pictures))?"
                     r"(?: (?:with text|saying|containing) (.+))?$", t, re.I):
        return create(m[1].lower(), m[2], (m[3] or "desktop").lower(), m[4] or "")
    if m := re.match(r"(?:close|quit|exit) (.+)", low):
        name = m[1]
        if name not in PROCESSES and (not re.fullmatch(r"[\w-]+", name) or name in ("explorer", "jarvis")):
            return "I won't close that one, Sir."
        return confirm(f"close {name}", lambda: close(name))
    if m := re.match(r"(?:play|search (?:for )?(?:the )?song) (.+?)(?: on (youtube|spotify))?$", low):
        if m[1] not in ("music", "the music", "song", "the song"):
            return song(m[1], m[2])
    if m := re.match(r"(?:set )?(volume|brightness)(?: to| at)? (\d+)", low):
        level = min(int(m[2]), 100)
        if m[1] == "volume":
            from __main__ import press
            for _ in range(50): press(0xAE)
            for _ in range(level // 2): press(0xAF)
        elif not shell("powershell", "-NoProfile", "-Command",
                       "(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods)"
                       f".WmiSetBrightness(1,{level})"):
            return "This display won't let me change brightness, Sir."
        return f"{m[1].title()} set to {level}, Sir."
    if m := re.match(r"open (wifi|wi-fi|bluetooth|display|sound|battery|apps)(?: settings)?$", low):
        page = {"wifi": "network-wifi", "wi-fi": "network-wifi", "battery": "batterysaver",
                "apps": "appsfeatures"}.get(m[1], m[1])
        os.startfile("ms-settings:" + page)
        return f"Opening {m[1]} settings, Sir."
    if low in ("shutdown", "shut down", "shut down computer", "restart", "restart computer"):
        flag = "/r" if "restart" in low else "/s"
        word = "restart" if flag == "/r" else "shut down"
        return confirm(f"{word} the computer", lambda: f"You have 30 seconds, Sir. Say cancel shutdown to stop."
                       if shell("shutdown", flag, "/t", "30") else "Windows refused, Sir.")
    if low == "cancel shutdown":
        return "Cancelled, Sir." if shell("shutdown", "/a") else "Nothing was scheduled, Sir."
    if low in ("sleep computer", "go to sleep"):
        return confirm("put the computer to sleep", lambda: "Goodnight, Sir."
                       if shell("rundll32", "powrprof.dll,SetSuspendState", "0,1,0") else "That failed, Sir.")
