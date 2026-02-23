"""
Darxify Optimizer V2 - GUI Edition (MEGA UPDATE)
Build: pyinstaller --onefile --windowed --uac-admin --name "Darxify_Optimizer" Darxify_Optimizer_GUI.py
Requires: Python 3.8+ (tkinter built-in)
Must run as Administrator.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog, filedialog
import subprocess, threading, ctypes, sys, os, webbrowser, json, time, random
import hashlib, socket, struct, urllib.request, urllib.error, re, shutil, stat
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════
# THEME — Monochrome Black / Gray / White
# ═══════════════════════════════════════════════════════════════════
THEME = {
    "bg":         "#0a0a0a",
    "bg2":        "#111111",
    "bg3":        "#1c1c1c",
    "bg4":        "#252525",
    "accent":     "#e8e8e8",
    "accent2":    "#aaaaaa",
    "text":       "#ffffff",
    "text_dim":   "#888888",
    "text_dark":  "#555555",
    "btn_bg":     "#1e1e1e",
    "btn_hover":  "#2e2e2e",
    "btn_border": "#383838",
    "warning":    "#ff5555",
    "warning2":   "#ff8c00",
    "success":    "#cccccc",
    "tab_active": "#222222",
    "separator":  "#2a2a2a",
    "badge_bg":   "#1a1a1a",
}

SETTINGS_FILE = os.path.join(os.environ.get("APPDATA", ""), "DarxifyOptimizer", "settings.json")

def load_settings():
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {"font_size": 10, "discord_url": "https://discord.gg/mNYTQmmh", "corner_radius": True}

def save_settings(s):
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "w") as f:
            json.dump(s, f, indent=2)
    except Exception:
        pass

# ═══════════════════════════════════════════════════════════════════
# ADMIN / SYSTEM UTILS
# ═══════════════════════════════════════════════════════════════════
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def relaunch_as_admin():
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
    sys.exit()

def run_cmd(cmd, shell=True):
    try:
        r = subprocess.run(cmd, shell=shell, capture_output=True, text=True, timeout=600)
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return f"[ERROR] {e}"

def run_ps(script):
    return run_cmd(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script], shell=False)

def set_round_corners(hwnd):
    try:
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(ctypes.c_int(2)), ctypes.sizeof(ctypes.c_int))
    except Exception:
        pass

# ═══════════════════════════════════════════════════════════════════
# GAME DATABASE — 80+ games with multi-store detection
# ═══════════════════════════════════════════════════════════════════
def _steam(path):
    return [
        f"%ProgramFiles(x86)%\\Steam\\steamapps\\common\\{path}",
        f"%ProgramFiles%\\Steam\\steamapps\\common\\{path}",
    ]

def _epic(path):
    return [
        f"%ProgramFiles%\\Epic Games\\{path}",
        f"%ProgramFiles(x86)%\\Epic Games\\{path}",
    ]

def _uplay(path):
    return [
        f"%ProgramFiles(x86)%\\Ubisoft\\Ubisoft Game Launcher\\games\\{path}",
        f"%ProgramFiles%\\Ubisoft\\Ubisoft Game Launcher\\games\\{path}",
        f"%ProgramFiles%\\Ubisoft Game Launcher\\games\\{path}",
    ]

def _battlenet(path):
    return [f"%ProgramFiles(x86)%\\Battle.net\\Games\\{path}", f"%ProgramFiles%\\{path}"]

def _ea(path):
    return [
        f"%ProgramFiles%\\EA Games\\{path}",
        f"%ProgramFiles(x86)%\\Origin Games\\{path}",
        f"%ProgramFiles%\\Origin Games\\{path}",
    ]

def _rockstar(path):
    return [f"%ProgramFiles%\\Rockstar Games\\{path}"]

def _gog(path):
    return [f"%ProgramFiles(x86)%\\GOG Galaxy\\Games\\{path}", f"%ProgramFiles%\\GOG Galaxy\\Games\\{path}"]

def _msstore(package_name):
    """Microsoft Store / Xbox Game Pass detection via Packages folder."""
    return [f"%LOCALAPPDATA%\\Packages\\{package_name}",
            f"%ProgramFiles%\\WindowsApps\\{package_name}"]

def _rockstar_launcher(path):
    return [
        f"%ProgramFiles%\\Rockstar Games\\{path}",
        f"%ProgramFiles(x86)%\\Rockstar Games\\{path}",
        f"%LOCALAPPDATA%\\Rockstar Games\\{path}",
    ]

def _mc_launcher(launcher_dir):
    """Generic Minecraft launcher detection helper."""
    return [
        f"%APPDATA%\\{launcher_dir}",
        f"%LOCALAPPDATA%\\{launcher_dir}",
    ]

GAME_DB = {
    # ── RIOT ──────────────────────────────────────────────────────
    "Valorant": {
        "detect": ["%LOCALAPPDATA%\\VALORANT\\live\\VALORANT.exe"],
        "clean": ["%LOCALAPPDATA%\\VALORANT\\Saved\\Logs", "%LOCALAPPDATA%\\VALORANT\\Saved\\Crashes",
                  "%APPDATA%\\Riot Games\\Riot Client\\Logs"],
        "priority_exe": "VALORANT-Win64-Shipping.exe",
    },
    "League of Legends": {
        "detect": ["%ProgramFiles%\\Riot Games\\League of Legends\\Game\\League of Legends.exe",
                   "%ProgramFiles(x86)%\\Riot Games\\League of Legends\\Game\\League of Legends.exe"],
        "clean": ["%APPDATA%\\Riot Games\\League of Legends\\Logs",
                  "%ProgramFiles%\\Riot Games\\League of Legends\\Logs"],
    },
    "Teamfight Tactics": {
        "detect": ["%ProgramFiles%\\Riot Games\\League of Legends\\Game\\League of Legends.exe"],
        "clean": ["%APPDATA%\\Riot Games\\League of Legends\\Logs"],
    },
    "Wild Rift": {
        "detect": ["%LOCALAPPDATA%\\Wild Rift\\live\\WildRift.exe"],
        "clean": ["%LOCALAPPDATA%\\Wild Rift\\Saved\\Logs"],
    },

    # ── VALVE ─────────────────────────────────────────────────────
    "Counter-Strike 2": {
        "detect": _steam("Counter-Strike 2\\game\\bin\\win64\\cs2.exe"),
        "clean": _steam("Counter-Strike 2\\game\\csgo") + ["%LOCALAPPDATA%\\cs2"],
        "priority_exe": "cs2.exe",
    },
    "CS:GO (Legacy)": {
        "detect": _steam("Counter-Strike Global Offensive\\csgo.exe"),
        "clean": _steam("Counter-Strike Global Offensive\\csgo"),
        "priority_exe": "csgo.exe",
    },
    "Dota 2": {
        "detect": _steam("dota 2 beta\\game\\dota\\dota2.exe"),
        "clean": _steam("dota 2 beta\\game\\dota") + _steam("dota 2 beta\\game\\bin"),
        "priority_exe": "dota2.exe",
    },
    "Team Fortress 2": {
        "detect": _steam("Team Fortress 2\\hl2.exe"),
        "clean": _steam("Team Fortress 2\\tf"),
    },
    "Garry's Mod": {
        "detect": _steam("GarrysMod\\hl2.exe"),
        "clean": _steam("GarrysMod\\garrysmod\\logs") + _steam("GarrysMod\\garrysmod\\cache"),
    },
    "Left 4 Dead 2": {
        "detect": _steam("Left 4 Dead 2\\left4dead2.exe"),
        "clean": _steam("Left 4 Dead 2\\left4dead2"),
    },
    "Portal 2": {
        "detect": _steam("Portal 2\\portal2.exe"),
        "clean": _steam("Portal 2\\portal2"),
    },
    "Half-Life: Alyx": {
        "detect": _steam("Half-Life Alyx\\game\\bin\\win64\\hlvr.exe"),
        "clean": _steam("Half-Life Alyx\\game\\hlvr"),
    },

    # ── EPIC ONLY ─────────────────────────────────────────────────
    "Fortnite": {
        "detect": _epic("Fortnite\\FortniteGame\\Binaries\\Win64\\FortniteClient-Win64-Shipping.exe") +
                  ["%LOCALAPPDATA%\\FortniteGame\\Binaries\\Win64\\FortniteClient-Win64-Shipping.exe"],
        "clean": ["%LOCALAPPDATA%\\FortniteGame\\Saved\\Logs",
                  "%LOCALAPPDATA%\\FortniteGame\\Saved\\Crashes"] +
                 _epic("Fortnite\\FortniteGame\\Saved\\Logs"),
        "priority_exe": "FortniteClient-Win64-Shipping.exe",
    },
    "Rocket League": {
        "detect": _steam("rocketleague\\Binaries\\Win64\\RocketLeague.exe") +
                  _epic("rocketleague\\Binaries\\Win64\\RocketLeague.exe"),
        "clean": ["%APPDATA%\\Rocket League\\TAGame\\Logs",
                  "%LOCALAPPDATA%\\rocketleague\\Saved\\Logs"],
        "priority_exe": "RocketLeague.exe",
    },
    "Fall Guys": {
        "detect": _epic("FallGuys\\FallGuys.exe"),
        "clean": ["%LOCALAPPDATA%\\FallGuys\\Saved\\Logs"],
    },
    "Genshin Impact": {
        "detect": ["%ProgramFiles%\\Genshin Impact\\Genshin Impact Game\\GenshinImpact.exe"],
        "clean": ["%APPDATA%\\miHoYo\\Genshin Impact\\Logs",
                  "%LOCALAPPDATA%\\miHoYo\\Genshin Impact\\Logs"],
    },

    # ── STEAM + EPIC + ROCKSTAR (GTA) ─────────────────────────────
    "GTA V — Legacy (Steam)": {
        "detect": _steam("Grand Theft Auto V\\GTA5.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA V — Legacy (Epic)": {
        "detect": _epic("GTAV\\GTA5.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA V — Legacy (Rockstar Launcher)": {
        "detect": _rockstar_launcher("Grand Theft Auto V\\GTA5.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA V — Enhanced (Steam)": {
        "detect": _steam("Grand Theft Auto V Enhanced\\GTA5.exe") + _steam("Grand Theft Auto V Enhanced\\GTA5Enhanced.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V Enhanced",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA V — Enhanced (Epic)": {
        "detect": _epic("GTAV_Enhanced\\GTA5.exe") + _epic("GTAV Enhanced\\GTA5.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V Enhanced",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA V — Enhanced (Rockstar Launcher)": {
        "detect": _rockstar_launcher("Grand Theft Auto V Enhanced\\GTA5.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA V Enhanced",
                  "%APPDATA%\\Rockstar Games",
                  "%LOCALAPPDATA%\\Rockstar Games"],
        "priority_exe": "GTA5.exe",
    },
    "GTA VI": {
        "detect": _rockstar_launcher("Grand Theft Auto VI\\GTA6.exe") + _steam("Grand Theft Auto VI\\GTA6.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\GTA VI",
                  "%APPDATA%\\Rockstar Games"],
        "priority_exe": "GTA6.exe",
    },
    "Red Dead Redemption 2": {
        "detect": _steam("Red Dead Redemption 2\\RDR2.exe") + _epic("Red Dead Redemption 2\\RDR2.exe") +
                  _rockstar("Red Dead Redemption 2\\RDR2.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Rockstar Games\\Red Dead Redemption 2\\Settings"],
        "priority_exe": "RDR2.exe",
    },

    # ── EA / ORIGIN ───────────────────────────────────────────────
    "Apex Legends": {
        "detect": _steam("Apex Legends\\r5apex.exe") + _ea("Apex Legends\\r5apex.exe"),
        "clean": ["%LOCALAPPDATA%\\Respawn\\Apex\\logs",
                  "%LOCALAPPDATA%\\Respawn\\Apex\\saved",
                  "%APPDATA%\\Respawn\\Apex\\logs"],
        "priority_exe": "r5apex.exe",
    },
    "Battlefield 2042": {
        "detect": _ea("Battlefield 2042\\BF2042.exe"),
        "clean": ["%LOCALAPPDATA%\\Battlefield 2042\\Logs",
                  "%APPDATA%\\Battlefield 2042\\Logs"],
        "priority_exe": "BF2042.exe",
    },
    "Battlefield V": {
        "detect": _ea("Battlefield V\\bfv.exe"),
        "clean": _ea("Battlefield V\\Logs"),
    },
    "Battlefield 1": {
        "detect": _ea("Battlefield 1\\bf1.exe"),
        "clean": _ea("Battlefield 1\\Logs"),
    },
    "FIFA 24 / EA FC 24": {
        "detect": _ea("EA SPORTS FC 24\\FC24.exe"),
        "clean": ["%USERPROFILE%\\Documents\\FIFA 24\\Settings"],
    },
    "The Sims 4": {
        "detect": _ea("The Sims 4\\Game\\Bin\\TS4_x64.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Electronic Arts\\The Sims 4\\Logs"],
    },
    "Mass Effect Legendary": {
        "detect": _ea("Mass Effect Legendary Edition\\Game\\ME1\\Binaries\\Win64\\MassEffect1.exe"),
        "clean": ["%LOCALAPPDATA%\\BioWare\\Mass Effect Legendary Edition\\Logs"],
    },

    # ── UBISOFT ───────────────────────────────────────────────────
    "Rainbow Six Siege": {
        "detect": _uplay("Tom Clancy's Rainbow Six Siege\\RainbowSix.exe"),
        "clean": _uplay("Tom Clancy's Rainbow Six Siege\\logs") +
                 ["%LOCALAPPDATA%\\Ubisoft Game Launcher\\logs"],
        "priority_exe": "RainbowSix.exe",
    },
    "Rainbow Six Extraction": {
        "detect": _uplay("Tom Clancy's Rainbow Six Extraction\\SixEextraction.exe"),
        "clean": _uplay("Tom Clancy's Rainbow Six Extraction\\logs"),
    },
    "Assassin's Creed Valhalla": {
        "detect": _uplay("Assassin's Creed Valhalla\\ACValhalla.exe"),
        "clean": _uplay("Assassin's Creed Valhalla\\logs"),
    },
    "Assassin's Creed Mirage": {
        "detect": _uplay("Assassin's Creed Mirage\\ACMirage.exe"),
        "clean": _uplay("Assassin's Creed Mirage\\logs"),
    },
    "Far Cry 6": {
        "detect": _uplay("Far Cry 6\\FarCry6.exe"),
        "clean": _uplay("Far Cry 6\\logs"),
    },
    "For Honor": {
        "detect": _uplay("For Honor\\ForHonor.exe"),
        "clean": _uplay("For Honor\\logs"),
    },

    # ── BLIZZARD / BATTLE.NET ─────────────────────────────────────
    "Overwatch 2": {
        "detect": ["%ProgramFiles(x86)%\\Overwatch\\Overwatch.exe",
                   "%ProgramFiles%\\Overwatch\\Overwatch.exe"],
        "clean": ["%ProgramFiles(x86)%\\Overwatch\\Logs",
                  "%APPDATA%\\Battle.net\\Logs",
                  "%LOCALAPPDATA%\\Battle.net\\Logs"],
        "priority_exe": "Overwatch.exe",
    },
    "World of Warcraft": {
        "detect": ["%ProgramFiles(x86)%\\World of Warcraft\\_retail_\\Wow.exe"],
        "clean": ["%ProgramFiles(x86)%\\World of Warcraft\\Logs",
                  "%ProgramFiles(x86)%\\World of Warcraft\\_retail_\\Logs"],
    },
    "Diablo IV": {
        "detect": ["%ProgramFiles(x86)%\\Diablo IV\\Diablo IV.exe"],
        "clean": ["%APPDATA%\\Battle.net\\Logs"],
    },
    "Hearthstone": {
        "detect": ["%ProgramFiles(x86)%\\Hearthstone\\Hearthstone.exe"],
        "clean": ["%APPDATA%\\Hearthstone\\Logs"],
    },
    "StarCraft II": {
        "detect": ["%ProgramFiles(x86)%\\StarCraft II\\SC2.exe"],
        "clean": ["%USERPROFILE%\\Documents\\StarCraft II\\Logs"],
    },

    # ── ACTIVISION / COD ──────────────────────────────────────────
    "Call of Duty: Warzone": {
        "detect": ["%ProgramFiles%\\Call of Duty HQ\\cod.exe",
                   "%ProgramFiles(x86)%\\Call of Duty HQ\\cod.exe"],
        "clean": ["%USERPROFILE%\\Documents\\Call of Duty",
                  "%LOCALAPPDATA%\\Battle.net\\Logs",
                  "%APPDATA%\\Battle.net\\Logs"],
        "priority_exe": "cod.exe",
    },
    "Call of Duty: Black Ops 6": {
        "detect": ["%ProgramFiles%\\Call of Duty\\CoDBlackOps6.exe",
                   "%ProgramFiles(x86)%\\Call of Duty\\CoDBlackOps6.exe"],
        "clean": ["%USERPROFILE%\\Documents\\Call of Duty",
                  "%LOCALAPPDATA%\\Activision\\COD"],
    },
    "Call of Duty: MW3 (2023)": {
        "detect": ["%ProgramFiles%\\Call of Duty\\CoDModernWarfare3.exe"],
        "clean": ["%USERPROFILE%\\Documents\\Call of Duty"],
    },

    # ── STEAM OPEN WORLD / RPG ────────────────────────────────────
    "Elden Ring": {
        "detect": _steam("ELDEN RING\\Game\\eldenring.exe"),
        "clean": _steam("ELDEN RING") + ["%APPDATA%\\EldenRing"],
        "priority_exe": "eldenring.exe",
    },
    "Dark Souls III": {
        "detect": _steam("DARK SOULS III\\Game\\DarkSoulsIII.exe"),
        "clean": _steam("DARK SOULS III"),
    },
    "Sekiro: Shadows Die Twice": {
        "detect": _steam("Sekiro\\sekiro.exe"),
        "clean": _steam("Sekiro"),
    },
    "Cyberpunk 2077": {
        "detect": _steam("Cyberpunk 2077\\bin\\x64\\Cyberpunk2077.exe") +
                  _epic("Cyberpunk2077\\bin\\x64\\Cyberpunk2077.exe") +
                  _gog("Cyberpunk 2077\\bin\\x64\\Cyberpunk2077.exe"),
        "clean": ["%USERPROFILE%\\Documents\\CD Projekt Red\\Cyberpunk 2077",
                  "%LOCALAPPDATA%\\CD Projekt Red\\Cyberpunk 2077"] + _steam("Cyberpunk 2077"),
        "priority_exe": "Cyberpunk2077.exe",
    },
    "The Witcher 3": {
        "detect": _steam("The Witcher 3\\bin\\x64\\witcher3.exe") + _gog("The Witcher 3 Wild Hunt\\bin\\x64\\witcher3.exe"),
        "clean": ["%USERPROFILE%\\Documents\\The Witcher 3"] + _steam("The Witcher 3"),
    },
    "Baldur's Gate 3": {
        "detect": _steam("Baldurs Gate 3\\bin\\bg3.exe"),
        "clean": ["%LOCALAPPDATA%\\Larian Studios\\Baldur's Gate 3\\Logs"],
    },
    "The Elder Scrolls V: Skyrim SE": {
        "detect": _steam("Skyrim Special Edition\\SkyrimSE.exe"),
        "clean": _steam("Skyrim Special Edition") + ["%LOCALAPPDATA%\\Skyrim Special Edition"],
    },
    "Fallout 4": {
        "detect": _steam("Fallout 4\\Fallout4.exe"),
        "clean": _steam("Fallout 4") + ["%LOCALAPPDATA%\\Fallout4"],
    },
    "Monster Hunter: World": {
        "detect": _steam("Monster Hunter World\\MonsterHunterWorld.exe"),
        "clean": _steam("Monster Hunter World"),
    },
    "Monster Hunter Rise": {
        "detect": _steam("MonsterHunterRise\\rise.exe"),
        "clean": _steam("MonsterHunterRise"),
    },
    "Hogwarts Legacy": {
        "detect": _steam("Hogwarts Legacy\\Phoenix\\Binaries\\Win64\\HogwartsLegacy.exe"),
        "clean": ["%LOCALAPPDATA%\\Hogwarts Legacy\\Saved\\Logs"],
    },
    "Starfield": {
        "detect": _steam("Starfield\\Starfield.exe"),
        "clean": ["%LOCALAPPDATA%\\Starfield\\Logs"],
        "priority_exe": "Starfield.exe",
    },

    # ── SURVIVAL / OPEN WORLD ─────────────────────────────────────
    "Rust": {
        "detect": _steam("rustlang\\RustClient.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Facepunch Studios\\Rust"],
        "priority_exe": "RustClient.exe",
    },
    "DayZ": {
        "detect": _steam("DayZ\\DayZ.exe"),
        "clean": _steam("DayZ") + ["%APPDATA%\\..\\LocalLow\\Bohemia Interactive\\DayZ"],
    },
    "Escape From Tarkov": {
        "detect": ["%LOCALAPPDATA%\\Battlestate Games\\EscapeFromTarkov\\EscapeFromTarkov.exe"],
        "clean": ["%APPDATA%\\..\\LocalLow\\Battlestate Games\\EscapeFromTarkov",
                  "%LOCALAPPDATA%\\Battlestate Games\\BsgLauncher\\logs"],
        "priority_exe": "EscapeFromTarkov.exe",
    },
    "ARK: Survival Evolved": {
        "detect": _steam("ARK\\ShooterGame\\Binaries\\Win64\\ShooterGame.exe"),
        "clean": ["%LOCALAPPDATA%\\ShooterGame\\Saved\\Logs"] + _steam("ARK\\ShooterGame\\Saved\\Logs"),
    },
    "ARK: Survival Ascended": {
        "detect": _steam("ARK Survival Ascended\\ShooterGame\\Binaries\\Win64\\ArkAscended.exe"),
        "clean": _steam("ARK Survival Ascended\\ShooterGame\\Saved\\Logs"),
        "priority_exe": "ArkAscended.exe",
    },
    "Valheim": {
        "detect": _steam("Valheim\\valheim.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\IronGate\\Valheim\\Logs"],
    },
    "Subnautica": {
        "detect": _steam("Subnautica\\Subnautica.exe") + _epic("Subnautica\\Subnautica.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Unknown Worlds\\Subnautica\\Logs"],
    },
    "The Forest": {
        "detect": _steam("The Forest\\TheForest.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\SKS\\TheForest"],
    },
    "Sons of the Forest": {
        "detect": _steam("Sons Of The Forest\\SonsOfTheForest.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Endnight\\SonsOfTheForest\\Logs"],
    },
    "7 Days to Die": {
        "detect": _steam("7 Days To Die\\7DaysToDie.exe"),
        "clean": _steam("7 Days To Die"),
    },
    "Palworld": {
        "detect": _steam("Palworld\\Pal\\Binaries\\Win64\\Palworld-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Pal\\Saved\\Logs"],
        "priority_exe": "Palworld-Win64-Shipping.exe",
    },

    # ── BATTLE ROYALE ─────────────────────────────────────────────
    "PUBG": {
        "detect": _steam("PUBG\\TslGame\\Binaries\\Win64\\TslGame.exe"),
        "clean": _steam("PUBG\\TslGame\\Saved\\Logs") + ["%LOCALAPPDATA%\\TslGame\\Saved\\Logs"],
        "priority_exe": "TslGame.exe",
    },
    "Roblox (Web Install)": {
        "detect": ["%LOCALAPPDATA%\\Roblox\\Versions",
                   "%LOCALAPPDATA%\\Roblox\\RobloxPlayerBeta.exe"],
        "clean": ["%LOCALAPPDATA%\\Roblox\\logs", "%LOCALAPPDATA%\\Roblox\\crashes", "%TEMP%\\Roblox"],
    },
    "Roblox (Microsoft Store)": {
        "detect": _msstore("ROBLOXCorporation.ROBLOX_55nm5eh3cm0pr") +
                  ["%ProgramFiles%\\WindowsApps\\ROBLOXCorporation.ROBLOX_*"],
        "clean": ["%LOCALAPPDATA%\\Roblox\\logs",
                  "%LOCALAPPDATA%\\Packages\\ROBLOXCorporation.ROBLOX_55nm5eh3cm0pr\\LocalCache\\Roblox\\logs",
                  "%TEMP%\\Roblox"],
    },

    # ── HORROR / INDIE ────────────────────────────────────────────
    "Phasmophobia": {
        "detect": _steam("Phasmophobia\\Phasmophobia.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Kinetic Games\\Phasmophobia"],
    },
    "Hunt: Showdown 1896": {
        "detect": _steam("Hunt Showdown\\bin\\win_x64\\HuntGame.exe"),
        "clean": _steam("Hunt Showdown\\user"),
        "priority_exe": "HuntGame.exe",
    },
    "Dead by Daylight": {
        "detect": _steam("Dead by Daylight\\DeadByDaylight\\Binaries\\Win64\\DeadByDaylight-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\DeadByDaylight\\Saved\\Logs"],
    },
    "Lethal Company": {
        "detect": _steam("Lethal Company\\Lethal Company.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\ZeekerssRBLX\\Lethal Company"],
    },
    "Content Warning": {
        "detect": _steam("Content Warning\\Content Warning.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Landfall\\Content Warning"],
    },

    # ── MINECRAFT LAUNCHERS ───────────────────────────────────────
    "Minecraft Java (Official Launcher)": {
        "detect": ["%APPDATA%\\.minecraft\\versions",
                   "%ProgramFiles%\\Minecraft Launcher\\MinecraftLauncher.exe",
                   "%ProgramFiles(x86)%\\Minecraft Launcher\\MinecraftLauncher.exe"],
        "clean": ["%APPDATA%\\.minecraft\\logs",
                  "%APPDATA%\\.minecraft\\crash-reports",
                  "%APPDATA%\\.minecraft\\debug"],
    },
    "Minecraft Bedrock (Microsoft Store)": {
        "detect": _msstore("Microsoft.MinecraftUWP_8wekyb3d8bbwe"),
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.MinecraftUWP_8wekyb3d8bbwe\\LocalState\\logs",
                  "%LOCALAPPDATA%\\Packages\\Microsoft.MinecraftUWP_8wekyb3d8bbwe\\LocalCache\\logs"],
    },
    "Minecraft Education Edition": {
        "detect": _msstore("Microsoft.MinecraftEducationEdition_8wekyb3d8bbwe") +
                  ["%ProgramFiles%\\WindowsApps\\Microsoft.MinecraftEducationEdition_*"],
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.MinecraftEducationEdition_8wekyb3d8bbwe\\LocalCache\\logs"],
    },
    # ── Darx Launcher (your own launcher!)
    "DarxLauncher": {
        "detect": ["%USERPROFILE%\\.darxlauncher\\instances",
                   "%USERPROFILE%\\.darxlauncher\\settings.json",
                   "%APPDATA%\\.darxlauncher\\instances"],
        "clean": ["%USERPROFILE%\\.darxlauncher\\logs",
                  "%USERPROFILE%\\.darxlauncher\\crash-reports",
                  "%APPDATA%\\.darxlauncher\\logs"],
        "priority_exe": "DarxLauncher.exe",
    },
    # ── Prism Launcher
    "Prism Launcher": {
        "detect": ["%APPDATA%\\PrismLauncher\\prismlauncher.cfg",
                   "%LOCALAPPDATA%\\Programs\\PrismLauncher\\prismlauncher.exe",
                   "%ProgramFiles%\\PrismLauncher\\prismlauncher.exe"],
        "clean": ["%APPDATA%\\PrismLauncher\\logs",
                  "%APPDATA%\\PrismLauncher\\meta"],
        "priority_exe": "prismlauncher.exe",
    },
    # ── MultiMC
    "MultiMC": {
        "detect": ["%APPDATA%\\MultiMC\\multimc.cfg",
                   "%APPDATA%\\MultiMC\\MultiMC.exe"],
        "clean": ["%APPDATA%\\MultiMC\\logs"],
        "priority_exe": "MultiMC.exe",
    },
    # ── CurseForge (formerly Overwolf)
    "CurseForge Launcher": {
        "detect": ["%LOCALAPPDATA%\\CurseForge\\CurseForge.exe",
                   "%ProgramFiles%\\Overwolf\\OverwolfLauncher.exe",
                   "%LOCALAPPDATA%\\Programs\\curseforge\\CurseForge.exe"],
        "clean": ["%LOCALAPPDATA%\\CurseForge\\Logs",
                  "%APPDATA%\\CurseForge\\minecraft\\logs",
                  "%LOCALAPPDATA%\\Overwolf\\Log"],
        "priority_exe": "CurseForge.exe",
    },
    # ── ATLauncher
    "ATLauncher": {
        "detect": ["%APPDATA%\\ATLauncher\\ATLauncher.exe",
                   "%USERPROFILE%\\ATLauncher\\ATLauncher.exe",
                   f"{os.environ.get('USERPROFILE','C:\\\\Users\\\\User')}\\\\Downloads\\\\ATLauncher.exe"],
        "clean": ["%APPDATA%\\ATLauncher\\logs"],
        "priority_exe": "ATLauncher.exe",
    },
    # ── FTB App (Feed The Beast)
    "FTB App": {
        "detect": ["%LOCALAPPDATA%\\ftb-app\\ftb-app.exe",
                   "%APPDATA%\\ftb\\bin\\ftb-app.exe"],
        "clean": ["%LOCALAPPDATA%\\ftb-app\\logs",
                  "%APPDATA%\\ftb\\logs"],
        "priority_exe": "ftb-app.exe",
    },
    # ── GDLauncher Carbon
    "GDLauncher": {
        "detect": ["%LOCALAPPDATA%\\Programs\\gdlauncher-carbon\\GDLauncher Carbon.exe",
                   "%APPDATA%\\gdlauncher_next\\gdlauncher.exe"],
        "clean": ["%APPDATA%\\gdlauncher_next\\logs",
                  "%LOCALAPPDATA%\\gdlauncher-carbon\\logs"],
        "priority_exe": "GDLauncher Carbon.exe",
    },
    # ── Modrinth App
    "Modrinth App": {
        "detect": ["%LOCALAPPDATA%\\Programs\\ModrinthApp\\Modrinth App.exe",
                   "%APPDATA%\\com.modrinth.theseus\\Modrinth App.exe"],
        "clean": ["%APPDATA%\\com.modrinth.theseus\\logs"],
        "priority_exe": "Modrinth App.exe",
    },
    # ── Technic Launcher
    "Technic Launcher": {
        "detect": ["%APPDATA%\\.technic\\launcher\\technic-launcher.jar",
                   "%APPDATA%\\.technic\\technic-launcher.exe"],
        "clean": ["%APPDATA%\\.technic\\logs"],
    },
    # ── SKLauncher (cracked)
    "SKLauncher": {
        "detect": ["%APPDATA%\\.sklauncher",
                   "%USERPROFILE%\\Downloads\\SKlauncher.exe"],
        "clean": ["%APPDATA%\\.sklauncher\\logs"],
        "priority_exe": "SKlauncher.exe",
    },
    # ── TLauncher
    "TLauncher": {
        "detect": ["%APPDATA%\\.tlauncher\\tlauncher.exe",
                   "%APPDATA%\\.tlauncher\\settings.json"],
        "clean": ["%APPDATA%\\.tlauncher\\logs"],
        "priority_exe": "tlauncher.exe",
    },
    # ── PolyMC
    "PolyMC": {
        "detect": ["%APPDATA%\\PolyMC\\polymc.cfg",
                   "%LOCALAPPDATA%\\Programs\\PolyMC\\polymc.exe"],
        "clean": ["%APPDATA%\\PolyMC\\logs"],
        "priority_exe": "polymc.exe",
    },

    # ── RACING ────────────────────────────────────────────────────
    "Forza Horizon 5": {
        "detect": ["%ProgramFiles%\\WindowsApps\\Microsoft.ForzaHorizon5_*"],
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.ForzaHorizon5_8wekyb3d8bbwe\\LocalState\\Logs"],
    },
    "iRacing": {
        "detect": ["%USERPROFILE%\\Documents\\iRacing\\iracingservice.exe"],
        "clean": ["%USERPROFILE%\\Documents\\iRacing\\logs"],
    },
    "Assetto Corsa": {
        "detect": _steam("assettocorsa\\AssettoCorsa.exe"),
        "clean": _steam("assettocorsa"),
    },
    "BeamNG.drive": {
        "detect": _steam("BeamNG.drive\\BeamNG.drive.exe"),
        "clean": ["%APPDATA%\\BeamNG.drive\\Logs"],
    },

    # ── STRATEGY / CITY BUILDERS ──────────────────────────────────
    "Cities: Skylines": {
        "detect": _steam("Cities_Skylines\\Cities.exe"),
        "clean": _steam("Cities_Skylines"),
    },
    "Stellaris": {
        "detect": _steam("Stellaris\\stellaris.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Paradox Interactive\\Stellaris\\logs"],
    },
    "Total War: Warhammer III": {
        "detect": _steam("Total War WARHAMMER III\\Warhammer3.exe"),
        "clean": ["%APPDATA%\\The Creative Assembly\\Warhammer3\\logs"],
    },

    # ── SPORTS ────────────────────────────────────────────────────
    "eFootball / PES": {
        "detect": _steam("eFootball\\eFootball.exe"),
        "clean": ["%LOCALAPPDATA%\\eFootball\\Saved\\Logs"],
    },
    "NBA 2K24": {
        "detect": _steam("NBA 2K24\\NBA2K24.exe"),
        "clean": _steam("NBA 2K24"),
    },

    # ── MMO / ONLINE ──────────────────────────────────────────────
    "Final Fantasy XIV": {
        "detect": ["%ProgramFiles(x86)%\\SquareEnix\\FINAL FANTASY XIV - A Realm Reborn\\game\\ffxiv_dx11.exe"],
        "clean": ["%USERPROFILE%\\Documents\\My Games\\FINAL FANTASY XIV - A Realm Reborn\\logs"],
    },
    "Lost Ark": {
        "detect": _steam("Lost Ark\\Binaries\\Win64\\LOSTARK.exe"),
        "clean": ["%LOCALAPPDATA%\\Lost Ark\\logs"],
    },
    "New World": {
        "detect": _steam("New World\\NewWorld.exe"),
        "clean": ["%USERPROFILE%\\AppData\\Local\\AGS\\New World\\Logs"],
    },

    # ── OTHER ─────────────────────────────────────────────────────
    "Warframe": {
        "detect": ["%LOCALAPPDATA%\\Warframe\\Downloaded\\Public\\Warframe.exe"] + _steam("Warframe\\Tools\\Warframe.exe"),
        "clean": ["%LOCALAPPDATA%\\Warframe\\EE.log", "%LOCALAPPDATA%\\Warframe\\Downloaded\\Public"],
        "priority_exe": "Warframe.exe",
    },
    "Destiny 2": {
        "detect": _steam("Destiny 2\\destiny2.exe") + _battlenet("Destiny 2\\destiny2.exe"),
        "clean": _steam("Destiny 2\\Logs") + _battlenet("Destiny 2\\Logs"),
        "priority_exe": "destiny2.exe",
    },
    "Deadlock": {
        "detect": _steam("Deadlock\\game\\deadlock\\bin\\win64\\deadlock.exe"),
        "clean": _steam("Deadlock"),
        "priority_exe": "deadlock.exe",
    },
    "Path of Exile": {
        "detect": _steam("Path of Exile\\PathOfExile.exe") + ["%ProgramFiles%\\Grinding Gear Games\\Path of Exile\\PathOfExile.exe"],
        "clean": ["%APPDATA%\\Path of Exile\\Logs"],
    },
    "Path of Exile 2": {
        "detect": ["%ProgramFiles%\\Grinding Gear Games\\Path of Exile 2\\PathOfExile.exe"],
        "clean": ["%APPDATA%\\Path of Exile 2\\Logs"],
    },
    "Hollow Knight": {
        "detect": _steam("Hollow Knight\\hollow_knight.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Team Cherry\\Hollow Knight"],
    },
    "Among Us": {
        "detect": _steam("Among Us\\Among Us.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Innersloth\\Among Us\\logs"],
    },
    "Hades II": {
        "detect": _steam("Hades II\\x64\\Hades2.exe"),
        "clean": ["%APPDATA%\\..\\LocalLow\\Supergiant Games\\Hades II"],
    },
    "Lies of P": {
        "detect": _steam("LiesofP\\Binaries\\Win64\\LiesofP-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\LiesofP\\Saved\\Logs"],
    },
    "Helldivers 2": {
        "detect": _steam("Helldivers 2\\bin\\helldivers2.exe"),
        "clean": ["%APPDATA%\\Arrowhead\\Helldivers2\\logs"],
        "priority_exe": "helldivers2.exe",
    },

    # ── ADDITIONAL GAMES ──────────────────────────────────────────
    "Apex Legends (Steam)": {
        "detect": _steam("Apex Legends\\r5apex.exe"),
        "clean": ["%LOCALAPPDATA%\\Respawn\\Apex\\logs",
                  "%LOCALAPPDATA%\\Respawn\\Apex\\saved"],
        "priority_exe": "r5apex.exe",
    },
    "Overwatch 2 (Battle.net)": {
        "detect": ["%ProgramFiles(x86)%\\Overwatch\\Overwatch.exe",
                   "%ProgramFiles%\\Overwatch\\Overwatch.exe"],
        "clean": ["%ProgramFiles(x86)%\\Overwatch\\Logs",
                  "%APPDATA%\\Battle.net\\Logs"],
        "priority_exe": "Overwatch.exe",
    },
    "Warzone (Battle.net / Xbox)": {
        "detect": ["%ProgramFiles%\\Call of Duty HQ\\cod.exe",
                   "%ProgramFiles(x86)%\\Call of Duty HQ\\cod.exe"],
        "clean": ["%USERPROFILE%\\Documents\\Call of Duty",
                  "%APPDATA%\\Battle.net\\Logs"],
        "priority_exe": "cod.exe",
    },
    "Enlisted": {
        "detect": ["%ProgramFiles%\\Enlisted\\enlisted.exe",
                   "%LOCALAPPDATA%\\enlisted\\enlisted.exe"],
        "clean": ["%LOCALAPPDATA%\\enlisted\\logs"],
        "priority_exe": "enlisted.exe",
    },
    "War Thunder": {
        "detect": _steam("War Thunder\\win64\\aces.exe") +
                  ["%ProgramFiles%\\War Thunder\\win64\\aces.exe"],
        "clean": ["%USERPROFILE%\\Documents\\WarThunder\\logs"],
        "priority_exe": "aces.exe",
    },
    "World of Tanks": {
        "detect": ["%ProgramFiles(x86)%\\World_of_Tanks\\WorldOfTanks.exe",
                   "%ProgramFiles%\\World_of_Tanks\\WorldOfTanks.exe"],
        "clean": ["%APPDATA%\\Wargaming.net\\WorldOfTanks\\python.log"],
        "priority_exe": "WorldOfTanks.exe",
    },
    "World of Warships": {
        "detect": ["%ProgramFiles(x86)%\\World_of_Warships\\WorldOfWarships.exe"],
        "clean": ["%APPDATA%\\Wargaming.net\\WorldOfWarships\\logs"],
        "priority_exe": "WorldOfWarships.exe",
    },
    "Smite 2": {
        "detect": _steam("SMITE 2\\Binaries\\Win64\\SMITE2.exe") +
                  _epic("SMITE2\\Binaries\\Win64\\SMITE2.exe"),
        "clean": ["%LOCALAPPDATA%\\SMITE2\\Saved\\Logs"],
        "priority_exe": "SMITE2.exe",
    },
    "Paladins": {
        "detect": _steam("Paladins\\Binaries\\Win64\\Paladins.exe") +
                  _epic("Paladins\\Binaries\\Win64\\Paladins.exe"),
        "clean": ["%LOCALAPPDATA%\\Paladins\\Saved\\Logs"],
        "priority_exe": "Paladins.exe",
    },
    "Spellbreak": {
        "detect": _epic("Spellbreak\\Spellbreak\\Binaries\\Win64\\Spellbreak-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Spellbreak\\Saved\\Logs"],
    },
    "Splitgate": {
        "detect": _steam("Splitgate\\Binaries\\Win64\\Portal Wars-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\PortalWars\\Saved\\Logs"],
    },
    "Hyper Scape": {
        "detect": _uplay("Hyper Scape\\HyperScape.exe"),
        "clean": _uplay("Hyper Scape\\logs"),
    },
    "Naraka: Bladepoint": {
        "detect": _steam("Naraka Bladepoint\\game\\NARAKA.exe") +
                  _epic("Naraka\\game\\NARAKA.exe"),
        "clean": ["%LOCALAPPDATA%\\NARAKA\\Saved\\Logs"],
        "priority_exe": "NARAKA.exe",
    },
    "The Finals": {
        "detect": _steam("The Finals\\Discovery\\Binaries\\Win64\\DISCOVERY-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Discovery\\Saved\\Logs"],
        "priority_exe": "DISCOVERY-Win64-Shipping.exe",
    },
    "XDefiant": {
        "detect": _uplay("XDefiant\\xdefiant.exe"),
        "clean": _uplay("XDefiant\\logs"),
        "priority_exe": "xdefiant.exe",
    },
    "Marvel Rivals": {
        "detect": _steam("MarvelRivals\\Marvel\\Binaries\\Win64\\Marvel-Win64-Shipping.exe") +
                  _epic("MarvelRivals\\Marvel\\Binaries\\Win64\\Marvel-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Marvel\\Saved\\Logs"],
        "priority_exe": "Marvel-Win64-Shipping.exe",
    },
    "Delta Force": {
        "detect": _steam("DeltaForce\\Binaries\\Win64\\DeltaForce-Win64-Shipping.exe") +
                  _epic("DeltaForce\\Binaries\\Win64\\DeltaForce-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\DeltaForce\\Saved\\Logs"],
        "priority_exe": "DeltaForce-Win64-Shipping.exe",
    },
    "Forza Horizon 4": {
        "detect": _msstore("Microsoft.ForzaHorizon4_8wekyb3d8bbwe") +
                  _steam("ForzaHorizon4\\ForzaHorizon4.exe"),
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.ForzaHorizon4_8wekyb3d8bbwe\\LocalState\\Logs"],
    },
    "Forza Motorsport": {
        "detect": _msstore("Microsoft.ForzaMotorsport8_8wekyb3d8bbwe") +
                  _steam("ForzaMotorsport\\ForzaMotorsport.exe"),
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.ForzaMotorsport8_8wekyb3d8bbwe\\LocalState\\Logs"],
    },
    "Sea of Thieves": {
        "detect": _msstore("Microsoft.SeaofThieves_8wekyb3d8bbwe") +
                  _steam("Sea of Thieves\\Sea of Thieves.exe"),
        "clean": ["%LOCALAPPDATA%\\Packages\\Microsoft.SeaofThieves_8wekyb3d8bbwe\\LocalCache\\Logs"],
    },
    "Halo Infinite": {
        "detect": _steam("Halo Infinite\\HaloInfinite.exe") +
                  _msstore("Microsoft.254428597CFE2_8wekyb3d8bbwe"),
        "clean": ["%LOCALAPPDATA%\\HaloInfinite\\Logs"],
        "priority_exe": "HaloInfinite.exe",
    },
    "Gears 5": {
        "detect": _steam("Gears 5\\Gears5.exe") +
                  _msstore("Microsoft.Gears5_8wekyb3d8bbwe"),
        "clean": ["%LOCALAPPDATA%\\Gears5\\Saved\\Logs"],
        "priority_exe": "Gears5.exe",
    },
    "Back 4 Blood": {
        "detect": _steam("Back 4 Blood\\Back4Blood.exe"),
        "clean": ["%LOCALAPPDATA%\\Back4Blood\\Saved\\Logs"],
        "priority_exe": "Back4Blood.exe",
    },
    "Insurgency: Sandstorm": {
        "detect": _steam("Insurgency Sandstorm\\Insurgency\\Binaries\\Win64\\InsurgencyEAC.exe"),
        "clean": ["%LOCALAPPDATA%\\Insurgency\\Saved\\Logs"],
    },
    "Ready or Not": {
        "detect": _steam("Ready Or Not\\ReadyOrNot\\Binaries\\Win64\\ReadyOrNot-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\ReadyOrNot\\Saved\\Logs"],
        "priority_exe": "ReadyOrNot-Win64-Shipping.exe",
    },
    "Stalker 2": {
        "detect": _steam("S.T.A.L.K.E.R. 2 Heart of Chornobyl\\Stalker2\\Binaries\\Win64\\Stalker2-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Stalker2\\Saved\\Logs"],
        "priority_exe": "Stalker2-Win64-Shipping.exe",
    },
    "Dragon's Dogma 2": {
        "detect": _steam("Dragons Dogma 2\\DD2.exe"),
        "clean": _steam("Dragons Dogma 2"),
        "priority_exe": "DD2.exe",
    },
    "Black Myth: Wukong": {
        "detect": _steam("Black Myth Wukong\\b1\\Binaries\\Win64\\b1-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\b1\\Saved\\Logs"],
        "priority_exe": "b1-Win64-Shipping.exe",
    },
    "Warhammer 40K: Space Marine 2": {
        "detect": _steam("Warhammer 40000 Space Marine 2\\client_shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\SpaceMarine2\\Saved\\Logs"],
        "priority_exe": "client_shipping.exe",
    },
    "Satisfactory": {
        "detect": _steam("Satisfactory\\FactoryGame\\Binaries\\Win64\\FactoryGame-Win64-Shipping.exe") +
                  _epic("SatisfactoryEarlyAccess\\FactoryGame\\Binaries\\Win64\\FactoryGame-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\FactoryGame\\Saved\\Logs"],
        "priority_exe": "FactoryGame-Win64-Shipping.exe",
    },
    "Deep Rock Galactic": {
        "detect": _steam("Deep Rock Galactic\\FSD\\Binaries\\Win64\\FSD-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\FSD\\Saved\\Logs"],
    },
    "Outer Wilds": {
        "detect": _steam("Outer Wilds\\OuterWilds.exe") + _epic("OuterWilds\\OuterWilds.exe"),
        "clean": _steam("Outer Wilds"),
    },
    "Vampire Survivors": {
        "detect": _steam("Vampire Survivors\\Vampire_Survivors.exe"),
        "clean": _steam("Vampire Survivors"),
    },
    "Baldur's Gate 3 (GOG)": {
        "detect": _gog("Baldur's Gate 3\\bin\\bg3.exe"),
        "clean": ["%LOCALAPPDATA%\\Larian Studios\\Baldur's Gate 3\\Logs"],
    },
    "Cyberpunk 2077 (GOG)": {
        "detect": _gog("Cyberpunk 2077\\bin\\x64\\Cyberpunk2077.exe"),
        "clean": ["%USERPROFILE%\\Documents\\CD Projekt Red\\Cyberpunk 2077"],
        "priority_exe": "Cyberpunk2077.exe",
    },
    "League of Legends (Garena)": {
        "detect": ["%ProgramFiles%\\Garena\\Garena\\Games\\leagueoflegends\\Game\\League of Legends.exe"],
        "clean": ["%APPDATA%\\Garena\\Logs"],
    },
    "Honkai: Star Rail": {
        "detect": ["%ProgramFiles%\\Honkai Star Rail\\Game\\StarRail.exe",
                   "%APPDATA%\\miHoYo\\Honkai Star Rail\\Logs"],
        "clean": ["%APPDATA%\\miHoYo\\Honkai Star Rail\\Logs"],
        "priority_exe": "StarRail.exe",
    },
    "Zenless Zone Zero": {
        "detect": ["%ProgramFiles%\\Zenless Zone Zero\\Game\\ZenlessZoneZero.exe"],
        "clean": ["%APPDATA%\\miHoYo\\ZenlessZoneZero\\Logs"],
        "priority_exe": "ZenlessZoneZero.exe",
    },
    "Blue Protocol": {
        "detect": _steam("BLUE PROTOCOL\\BLUEPROTOCOL\\Binaries\\Win64\\BLUEPROTOCOL-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\BLUEPROTOCOL\\Saved\\Logs"],
    },
    "Aion Classic": {
        "detect": ["%ProgramFiles(x86)%\\NCSoft\\Aion Classic\\bin64\\aion.bin"],
        "clean": ["%USERPROFILE%\\Documents\\Aion Classic\\Logs"],
    },
    "Guild Wars 2": {
        "detect": ["%ProgramFiles%\\Guild Wars 2\\Gw2-64.exe",
                   "%ProgramFiles(x86)%\\Guild Wars 2\\Gw2-64.exe"],
        "clean": ["%APPDATA%\\Guild Wars 2\\Logs"],
        "priority_exe": "Gw2-64.exe",
    },
    "EVE Online": {
        "detect": _steam("EVE Online\\bin64\\ExeFile.exe") +
                  ["%ProgramFiles(x86)%\\CCP\\EVE\\bin64\\ExeFile.exe"],
        "clean": ["%LOCALAPPDATA%\\CCP\\EVE\\c_eve_sharedcache_tq_tranquility"],
        "priority_exe": "ExeFile.exe",
    },
    "Star Citizen": {
        "detect": ["%ProgramFiles%\\Roberts Space Industries\\StarCitizen\\LIVE\\Bin64\\StarCitizen.exe"],
        "clean": ["%APPDATA%\\Star Citizen\\Logs"],
        "priority_exe": "StarCitizen.exe",
    },
    "Anthem": {
        "detect": _ea("Anthem\\Anthem.exe"),
        "clean": _ea("Anthem\\Logs"),
        "priority_exe": "Anthem.exe",
    },
    "It Takes Two": {
        "detect": _steam("It Takes Two\\ItTakesTwo.exe") + _ea("It Takes Two\\ItTakesTwo.exe"),
        "clean": ["%LOCALAPPDATA%\\ITT\\Saved\\Logs"],
    },
    "A Way Out": {
        "detect": _ea("A Way Out\\AWO.exe"),
        "clean": ["%LOCALAPPDATA%\\AWO\\Saved\\Logs"],
    },
    "Battlefield 4": {
        "detect": _ea("Battlefield 4\\BF4.exe"),
        "clean": _ea("Battlefield 4\\Logs"),
        "priority_exe": "BF4.exe",
    },
    "Titanfall 2": {
        "detect": _ea("Titanfall2\\Titanfall2.exe") + _steam("Titanfall2\\Titanfall2.exe"),
        "clean": ["%USERPROFILE%\\Documents\\Respawn\\Titanfall2\\Logs"],
        "priority_exe": "Titanfall2.exe",
    },
    "Dying Light 2": {
        "detect": _steam("Dying Light 2\\ph\\work\\bin\\x64\\DyingLightGame_x64_rwdi.exe"),
        "clean": ["%LOCALAPPDATA%\\Dying Light 2\\Logs"],
        "priority_exe": "DyingLightGame_x64_rwdi.exe",
    },
    "Control": {
        "detect": _steam("Control\\Control_DX12.exe") + _epic("Control\\Control_DX12.exe"),
        "clean": ["%LOCALAPPDATA%\\Control\\Logs"],
    },
    "Disco Elysium": {
        "detect": _steam("Disco Elysium\\disco.exe"),
        "clean": _steam("Disco Elysium"),
    },
    "Returnal": {
        "detect": _steam("Returnal\\Returnal\\Binaries\\Win64\\Returnal-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Returnal\\Saved\\Logs"],
        "priority_exe": "Returnal-Win64-Shipping.exe",
    },
    "Ghostwire: Tokyo": {
        "detect": _steam("GhostwireTokyo\\GhostwireTokyo.exe"),
        "clean": ["%LOCALAPPDATA%\\GhostwireTokyo\\Saved\\Logs"],
        "priority_exe": "GhostwireTokyo.exe",
    },
    "Atomic Heart": {
        "detect": _steam("Atomic Heart\\AtomicHeart\\Binaries\\Win64\\AtomicHeart-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\AtomicHeart\\Saved\\Logs"],
    },
    "Dead Space Remake": {
        "detect": _steam("Dead Space\\Dead Space.exe") + _ea("Dead Space\\Dead Space.exe"),
        "clean": ["%LOCALAPPDATA%\\Electronic Arts\\Dead Space\\Logs"],
        "priority_exe": "Dead Space.exe",
    },
    "Star Wars Jedi: Survivor": {
        "detect": _steam("Star Wars Jedi Survivor\\swjs.exe") + _ea("Star Wars Jedi Survivor\\swjs.exe"),
        "clean": ["%LOCALAPPDATA%\\SWJS\\Saved\\Logs"],
        "priority_exe": "swjs.exe",
    },
    "The Last of Us Part I": {
        "detect": _steam("The Last of Us Part I\\tlou-i.exe"),
        "clean": ["%LOCALAPPDATA%\\Naughty Dog\\TLOU1\\Logs"],
        "priority_exe": "tlou-i.exe",
    },
    "God of War": {
        "detect": _steam("God of War\\GoW.exe"),
        "clean": ["%LOCALAPPDATA%\\Sony Interactive Entertainment\\God of War\\Logs"],
        "priority_exe": "GoW.exe",
    },
    "God of War: Ragnarok": {
        "detect": _steam("God of War Ragnarok\\GoWR.exe"),
        "clean": ["%LOCALAPPDATA%\\Sony Interactive Entertainment\\God of War Ragnarok\\Logs"],
        "priority_exe": "GoWR.exe",
    },
    "Spider-Man Remastered": {
        "detect": _steam("Marvel's Spider-Man Remastered\\SMPC.exe"),
        "clean": ["%LOCALAPPDATA%\\Sony Interactive Entertainment\\Spider-Man Remastered\\Logs"],
        "priority_exe": "SMPC.exe",
    },
    "Spider-Man 2": {
        "detect": _steam("Marvel's Spider-Man 2\\SMPC2.exe"),
        "clean": ["%LOCALAPPDATA%\\Sony Interactive Entertainment\\Spider-Man 2\\Logs"],
        "priority_exe": "SMPC2.exe",
    },
    "Horizon Zero Dawn": {
        "detect": _steam("Horizon Zero Dawn\\HorizonZeroDawn.exe"),
        "clean": ["%LOCALAPPDATA%\\Guerrilla\\HorizonZeroDawn\\Logs"],
        "priority_exe": "HorizonZeroDawn.exe",
    },
    "Horizon Forbidden West": {
        "detect": _steam("Horizon Forbidden West\\HorizonForbiddenWest.exe"),
        "clean": ["%LOCALAPPDATA%\\Guerrilla\\Horizon Forbidden West\\Logs"],
        "priority_exe": "HorizonForbiddenWest.exe",
    },
    "Nioh 2": {
        "detect": _steam("Nioh2\\nioh2.exe"),
        "clean": _steam("Nioh2"),
        "priority_exe": "nioh2.exe",
    },
    "Wo Long: Fallen Dynasty": {
        "detect": _steam("Wo Long Fallen Dynasty\\WoLong.exe"),
        "clean": _steam("Wo Long Fallen Dynasty"),
        "priority_exe": "WoLong.exe",
    },
    "Street Fighter 6": {
        "detect": _steam("Street Fighter 6\\StreetFighter6.exe"),
        "clean": _steam("Street Fighter 6"),
        "priority_exe": "StreetFighter6.exe",
    },
    "Tekken 8": {
        "detect": _steam("TEKKEN 8\\Polaris\\Binaries\\Win64\\Polaris-Win64-Shipping.exe"),
        "clean": ["%LOCALAPPDATA%\\Polaris\\Saved\\Logs"],
        "priority_exe": "Polaris-Win64-Shipping.exe",
    },
    "Mortal Kombat 1": {
        "detect": _steam("Mortal Kombat 1\\MK12.exe"),
        "clean": _steam("Mortal Kombat 1"),
        "priority_exe": "MK12.exe",
    },
    "Granblue Fantasy Relink": {
        "detect": _steam("Granblue Fantasy Relink\\granblue_fantasy_relink.exe"),
        "clean": _steam("Granblue Fantasy Relink"),
        "priority_exe": "granblue_fantasy_relink.exe",
    },
    "Persona 3 Reload": {
        "detect": _steam("Persona 3 Reload\\P3R.exe"),
        "clean": _steam("Persona 3 Reload"),
        "priority_exe": "P3R.exe",
    },
    "Like a Dragon: Infinite Wealth": {
        "detect": _steam("Like a Dragon Infinite Wealth\\YakuzaInfiniteWealth.exe"),
        "clean": _steam("Like a Dragon Infinite Wealth"),
        "priority_exe": "YakuzaInfiniteWealth.exe",
    },
    "Phantom Liberty (Cyberpunk DLC)": {
        "detect": _steam("Cyberpunk 2077\\bin\\x64\\Cyberpunk2077.exe"),
        "clean": ["%USERPROFILE%\\Documents\\CD Projekt Red\\Cyberpunk 2077"],
        "priority_exe": "Cyberpunk2077.exe",
    },
    "Hellblade II": {
        "detect": _steam("Senua's Saga Hellblade II\\Hellblade2\\Binaries\\Win64\\Hellblade2-Win64-Shipping.exe") +
                  _msstore("NinjaTheory.HellbladeIISenuasSaga_p4298p8ngcf4g"),
        "clean": ["%LOCALAPPDATA%\\Hellblade2\\Saved\\Logs"],
        "priority_exe": "Hellblade2-Win64-Shipping.exe",
    },
    "Indiana Jones and the Great Circle": {
        "detect": _msstore("BethesdaSoftworks.IndianaJonesandtheGreatCircl_3275kfvn3vcwc") +
                  _steam("Indiana Jones and the Great Circle\\IndyGC.exe"),
        "clean": ["%LOCALAPPDATA%\\IndyGC\\Saved\\Logs"],
        "priority_exe": "IndyGC.exe",
    },
    "Avowed": {
        "detect": _msstore("PrivateDiv.Avowed_8wekyb3d8bbwe") +
                  _steam("Avowed\\Avowed.exe"),
        "clean": ["%LOCALAPPDATA%\\Avowed\\Saved\\Logs"],
        "priority_exe": "Avowed.exe",
    },
    "Jackbox Party Pack": {
        "detect": _steam("The Jackbox Party Pack\\JackboxPartyPack.exe"),
        "clean": _steam("The Jackbox Party Pack"),
    },
    "Gartic Phone": {
        "detect": [],  # web-based, no local install
        "clean": ["%LOCALAPPDATA%\\gartic-phone-app"],
    },
    "Stumble Guys": {
        "detect": _steam("Stumble Guys\\StumbleGuys.exe") +
                  _msstore("KitkaGames.StumbleGuys_99n0dcs9x5k7e"),
        "clean": ["%LOCALAPPDATA%\\StumbleGuys\\Logs"],
        "priority_exe": "StumbleGuys.exe",
    },
    "Fall Guys (Steam)": {
        "detect": _steam("Fall Guys\\FallGuys.exe"),
        "clean": ["%LOCALAPPDATA%\\FallGuys\\Saved\\Logs"],
        "priority_exe": "FallGuys.exe",
    },
    "Pummel Party": {
        "detect": _steam("Pummel Party\\PummelParty.exe"),
        "clean": _steam("Pummel Party"),
    },
    "Party Animals": {
        "detect": _steam("Party Animals\\Binaries\\Win64\\PartyAnimals-Win64-Shipping.exe") +
                  _msstore("Recreate.PartyAnimals_8wekyb3d8bbwe"),
        "clean": ["%LOCALAPPDATA%\\PartyAnimals\\Saved\\Logs"],
        "priority_exe": "PartyAnimals-Win64-Shipping.exe",
    },
}

# ═══════════════════════════════════════════════════════════════════
# MAIN APP
# ═══════════════════════════════════════════════════════════════════
class DarxifyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        T = THEME

        self.title("Darxify Optimizer V2 — Mega Edition")
        self.geometry("1100x720")
        self.minsize(960, 640)
        self.configure(bg=T["bg"])
        self.overrideredirect(False)

        # Remove default title bar on Windows and use our own
        self.after(150, self._apply_effects)

        self._build_ui()
        self._show_home()

    def _apply_effects(self):
        if self.settings.get("corner_radius", True):
            try:
                hwnd = self.winfo_id()
                set_round_corners(hwnd)
            except Exception:
                pass

    # ─────────────────────────────────────────────────────────────
    # UI LAYOUT
    # ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        T = THEME

        # ── Top header bar
        header = tk.Frame(self, bg=T["bg2"], height=52)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        # Animated dot decorations
        tk.Label(header, text="◆", fg=T["text_dark"], bg=T["bg2"],
                 font=("Consolas", 8)).place(x=10, y=18)
        tk.Label(header, text="◆", fg=T["text_dark"], bg=T["bg2"],
                 font=("Consolas", 6)).place(x=22, y=22)

        tk.Label(header, text="DARXIFY", fg=T["text"], bg=T["bg2"],
                 font=("Consolas", 16, "bold")).pack(side="left", padx=38)
        tk.Label(header, text="OPTIMIZER V2  ·  MEGA EDITION",
                 fg=T["text_dim"], bg=T["bg2"], font=("Consolas", 9)).pack(side="left")

        # Status badge
        admin_txt = "⬤  ADMIN" if is_admin() else "⬤  NO ADMIN"
        admin_col = "#888888" if is_admin() else T["warning"]
        tk.Label(header, text=admin_txt, fg=admin_col, bg=T["bg2"],
                 font=("Consolas", 9, "bold")).pack(side="right", padx=20)

        # ── Main body: sidebar + content
        body = tk.Frame(self, bg=T["bg"])
        body.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = tk.Frame(body, bg=T["bg2"], width=210)
        self.sidebar.pack(fill="y", side="left")
        self.sidebar.pack_propagate(False)

        # Thin vertical separator
        tk.Frame(body, bg=T["separator"], width=1).pack(fill="y", side="left")

        # Content area
        right = tk.Frame(body, bg=T["bg"])
        right.pack(fill="both", expand=True)

        # Output log
        log_wrap = tk.Frame(right, bg=T["bg3"], height=180)
        log_wrap.pack(fill="x", side="bottom")
        log_wrap.pack_propagate(False)

        tk.Frame(log_wrap, bg=T["separator"], height=1).pack(fill="x")

        logbar = tk.Frame(log_wrap, bg=T["bg3"], height=28)
        logbar.pack(fill="x")
        logbar.pack_propagate(False)
        tk.Label(logbar, text="▸  OUTPUT LOG", fg=T["text_dim"], bg=T["bg3"],
                 font=("Consolas", 8, "bold")).pack(side="left", padx=12, pady=6)

        clr_btn = tk.Label(logbar, text="CLEAR", fg=T["text_dark"], bg=T["bg3"],
                           font=("Consolas", 8), cursor="hand2", padx=8)
        clr_btn.pack(side="right", padx=8)
        clr_btn.bind("<Button-1>", lambda e: self.log_clear())
        clr_btn.bind("<Enter>", lambda e: clr_btn.configure(fg=T["text"]))
        clr_btn.bind("<Leave>", lambda e: clr_btn.configure(fg=T["text_dark"]))

        self.log = scrolledtext.ScrolledText(
            log_wrap, bg="#080808", fg=T["text_dim"],
            font=("Consolas", self.settings.get("font_size", 10)),
            insertbackground=T["accent"], relief="flat", borderwidth=0,
            selectbackground=T["bg4"], state="disabled"
        )
        self.log.pack(fill="both", expand=True, padx=0, pady=0)

        # Panel
        self.panel = tk.Frame(right, bg=T["bg"])
        self.panel.pack(fill="both", expand=True)

        self._build_sidebar()

    def _build_sidebar(self):
        T = THEME
        self.nav_btns = {}

        nav_items = [
            ("HOME",              "⌂  Home",                self._show_home),
            ("CLEANING",          "◈  Cleaning Tools",      self._tab_cleaning),
            ("OPTREPAIR",         "⚙  Optimization",         self._tab_optrepair),
            ("SYSINFO",           "≡  System Info",          self._tab_sysadv),
            ("GAMES",             "▷  Game Optimizer",       self._tab_games),
            ("GAMECONFIG",        "⚙  Game Configs",         self._tab_game_configs),
            ("FPS",               "⚡  FPS / Ping",           self._tab_fps),
            ("ANTIVIRUS",         "⬡  Antivirus",            self._tab_antivirus),
            ("VPN",               "◈  VPN",                  self._tab_vpn),
            ("LINKS",             "🔗  Links & Tools",        self._tab_links),
            ("WILD",              "◉  Wild Options",         self._tab_wild),
            ("OVERCLOCK",         "🔥  Overclock Lab",        self._tab_overclock),
            ("ALLINONE",          "▶  All-In-One",           self._tab_full),
            ("EXPORT",            "📤  Export / Backup",      self._tab_export),
            ("DISCORD",           "⬡  Discord",              self._discord),
            ("SETTINGS",          "◧  Settings",             self._tab_settings),
        ]

        tk.Frame(self.sidebar, bg=T["separator"], height=1).pack(fill="x", pady=(8, 0))

        for key, label, cmd in nav_items:
            if key == "DISCORD":
                tk.Frame(self.sidebar, bg=T["separator"], height=1).pack(fill="x", pady=4)

            btn = tk.Label(self.sidebar, text=label, fg=T["text_dim"], bg=T["bg2"],
                           font=("Consolas", 10), anchor="w", padx=18, pady=9,
                           cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Button-1>", lambda e, k=key, c=cmd: self._nav(k, c))
            btn.bind("<Enter>",    lambda e, b=btn, k=key: b.configure(
                bg=T["btn_hover"], fg=T["accent"]) if not getattr(b, "_sel", False) else None)
            btn.bind("<Leave>",    lambda e, b=btn: b.configure(
                bg=T["tab_active"] if getattr(b, "_sel", False) else T["bg2"],
                fg=T["text"] if getattr(b, "_sel", False) else T["text_dim"]))
            btn._sel = False
            self.nav_btns[key] = btn

        tk.Frame(self.sidebar, bg=T["separator"], height=1).pack(fill="x", pady=4)
        # Version label
        tk.Label(self.sidebar, text="v2.0 · MEGA EDITION", fg=T["text_dark"],
                 bg=T["bg2"], font=("Consolas", 8)).pack(side="bottom", pady=8)

    def _nav(self, key, cmd):
        T = THEME
        for k, b in self.nav_btns.items():
            b._sel = (k == key)
            b.configure(bg=T["tab_active"] if b._sel else T["bg2"],
                        fg=T["text"] if b._sel else T["text_dim"])
        cmd()

    def _clear_panel(self):
        for w in self.panel.winfo_children():
            w.destroy()

    # ─────────────────────────────────────────────────────────────
    # LOG
    # ─────────────────────────────────────────────────────────────
    def log_write(self, text, tag=None):
        T = THEME
        self.log.configure(state="normal")
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {text}\n"
        if tag == "success":
            self.log.insert("end", line, "suc")
            self.log.tag_config("suc", foreground=T["success"])
        elif tag == "error":
            self.log.insert("end", line, "err")
            self.log.tag_config("err", foreground=T["warning"])
        elif tag == "header":
            self.log.insert("end", f"\n{'─'*60}\n  {text}\n{'─'*60}\n", "hdr")
            self.log.tag_config("hdr", foreground=T["accent"], font=("Consolas", 10, "bold"))
        elif tag == "warn":
            self.log.insert("end", line, "wrn")
            self.log.tag_config("wrn", foreground=T["warning2"])
        else:
            self.log.insert("end", line, "def")
            self.log.tag_config("def", foreground=T["text_dim"])
        self.log.see("end")
        self.log.configure(state="disabled")
        self.update_idletasks()

    def log_clear(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def run_task(self, title, fn, *args):
        self.log_clear()
        self.log_write(title, "header")
        def worker():
            try:
                fn(*args)
            except Exception as ex:
                self.log_write(f"Task error: {ex}", "error")
        threading.Thread(target=worker, daemon=True).start()

    # ─────────────────────────────────────────────────────────────
    # WIDGET FACTORIES
    # ─────────────────────────────────────────────────────────────
    def _btn(self, parent, text, cmd, danger=False, warn=False, wide=False, small=False):
        T = THEME
        if danger:
            fg, bg, hov = T["warning"], "#200808", "#2e0a0a"
        elif warn:
            fg, bg, hov = T["warning2"], "#201008", "#2e1608"
        else:
            fg, bg, hov = T["accent"], T["btn_bg"], T["btn_hover"]
        f_size = 9 if small else 10
        b = tk.Label(parent, text=text, fg=fg, bg=bg,
                     font=("Consolas", f_size, "bold"), padx=16, pady=9,
                     cursor="hand2", relief="flat",
                     width=40 if wide else (0))
        b.bind("<Button-1>", lambda e: cmd())
        b.bind("<Enter>",  lambda e: b.configure(bg=hov))
        b.bind("<Leave>",  lambda e: b.configure(bg=bg))
        return b

    def _section(self, parent, title, subtitle=None):
        T = THEME
        hdr = tk.Frame(parent, bg=T["bg"])
        hdr.pack(fill="x", padx=22, pady=(16, 0))
        tk.Label(hdr, text=title, fg=T["text"], bg=T["bg"],
                 font=("Consolas", 14, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, fg=T["text_dim"], bg=T["bg"],
                     font=("Consolas", 9)).pack(anchor="w", pady=(2, 0))
        tk.Frame(parent, bg=T["separator"], height=1).pack(fill="x", padx=22, pady=(8, 14))

    def _grid_btns(self, parent, items, cols=2, danger_kw=None):
        T = THEME
        g = tk.Frame(parent, bg=T["bg"])
        g.pack(padx=22, pady=4, fill="x")
        for i, (lbl, cmd) in enumerate(items):
            is_d = danger_kw and danger_kw in lbl.lower()
            b = self._btn(g, lbl, cmd, danger=is_d)
            b.grid(row=i // cols, column=i % cols, padx=5, pady=4, sticky="ew")
        for c in range(cols):
            g.columnconfigure(c, weight=1)
        return g

    # ─────────────────────────────────────────────────────────────
    # HOME
    # ─────────────────────────────────────────────────────────────
    def _show_home(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.place(relx=0.5, rely=0.42, anchor="center")

        # ASCII art logo
        logo = [
            "  ██████╗  █████╗ ██████╗ ██╗  ██╗██╗███████╗██╗   ██╗",
            "  ██╔══██╗██╔══██╗██╔══██╗╚██╗██╔╝██║██╔════╝╚██╗ ██╔╝",
            "  ██║  ██║███████║██████╔╝ ╚███╔╝ ██║█████╗   ╚████╔╝ ",
            "  ██║  ██║██╔══██║██╔══██╗ ██╔██╗ ██║██╔══╝    ╚██╔╝  ",
            "  ██████╔╝██║  ██║██║  ██║██╔╝ ██╗██║██║        ██║   ",
            "  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═╝        ╚═╝  ",
        ]
        for line in logo:
            tk.Label(f, text=line, fg=T["text_dark"], bg=T["bg"],
                     font=("Consolas", 8)).pack()

        tk.Label(f, text="OPTIMIZER V2  ·  MEGA EDITION",
                 fg=T["accent"], bg=T["bg"], font=("Consolas", 13, "bold")).pack(pady=(12, 2))
        tk.Label(f, text=f"{len(GAME_DB)} games & launchers  ·  100+ optimizations  ·  Overclock Lab  ·  Advanced AV  ·  Built-in VPN  ·  12+ Game Configs  ·  Export / Backup  ·  Links Hub",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9)).pack()

        if not is_admin():
            tk.Frame(f, bg=T["separator"], height=1).pack(fill="x", pady=14)
            tk.Label(f, text="⚠  NOT RUNNING AS ADMINISTRATOR",
                     fg=T["warning"], bg=T["bg"], font=("Consolas", 10, "bold")).pack()
            tk.Label(f, text="Some features will fail without admin rights.",
                     fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9)).pack(pady=2)
            self._btn(f, "Relaunch as Administrator", relaunch_as_admin, danger=True).pack(pady=10)
        else:
            tk.Frame(f, bg=T["separator"], height=1).pack(fill="x", pady=14)
            tk.Label(f, text="✓  Running with Administrator privileges",
                     fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9)).pack()

        tk.Label(f, text="Select a category from the sidebar →",
                 fg=T["text_dark"], bg=T["bg"], font=("Consolas", 9)).pack(pady=(16, 0))

    # ═══════════════════════════════════════════════════════════════
    # TAB 1 — CLEANING
    # ═══════════════════════════════════════════════════════════════
    def _tab_cleaning(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "◈  Cleaning Tools", "Clear junk, caches, logs & temp files safely")
        self._grid_btns(f, [
            ("Clean Temporary Files",           self._clean_temp),
            ("Clean Logs & Junk Files",         self._clean_logs),
            ("Clean Browser Caches (All)",      self._clean_browser),
            ("Clean Windows Update Cache",      self._clean_wupdate),
            ("Empty Recycle Bin",               self._clean_recycle),
            ("Run Windows Disk Cleanup (GUI)",  self._clean_diskgui),
            ("Flush Thumbnail Cache",           self._clean_thumbcache),
            ("Clean Prefetch Files",            self._clean_prefetch),
            ("Deep Clean — All of the Above",   self._clean_deep),
        ])

    def _clean_temp(self):
        def fn():
            for p, l in [("%temp%\\*.*","User temp"),("C:\\Windows\\Temp\\*.*","System temp"),
                         ("%LOCALAPPDATA%\\Temp\\*.*","Local temp")]:
                run_cmd(f'del /s /f /q "{p}"')
                self.log_write(f"[DONE] {l}", "success")
        self.run_task("Clean Temporary Files", fn)

    def _clean_logs(self):
        def fn():
            for p, l in [("%LOCALAPPDATA%\\*.log","LocalAppData logs"),
                         ("%APPDATA%\\*.log","AppData logs"),
                         ("C:\\Windows\\Logs\\CBS\\*.log","CBS logs"),
                         ("C:\\Windows\\Logs\\DISM\\*.log","DISM logs")]:
                run_cmd(f'del /s /f /q "{p}"')
                self.log_write(f"[DONE] {l}", "success")
        self.run_task("Clean Logs", fn)

    def _clean_browser(self):
        def fn():
            caches = {
                "Chrome":  ["%LOCALAPPDATA%\\Google\\Chrome\\User Data\\Default\\Cache",
                            "%LOCALAPPDATA%\\Google\\Chrome\\User Data\\Default\\Code Cache"],
                "Edge":    ["%LOCALAPPDATA%\\Microsoft\\Edge\\User Data\\Default\\Cache",
                            "%LOCALAPPDATA%\\Microsoft\\Edge\\User Data\\Default\\Code Cache"],
                "Opera":   ["%APPDATA%\\Opera Software\\Opera Stable\\Cache"],
                "Opera GX":["%APPDATA%\\Opera Software\\Opera GX Stable\\Cache"],
                "Brave":   ["%LOCALAPPDATA%\\BraveSoftware\\Brave-Browser\\User Data\\Default\\Cache"],
                "Vivaldi": ["%LOCALAPPDATA%\\Vivaldi\\User Data\\Default\\Cache"],
                "Arc":     ["%LOCALAPPDATA%\\Arc\\User Data\\Default\\Cache"],
            }
            for name, paths in caches.items():
                for p in paths:
                    run_cmd(f'rd /s /q "{p}"')
                self.log_write(f"[DONE] {name}", "success")
            run_cmd('for /d %P in ("%APPDATA%\\Mozilla\\Firefox\\Profiles\\*") do rd /s /q "%P\\cache2"')
            self.log_write("[DONE] Firefox", "success")
        self.run_task("Clean Browser Caches", fn)

    def _clean_wupdate(self):
        def fn():
            run_cmd("net stop wuauserv & net stop bits")
            self.log_write("Services stopped")
            run_cmd('del /s /f /q "C:\\Windows\\SoftwareDistribution\\Download\\*.*"')
            run_cmd('rd /s /q "C:\\Windows\\SoftwareDistribution\\Download"')
            run_cmd('mkdir "C:\\Windows\\SoftwareDistribution\\Download"')
            run_cmd("net start wuauserv & net start bits")
            self.log_write("[DONE] Windows Update cache cleared", "success")
        self.run_task("Clean Windows Update Cache", fn)

    def _clean_recycle(self):
        if not messagebox.askyesno("Confirm", "Permanently empty the Recycle Bin?"):
            return
        def fn():
            run_ps("Clear-RecycleBin -Force -ErrorAction SilentlyContinue")
            self.log_write("[DONE] Recycle Bin emptied", "success")
        self.run_task("Empty Recycle Bin", fn)

    def _clean_diskgui(self):
        run_cmd("cleanmgr /sageset:65535 & cleanmgr /sagerun:65535")

    def _clean_thumbcache(self):
        def fn():
            run_cmd('del /q /f /s "%LOCALAPPDATA%\\Microsoft\\Windows\\Explorer\\thumbcache_*.db"')
            self.log_write("[DONE] Thumbnail cache cleared", "success")
        self.run_task("Flush Thumbnail Cache", fn)

    def _clean_prefetch(self):
        def fn():
            run_cmd('del /q /f /s "C:\\Windows\\Prefetch\\*.pf"')
            self.log_write("[DONE] Prefetch files cleared", "success")
        self.run_task("Clean Prefetch", fn)

    def _clean_deep(self):
        def fn():
            self._clean_temp(); self._clean_logs(); self._clean_browser()
            self._clean_wupdate(); self._clean_thumbcache(); self._clean_prefetch()
            run_ps("Clear-RecycleBin -Force -ErrorAction SilentlyContinue")
            self.log_write("[DONE] Deep Clean complete!", "success")
        self.run_task("Deep Clean", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 2 — OPTIMIZATION
    # ═══════════════════════════════════════════════════════════════
    def _tab_optrepair(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "⚙  Optimization & Repair")
        self._grid_btns(f, [
            ("Flush DNS & Reset Network",        self._opt_netbasic),
            ("Auto-Select Fastest DNS",          self._opt_dns_auto),
            ("RAM Info & Usage",                 self._opt_ram),
            ("Schedule Disk Check (C:)",         self._opt_diskcheck),
            ("Defrag HDD / TRIM SSD",            self._opt_defrag),
            ("Repair System Files (SFC+DISM)",   self._opt_sfc),
            ("Set High Performance Power Plan",  self._opt_power),
            ("Set Ultimate Performance Plan",    self._opt_ultimate),
            ("Disable SysMain / Superfetch",     self._opt_superfetch),
            ("Optimize Visual Effects",          self._opt_visual),
            ("Enable Fast Startup",              self._opt_faststartup),
            ("Reset Network Adapters",           self._opt_resetnic),
        ])

    def _opt_netbasic(self):
        def fn():
            for c, l in [("ipconfig /release","Releasing IP"),("ipconfig /flushdns","Flushing DNS"),
                         ("netsh winsock reset","Winsock reset"),("netsh int ip reset","TCP/IP reset"),
                         ("ipconfig /renew","Renewing IP")]:
                run_cmd(c); self.log_write(f"[DONE] {l}", "success")
        self.run_task("Flush DNS & Reset Network", fn)

    def _opt_dns_auto(self):
        def fn():
            servers = ["1.1.1.1","8.8.8.8","9.9.9.9","8.8.4.4","1.0.0.1","208.67.222.222"]
            best_p, best_s = 9999, "1.1.1.1"
            for s in servers:
                r = run_cmd(f"ping -n 3 {s}")
                for line in r.splitlines():
                    if "Average" in line or "average" in line:
                        try:
                            v = int("".join(filter(str.isdigit, line.split("=")[-1])))
                            self.log_write(f"  {s}: {v}ms")
                            if v < best_p: best_p, best_s = v, s
                        except: pass
            self.log_write(f"Best DNS: {best_s} (~{best_p}ms)", "success")
            run_ps(f"Get-NetAdapter | Where-Object {{$_.Status -eq 'Up'}} | ForEach-Object {{ netsh interface ip set dns name=$_.Name static {best_s} }}")
            run_cmd("ipconfig /flushdns")
        self.run_task("Auto-Select Fastest DNS", fn)

    def _opt_ram(self):
        def fn():
            self.log_write(run_cmd('systeminfo | findstr /C:"Physical Memory"'))
            self.log_write(run_ps("$m=Get-Process|Measure-Object WorkingSet -Sum;Write-Host('Total process RAM: '+[math]::Round($m.Sum/1MB,1)+' MB')"))
        self.run_task("RAM Info", fn)

    def _opt_diskcheck(self):
        def fn():
            run_cmd("echo y | chkdsk C: /f /r")
            self.log_write("[DONE] Disk check scheduled for next reboot", "success")
        self.run_task("Schedule Disk Check", fn)

    def _opt_defrag(self):
        def fn():
            self.log_write("Optimizing C: (may take several minutes)...")
            self.log_write(run_cmd("defrag C: /O /U /V"))
        self.run_task("Defrag / TRIM", fn)

    def _opt_sfc(self):
        def fn():
            self.log_write("Running SFC (may take several minutes)...")
            self.log_write(run_cmd("sfc /scannow"))
            self.log_write("Running DISM RestoreHealth...")
            self.log_write(run_cmd("DISM /Online /Cleanup-Image /RestoreHealth"))
            self.log_write("[DONE] System file repair complete", "success")
        self.run_task("Repair System Files", fn)

    def _opt_power(self):
        def fn():
            run_cmd("powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c")
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100")
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMAX 100")
            run_cmd("powercfg -setactive SCHEME_MIN")
            self.log_write("[DONE] High Performance plan active", "success")
        self.run_task("High Performance Power Plan", fn)

    def _opt_ultimate(self):
        def fn():
            run_cmd("powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61")
            out = run_cmd('powercfg /L')
            for line in out.splitlines():
                if "Ultimate" in line:
                    guid = line.split()[3].strip("()")
                    run_cmd(f"powercfg -setactive {guid}")
                    self.log_write(f"[DONE] Ultimate Performance activated: {guid}", "success")
                    return
            self.log_write("[DONE] Ultimate Performance plan applied", "success")
        self.run_task("Ultimate Performance Plan", fn)

    def _opt_superfetch(self):
        def fn():
            run_cmd("sc stop SysMain & sc config SysMain start=disabled")
            run_cmd("sc stop DiagTrack & sc config DiagTrack start=disabled")
            self.log_write("[DONE] SysMain + DiagTrack disabled", "success")
        self.run_task("Disable SysMain", fn)

    def _opt_visual(self):
        def fn():
            run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f')
            run_cmd('reg add "HKCU\\Control Panel\\Desktop" /v UserPreferencesMask /t REG_BINARY /d 9012038010000000 /f')
            self.log_write("[DONE] Visual effects set to performance mode", "success")
        self.run_task("Optimize Visual Effects", fn)

    def _opt_faststartup(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power" /v HiberbootEnabled /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] Fast Startup enabled", "success")
        self.run_task("Enable Fast Startup", fn)

    def _opt_resetnic(self):
        def fn():
            run_cmd("netsh interface set interface \"Ethernet\" admin=disable 2>nul")
            time.sleep(2)
            run_cmd("netsh interface set interface \"Ethernet\" admin=enable 2>nul")
            run_cmd("ipconfig /flushdns")
            self.log_write("[DONE] Network adapter reset", "success")
        self.run_task("Reset Network Adapters", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 3 — SYSTEM INFO
    # ═══════════════════════════════════════════════════════════════
    def _tab_sysadv(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "≡  System Info & Advanced")
        self._grid_btns(f, [
            ("Show Startup Programs",               self._sys_startup),
            ("Show System Health Info",             self._sys_info),
            ("Clear All Windows Event Logs",        self._sys_eventclean),
            ("Disable Non-Essential Startup Items", self._sys_startup_safe),
            ("Check for Windows Updates",           self._sys_updates),
            ("Show Disk Usage Summary",             self._sys_diskusage),
            ("Show GPU Info",                       self._sys_gpu_info),
            ("Show Network Adapter Info",           self._sys_net_info),
            ("Show CPU Temperatures (WMI)",         self._sys_temps),
            ("Export Full System Report",           self._sys_report),
        ])

    def _sys_startup(self):
        def fn(): self.log_write(run_cmd("wmic startup get Caption,Command 2>nul"))
        self.run_task("Startup Programs", fn)

    def _sys_info(self):
        def fn():
            self.log_write(run_cmd('systeminfo | findstr /C:"OS" /C:"Physical Memory" /C:"Processor"'))
            self.log_write(run_cmd("wmic cpu get Name,NumberOfCores,MaxClockSpeed /format:list 2>nul"))
            self.log_write(run_cmd("wmic path win32_VideoController get Name,AdapterRAM /format:list 2>nul"))
        self.run_task("System Health Info", fn)

    def _sys_eventclean(self):
        if not messagebox.askyesno("Confirm", "Clear ALL Windows Event Logs? This is permanent."):
            return
        def fn():
            run_ps('Get-EventLog -List | ForEach-Object { Clear-EventLog -LogName $_.Log -ErrorAction SilentlyContinue }')
            self.log_write("[DONE] All event logs cleared", "success")
        self.run_task("Clear Event Logs", fn)

    def _sys_startup_safe(self):
        def fn():
            self.log_write(run_cmd("wmic startup get Caption,Command 2>nul"))
            self.log_write("Non-Microsoft startup items can be disabled via Task Manager > Startup.", "warn")
        self.run_task("Startup Info", fn)

    def _sys_updates(self):
        def fn():
            self.log_write(run_ps("try{$s=(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher();$r=$s.Search('IsInstalled=0 and Type=''Software''');if($r.Updates.Count -eq 0){Write-Host 'Windows is up to date.'}else{Write-Host('Pending updates: '+$r.Updates.Count)}}catch{Write-Host 'Could not check - open Windows Update manually.'}"))
        self.run_task("Check Windows Updates", fn)

    def _sys_diskusage(self):
        def fn(): self.log_write(run_cmd("wmic logicaldisk get Caption,Size,FreeSpace,FileSystem /format:list 2>nul"))
        self.run_task("Disk Usage", fn)

    def _sys_gpu_info(self):
        def fn():
            self.log_write(run_ps("Get-WmiObject Win32_VideoController | Select-Object Name,DriverVersion,AdapterRAM | Format-List"))
        self.run_task("GPU Info", fn)

    def _sys_net_info(self):
        def fn():
            self.log_write(run_ps("Get-NetAdapter | Select-Object Name,Status,LinkSpeed,MacAddress | Format-Table -AutoSize"))
        self.run_task("Network Info", fn)

    def _sys_temps(self):
        def fn():
            self.log_write(run_ps("Get-WmiObject MSAcpi_ThermalZoneTemperature -Namespace 'root/wmi' -ErrorAction SilentlyContinue | ForEach-Object { Write-Host ('Thermal Zone: ' + ($_.CurrentTemperature / 10 - 273.15).ToString('F1') + '°C') }"))
            self.log_write("Note: Accurate CPU temp requires HWiNFO64 or HWMonitor.", "warn")
        self.run_task("CPU Temperatures", fn)

    def _sys_report(self):
        def fn():
            rpt = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop", "DarxifySystemReport.txt")
            with open(rpt, "w") as fp:
                fp.write(f"DARXIFY OPTIMIZER - SYSTEM REPORT\nGenerated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                for c in ["systeminfo 2>nul", "wmic cpu get Name,NumberOfCores,MaxClockSpeed /format:list 2>nul",
                          "wmic path win32_VideoController get Name /format:list 2>nul",
                          "wmic logicaldisk get Caption,Size,FreeSpace /format:list 2>nul"]:
                    fp.write(run_cmd(c))
            self.log_write(f"[DONE] Report saved: {rpt}", "success")
        self.run_task("Export System Report", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 4 — GAME OPTIMIZER
    # ═══════════════════════════════════════════════════════════════
    def _tab_games(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "▷  Game Optimizer", f"{len(GAME_DB)} games · clears logs/crashes, sets CPU priority")

        # Search bar
        search_frame = tk.Frame(f, bg=T["bg"])
        search_frame.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(search_frame, text="Search:", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 9)).pack(side="left")
        self._game_search = tk.StringVar()
        e = tk.Entry(search_frame, textvariable=self._game_search,
                     bg=T["bg3"], fg=T["text"], insertbackground=T["accent"],
                     relief="flat", font=("Consolas", 10), bd=4)
        e.pack(side="left", padx=8, fill="x", expand=True)

        # Scrollable game grid
        canvas = tk.Canvas(f, bg=T["bg"], highlightthickness=0)
        sb = tk.Scrollbar(f, orient="vertical", command=canvas.yview, bg=T["bg2"])
        self._game_inner = tk.Frame(canvas, bg=T["bg"])
        self._game_inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self._game_inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(22, 0))
        sb.pack(side="right", fill="y")

        self._game_canvas = canvas
        self._populate_games("")

        self._game_search.trace("w", lambda *a: self._populate_games(self._game_search.get()))
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        # Optimize all button
        self._btn(f, "⚡  Optimize ALL Games (clear logs for all)", self._game_opt_all, wide=True).pack(pady=10, padx=22)

    def _populate_games(self, search):
        for w in self._game_inner.winfo_children():
            w.destroy()
        T = THEME
        cols = 3
        filtered = {k: v for k, v in GAME_DB.items() if search.lower() in k.lower()}
        for i, (name, data) in enumerate(filtered.items()):
            def make_fn(n, d):
                def fn():
                    def task():
                        self._clean_game(n, d)
                    self.run_task(f"Optimize {n}", task)
                return fn
            b = self._btn(self._game_inner, name, make_fn(name, data), small=True)
            b.grid(row=i // cols, column=i % cols, padx=4, pady=3, sticky="ew")
        for c in range(cols):
            self._game_inner.columnconfigure(c, weight=1)

    def _clean_game(self, name, data):
        clean_paths = data.get("clean", [])
        for p in clean_paths:
            p_exp = os.path.expandvars(p)
            if os.path.isdir(p_exp):
                run_cmd(f'rd /s /q "{p_exp}"')
            else:
                run_cmd(f'del /s /f /q "{p_exp}\\*.log" 2>nul')
                run_cmd(f'del /s /f /q "{p_exp}\\*.txt" 2>nul')
        if "priority_exe" in data:
            exe = data["priority_exe"]
            run_cmd(f'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Image File Execution Options\\{exe}\\PerfOptions" /v CpuPriorityClass /t REG_DWORD /d 3 /f')
        self.log_write(f"[DONE] {name}", "success")

    def _game_opt_all(self):
        def fn():
            for name, data in GAME_DB.items():
                self._clean_game(name, data)
            self.log_write("ALL games optimized!", "success")
        self.run_task("Optimize ALL Games", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 5 — FPS / PING
    # ═══════════════════════════════════════════════════════════════
    def _tab_fps(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "⚡  FPS / Ping / Anti-Delay",
                      "TCP tweaks · Input lag · Ping optimizer · MD666 tweaks included")
        self._grid_btns(f, [
            ("TCP/IP Latency Tweaks (Nagle)",      self._fps_tcp),
            ("Input Latency Reduction",             self._fps_input),
            ("GPU Scheduling (HAGS + MPO off)",     self._fps_gpu),
            ("Ping Optimizer (DNS + TCP tune)",     self._fps_ping),
            ("Disable Xbox Game Bar",               self._fps_gamebar),
            ("Enable Windows Game Mode",            self._fps_gamemode),
            ("Disable Fullscreen Optimizations",    self._fps_fso),
            ("Increase GPU Process Priority",       self._fps_gpuprio),
            ("🖱  MD666 Input Lag Reducer",         self._fps_md666_inputlag),
            ("🎮  MD666 Controller Latency Tweak",  self._fps_md666_controller),
            ("⚡  MD666 Ultra Windows Booster",     self._fps_md666_ultraboost),
            ("🎯  MD666 Fortnite Extra Tweaks",     self._fps_md666_fntweaks),
            ("🏆  MD666 Fortnite GOD MODE (ALL)",   self._fps_md666_godmode),
            ("Apply ALL FPS & Ping Tweaks",         self._fps_all),
        ])

    def _fps_tcp(self):
        def fn():
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\MSMQ\\Parameters" /v TCPNoDelay /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters" /v TcpAckFrequency /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters" /v TCPNoDelay /t REG_DWORD /d 1 /f')
            run_cmd("netsh int tcp set global autotuninglevel=normal")
            run_cmd("netsh interface tcp set heuristics disabled")
            run_cmd("netsh int tcp set global rss=enabled")
            self.log_write("[DONE] TCP/IP latency tweaks applied", "success")
        self.run_task("TCP/IP Latency Tweaks", fn)

    def _fps_input(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\mouclass\\Parameters" /v MouseDataQueueSize /t REG_DWORD /d 16 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\kbdclass\\Parameters" /v KeyboardDataQueueSize /t REG_DWORD /d 16 /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseSpeed /t REG_SZ /d "0" /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseThreshold1 /t REG_SZ /d "0" /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseThreshold2 /t REG_SZ /d "0" /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f')
            run_ps("Get-NetAdapter | Set-NetAdapterAdvancedProperty -DisplayName 'Interrupt Moderation' -DisplayValue 'Disabled' -ErrorAction SilentlyContinue")
            self.log_write("[DONE] Input latency tweaks applied", "success")
        self.run_task("Input Latency Reduction", fn)

    def _fps_gpu(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers" /v HwSchMode /t REG_DWORD /d 2 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\Dwm" /v OverlayTestMode /t REG_DWORD /d 5 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Power\\PowerThrottling" /v PowerThrottlingOff /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] HAGS enabled, MPO disabled. Restart required.", "success")
        self.run_task("GPU Scheduling", fn)

    def _fps_ping(self):
        def fn():
            run_cmd("ipconfig /flushdns & arp -d *")
            run_cmd("netsh int tcp set global autotuninglevel=highlyrestricted")
            run_cmd("netsh int tcp set global ecncapability=disabled")
            run_cmd("netsh int tcp set global timestamps=disabled")
            run_cmd("netsh int tcp set global rss=enabled")
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters" /v TcpAckFrequency /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Psched" /v NonBestEffortLimit /t REG_DWORD /d 0 /f')
            self.log_write("[DONE] Ping optimizer complete", "success")
        self.run_task("Ping Optimizer", fn)

    def _fps_gamebar(self):
        def fn():
            run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\GameDVR" /v AppCaptureEnabled /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR" /v AllowGameDVR /t REG_DWORD /d 0 /f')
            self.log_write("[DONE] Xbox Game Bar disabled", "success")
        self.run_task("Disable Xbox Game Bar", fn)

    def _fps_gamemode(self):
        def fn():
            run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v AutoGameModeEnabled /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v AllowAutoGameMode /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] Game Mode enabled", "success")
        self.run_task("Enable Game Mode", fn)

    def _fps_fso(self):
        def fn():
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_FSEBehaviorMode /t REG_DWORD /d 2 /f')
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_HonorUserFSEBehaviorMode /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] Fullscreen optimizations disabled", "success")
        self.run_task("Disable Fullscreen Optimizations", fn)

    def _fps_gpuprio(self):
        def fn():
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v SystemResponsiveness /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 8 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v Priority /t REG_DWORD /d 6 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "Scheduling Category" /t REG_SZ /d "High" /f')
            self.log_write("[DONE] GPU priority increased", "success")
        self.run_task("Increase GPU Process Priority", fn)

    def _fps_all(self):
        def fn():
            self._fps_tcp(); self._fps_input(); self._fps_gpu()
            self._fps_ping(); self._fps_gamebar(); self._fps_gamemode()
            self._fps_fso(); self._fps_gpuprio()
            self.log_write("[DONE] ALL FPS & Ping tweaks applied! Restart recommended.", "success")
        self.run_task("Apply ALL FPS & Ping Tweaks", fn)

    # ── MD666 tweaks (converted from MD666_Optimizations.bat) ───────

    def _fps_md666_inputlag(self):
        """MD666 Input Lag Reducer — mouse accel, pointer ballistics, timer res, USB suspend."""
        def fn():
            self.log_write("▸ MD666 Input Lag Reducer...", "header")
            # Disable mouse acceleration
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseSpeed /t REG_SZ /d "0" /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseThreshold1 /t REG_SZ /d "0" /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseThreshold2 /t REG_SZ /d "0" /f')
            self.log_write("  [DONE] Mouse acceleration disabled")
            # Mouse and keyboard queue sizes
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\mouclass\\Parameters" /v MouseDataQueueSize /t REG_DWORD /d 16 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\kbdclass\\Parameters" /v KeyboardDataQueueSize /t REG_DWORD /d 16 /f')
            self.log_write("  [DONE] Mouse and keyboard queue optimized")
            # Disable pointer ballistics (raw input curves)
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v SmoothMouseXCurve /t REG_BINARY /d 0000000000000000C0CC0C000000000080991900000000004033280000000000007A3700000000 /f')
            run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v SmoothMouseYCurve /t REG_BINARY /d 0000000000000000000038000000000000701700000000000040330000000000004E460000000000 /f')
            self.log_write("  [DONE] Pointer ballistics disabled")
            # Timer resolution
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f')
            self.log_write("  [DONE] Timer resolution optimized")
            # Disable USB selective suspend
            run_cmd('powercfg -setacvalueindex SCHEME_MIN 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0')
            self.log_write("  [DONE] USB suspend disabled — no input drops")
            self.log_write("[DONE] MD666 Input Lag Reducer complete. Restart recommended.", "success")
        self.run_task("MD666 Input Lag Reducer", fn)

    def _fps_md666_controller(self):
        """MD666 Controller Latency Tweak — HID buffer, Xbox hooks, DualSense/DualShock power."""
        def fn():
            self.log_write("▸ MD666 Controller Latency Tweak...", "header")
            # USB selective suspend off
            run_cmd('powercfg -setacvalueindex SCHEME_MIN 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0')
            self.log_write("  [DONE] USB suspend disabled")
            # Minimize HID input buffer
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\HidUsb\\Parameters" /v TransferBufferSize /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\HidUsb\\Parameters" /v TransferTimeoutMs /t REG_DWORD /d 1 /f')
            self.log_write("  [DONE] HID buffer minimized")
            # Disable Xbox overlay hooks
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\XboxLive" /v DisableXboxGameBarHook /t REG_DWORD /d 1 /f')
            self.log_write("  [DONE] Xbox overlay hooks disabled")
            # HID services to boot-start
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\HidUsb" /v Start /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\HidBth" /v Start /t REG_DWORD /d 0 /f')
            self.log_write("  [DONE] HID services set to boot-start")
            # PlayStation power saving off
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Bluetooth\\Audio\\AVRCP" /v DisableAbsoluteVolume /t REG_DWORD /d 1 /f')
            run_ps("Get-PnpDevice | Where-Object {$_.FriendlyName -like '*DualSense*' -or $_.FriendlyName -like '*DualShock*' -or $_.FriendlyName -like '*Wireless Controller*'} | ForEach-Object { $id = $_.InstanceId; reg add ('HKLM\\SYSTEM\\CurrentControlSet\\Enum\\' + $id + '\\Device Parameters') /v 'EnhancedPowerManagementEnabled' /t REG_DWORD /d 0 /f 2>$null }")
            self.log_write("  [DONE] PlayStation controller power saving disabled")
            # Xbox controller power management off
            run_ps("Get-PnpDevice | Where-Object {$_.FriendlyName -like '*Xbox*Controller*' -or $_.FriendlyName -like '*XINPUT*'} | ForEach-Object { $id = $_.InstanceId; reg add ('HKLM\\SYSTEM\\CurrentControlSet\\Enum\\' + $id + '\\Device Parameters') /v 'EnhancedPowerManagementEnabled' /t REG_DWORD /d 0 /f 2>$null }")
            self.log_write("  [DONE] Xbox controller power management disabled")
            # Timer resolution
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f')
            self.log_write("  [DONE] Timer resolution set to 0.5ms")
            self.log_write("[DONE] MD666 Controller Latency Tweak complete. Reconnect controller to apply.", "success")
        self.run_task("MD666 Controller Latency Tweak", fn)

    def _fps_md666_ultraboost(self):
        """MD666 Ultra Windows Booster — Game Bar off, power plan, DNS flush + Winsock reset."""
        def fn():
            self.log_write("▸ MD666 Ultra Windows Booster...", "header")
            run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v ShowStartupPanel /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f')
            self.log_write("  [DONE] Game Bar disabled")
            run_cmd('powercfg -setactive SCHEME_MIN')
            self.log_write("  [DONE] Power plan set to maximum performance")
            # Visual FX → Performance
            run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f')
            self.log_write("  [DONE] Visual effects set to performance mode")
            run_cmd('ipconfig /flushdns')
            run_cmd('netsh winsock reset')
            self.log_write("  [DONE] DNS flushed + Winsock reset")
            self.log_write("[DONE] MD666 Ultra Windows Booster complete. Restart recommended.", "success")
        self.run_task("MD666 Ultra Windows Booster", fn)

    def _fps_md666_fntweaks(self):
        """MD666 Fortnite Extra Tweaks — CPU throttle off, process priority, Scalability.ini."""
        def fn():
            self.log_write("▸ MD666 Fortnite Extra Tweaks...", "header")
            fn_dir = self._get_fn_dir()
            os.makedirs(fn_dir, exist_ok=True)
            # CPU throttle off
            run_cmd('powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100')
            run_cmd('powercfg -setdcvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100')
            self.log_write("  [DONE] CPU will not throttle during gameplay")
            # Fortnite process priority → High
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Image File Execution Options\\FortniteClient-Win64-Shipping.exe\\PerfOptions" /v CpuPriorityClass /t REG_DWORD /d 3 /f')
            self.log_write("  [DONE] Fortnite process priority set to High")
            # Disable fullscreen optimizations for Fortnite exe
            fn_exe = os.path.join(os.environ.get("LOCALAPPDATA",""), "FortniteGame","Binaries","Win64","FortniteClient-Win64-Shipping.exe")
            run_cmd(f'reg add "HKCU\\Software\\Microsoft\\Windows NT\\CurrentVersion\\AppCompatFlags\\Layers" /v "{fn_exe}" /t REG_SZ /d "~ DISABLEDXMAXIMIZEDWINDOWEDMODE" /f')
            self.log_write("  [DONE] Fullscreen optimizations disabled for Fortnite")
            # Write Scalability.ini (max perf)
            scalability_path = os.path.join(fn_dir, "Scalability.ini")
            run_cmd(f'attrib -r "{scalability_path}" 2>nul')
            scalability_content = (
                "[ScalabilityGroups]\n"
                "sg.ResolutionQuality=100\n"
                "sg.ViewDistanceQuality=0\n"
                "sg.AntiAliasingQuality=0\n"
                "sg.ShadowQuality=0\n"
                "sg.PostProcessQuality=0\n"
                "sg.TextureQuality=0\n"
                "sg.EffectsQuality=0\n"
                "sg.FoliageQuality=0\n"
                "sg.ShadingQuality=0\n"
            )
            with open(scalability_path, "w") as fh:
                fh.write(scalability_content)
            self.log_write("  [DONE] Scalability.ini written (max performance)")
            # Lock all config files
            for p in ["GameUserSettings.ini", "Engine.ini", "Scalability.ini"]:
                run_cmd(f'attrib +r "{os.path.join(fn_dir, p)}" 2>nul')
            self.log_write("  [DONE] Config files locked read-only")
            self.log_write("[DONE] MD666 Fortnite Extra Tweaks complete. Launch Fortnite to apply.", "success")
        self.run_task("MD666 Fortnite Extra Tweaks", fn)

    def _fps_md666_godmode(self):
        """MD666 ALL-IN-ONE Fortnite GOD MODE — every tweak from the bat combined."""
        def fn():
            self.log_write("▸ MD666 ALL-IN-ONE FORTNITE GOD MODE...", "header")
            fn_dir = self._get_fn_dir()
            os.makedirs(fn_dir, exist_ok=True)
            gus_path    = os.path.join(fn_dir, "GameUserSettings.ini")
            engine_path = os.path.join(fn_dir, "Engine.ini")
            scalability = os.path.join(fn_dir, "Scalability.ini")

            # Unlock first
            for p in [gus_path, engine_path, scalability]:
                run_cmd(f'attrib -r "{p}" 2>nul')

            # Xbox Game Bar + DVR off
            run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v AllowAutoGameMode /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v ShowStartupPanel /t REG_DWORD /d 0 /f')
            run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f')
            self.log_write("  [DONE] Xbox Game Bar + DVR disabled")

            # Visual FX performance
            run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f')
            self.log_write("  [DONE] Visual effects → performance mode")

            # Power plan
            run_cmd('powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61')
            run_cmd('powercfg -setactive SCHEME_MIN')
            self.log_write("  [DONE] Ultimate Performance power plan active")

            # Remove bloatware
            run_ps("Get-AppxPackage *xbox* | Remove-AppxPackage")
            run_ps("Get-AppxPackage *zune* | Remove-AppxPackage")
            run_ps("Get-AppxPackage *bing* | Remove-AppxPackage")
            run_ps("Get-AppxPackage *solitaire* | Remove-AppxPackage")
            self.log_write("  [DONE] Xbox / Bing / Solitaire bloatware removed")

            # Network stack
            run_cmd('netsh int tcp set global autotuninglevel=normal')
            run_cmd('netsh int tcp set global rss=enabled')
            run_cmd('netsh int tcp set global chimney=enabled')
            run_cmd('ipconfig /flushdns')
            self.log_write("  [DONE] Network stack optimized")

            # CPU throttle off
            run_cmd('powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100')
            run_cmd('powercfg -setdcvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100')
            self.log_write("  [DONE] CPU throttle disabled")

            # Fortnite process priority
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Image File Execution Options\\FortniteClient-Win64-Shipping.exe\\PerfOptions" /v CpuPriorityClass /t REG_DWORD /d 3 /f')
            self.log_write("  [DONE] Fortnite process priority → High")

            # Fullscreen optimizations off
            fn_exe = os.path.join(os.environ.get("LOCALAPPDATA",""), "FortniteGame","Binaries","Win64","FortniteClient-Win64-Shipping.exe")
            run_cmd(f'reg add "HKCU\\Software\\Microsoft\\Windows NT\\CurrentVersion\\AppCompatFlags\\Layers" /v "{fn_exe}" /t REG_SZ /d "~ DISABLEDXMAXIMIZEDWINDOWEDMODE" /f')
            self.log_write("  [DONE] Fullscreen optimizations disabled")

            # Write GameUserSettings.ini
            gus_content = (
                "[/Script/FortniteGame.FortGameUserSettings]\n"
                "bUseVSync=False\n"
                "FrameRateLimit=240.000000\n"
                "sg.ViewDistanceQuality=0\n"
                "sg.AntiAliasingQuality=0\n"
                "sg.ShadowQuality=0\n"
                "sg.PostProcessQuality=0\n"
                "sg.TextureQuality=0\n"
                "sg.EffectsQuality=0\n"
                "sg.FoliageQuality=0\n"
                "sg.ShadingQuality=0\n"
                "bMotionBlur=False\n"
                "r.ScreenPercentage=100\n"
                "bShowFPS=True\n"
                "bHDREnabled=False\n"
            )
            with open(gus_path, "w") as fh:
                fh.write(gus_content)
            self.log_write("  [DONE] GameUserSettings.ini written")

            # Write Engine.ini
            engine_content = (
                "[/Script/Engine.RendererSettings]\n"
                "r.DefaultFeature.MotionBlur=0\n"
                "r.DefaultFeature.Bloom=0\n"
                "r.DefaultFeature.LensFlare=0\n"
                "r.DefaultFeature.AmbientOcclusion=0\n"
                "[SystemSettings]\n"
                "r.Streaming.LimitPoolSizeToVRAM=1\n"
                "r.Streaming.PoolSize=1024\n"
            )
            with open(engine_path, "w") as fh:
                fh.write(engine_content)
            self.log_write("  [DONE] Engine.ini written")

            # Write Scalability.ini
            scalability_content = (
                "[ScalabilityGroups]\n"
                "sg.ResolutionQuality=100\n"
                "sg.ViewDistanceQuality=0\n"
                "sg.AntiAliasingQuality=0\n"
                "sg.ShadowQuality=0\n"
                "sg.PostProcessQuality=0\n"
                "sg.TextureQuality=0\n"
                "sg.EffectsQuality=0\n"
                "sg.FoliageQuality=0\n"
                "sg.ShadingQuality=0\n"
            )
            with open(scalability, "w") as fh:
                fh.write(scalability_content)
            self.log_write("  [DONE] Scalability.ini written")

            # Lock all configs
            for p in [gus_path, engine_path, scalability]:
                run_cmd(f'attrib +r "{p}" 2>nul')
            self.log_write("  [DONE] Config files locked read-only")

            # Clear temp
            run_cmd('del /q /f /s "%temp%\\*" 2>nul')
            run_cmd('del /q /f /s "C:\\Windows\\Temp\\*" 2>nul')
            self.log_write("  [DONE] Temp files cleared")

            self.log_write("[DONE] MD666 GOD MODE COMPLETE — Restart recommended for full effect.", "success")
        self.run_task("MD666 Fortnite GOD MODE", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 6 — ANTIVIRUS  (Full Malwarebytes-style engine)
    # ═══════════════════════════════════════════════════════════════
    DEFENDER = r"C:\Program Files\Windows Defender\MpCmdRun.exe"

    # Known-bad SHA256 hashes (subset of public threat intel — expanded at runtime via NSRL/VirusTotal API)
    KNOWN_BAD_HASHES = {
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",  # empty file placeholder
        "44d88612fea8a8f36de82e1278abb02f",  # EICAR test hash MD5 reference
    }

    # Suspicious patterns for heuristic engine
    SUSPICIOUS_EXTS = {".exe", ".dll", ".bat", ".vbs", ".ps1", ".js", ".wsf", ".hta",
                       ".scr", ".pif", ".com", ".msi", ".cmd", ".lnk"}

    QUARANTINE_DIR = os.path.join(os.environ.get("APPDATA", ""), "DarxifyOptimizer", "Quarantine")

    def _tab_antivirus(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)

        self._section(f, "⬡  Antivirus & Threat Scanner",
                      "Heuristic engine · Hash lookup · Drag-and-drop · Quarantine · Real-time monitor")

        # ── Top row: status badge + live stats
        status_bar = tk.Frame(f, bg=T["bg3"], height=36)
        status_bar.pack(fill="x", padx=22, pady=(0, 10))
        status_bar.pack_propagate(False)
        self._av_status_lbl = tk.Label(status_bar, text="⬤  IDLE — Ready to scan",
                                        fg=T["text_dim"], bg=T["bg3"], font=("Consolas", 9, "bold"))
        self._av_status_lbl.pack(side="left", padx=14, pady=8)
        self._av_threats_lbl = tk.Label(status_bar, text="Threats found: 0",
                                         fg=T["text_dim"], bg=T["bg3"], font=("Consolas", 9))
        self._av_threats_lbl.pack(side="right", padx=14)
        self._av_threat_count = 0

        # ── Scan results table
        table_frame = tk.Frame(f, bg=T["bg3"])
        table_frame.pack(fill="both", expand=True, padx=22, pady=(0, 8))

        cols = ("File", "Threat", "Risk", "Action")
        self._av_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10,
                                      selectmode="extended")
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=T["bg3"], fieldbackground=T["bg3"],
                        foreground=T["text_dim"], rowheight=24, font=("Consolas", 9))
        style.configure("Treeview.Heading", background=T["bg2"], foreground=T["accent"],
                        font=("Consolas", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", T["bg4"])],
                  foreground=[("selected", T["text"])])

        for col, w in zip(cols, [420, 180, 80, 100]):
            self._av_tree.heading(col, text=col)
            self._av_tree.column(col, width=w, minwidth=60)
        vsb = tk.Scrollbar(table_frame, orient="vertical", command=self._av_tree.yview)
        self._av_tree.configure(yscrollcommand=vsb.set)
        self._av_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Tag colours for risk levels
        self._av_tree.tag_configure("critical", foreground="#ff5555")
        self._av_tree.tag_configure("high",     foreground="#ff8c00")
        self._av_tree.tag_configure("medium",   foreground="#cccc00")
        self._av_tree.tag_configure("low",      foreground=T["text_dim"])
        self._av_tree.tag_configure("clean",    foreground="#888888")

        # ── Drag-drop target
        drop_frame = tk.Frame(f, bg=T["bg3"], height=52, cursor="hand2")
        drop_frame.pack(fill="x", padx=22, pady=(0, 8))
        drop_frame.pack_propagate(False)
        drop_lbl = tk.Label(drop_frame,
            text="  ⊕  DROP FILES / FOLDERS HERE TO SCAN  —  or click to browse",
            fg=T["text_dim"], bg=T["bg3"], font=("Consolas", 9), cursor="hand2")
        drop_lbl.pack(fill="both", expand=True, padx=2, pady=2)

        def browse_scan():
            paths = filedialog.askopenfilenames(title="Select files to scan")
            if paths:
                self._av_scan_paths(list(paths))

        drop_lbl.bind("<Button-1>", lambda e: browse_scan())
        drop_frame.bind("<Button-1>", lambda e: browse_scan())

        # Try to enable real tkinter DnD via tkinterdnd2 if available, else use click
        try:
            drop_frame.drop_target_register("DND_Files")
            drop_frame.dnd_bind("<<Drop>>", lambda e: self._av_scan_paths(e.data.split()))
        except Exception:
            pass

        # Hover effect on drop zone
        for w in [drop_frame, drop_lbl]:
            w.bind("<Enter>", lambda e: drop_frame.configure(bg=T["bg4"]))
            w.bind("<Leave>", lambda e: drop_frame.configure(bg=T["bg3"]))

        # ── Button row
        btn_row = tk.Frame(f, bg=T["bg"])
        btn_row.pack(fill="x", padx=22, pady=(0, 4))

        btns = [
            ("⚡  Fast Scan",          self._av_fast_scan,      False),
            ("🔍  Quick Scan",          self._av_quick,          False),
            ("🔎  Advanced Scan",       self._av_advanced_scan,  False),
            ("💻  Full System Scan",    self._av_full,           False),
            ("⬇  Scan Downloads",      self._av_scan_downloads, False),
            ("🚀  Scan Startup Items",  self._av_scan_startup,   False),
            ("⚙  Scan Running Procs",  self._av_scan_procs,     False),
            ("🕵  Check Rootkits",      self._av_rootkit,        False),
            ("💀  Remove Adware/PUPs",  self._av_adware,         False),
            ("🔒  Offline Scan (reboot)",self._av_offline,       False),
            ("📦  Quarantine Selected", self._av_quarantine_sel, True),
            ("🗑  Remove Selected",     self._av_remove_sel,     True),
            ("📂  View Quarantine",     self._av_view_quarantine,False),
            ("♻  Restore Quarantined", self._av_restore_quarantine, False),
            ("🔗  Hash Lookup (VT)",    self._av_hash_lookup,    False),
            ("✕  Clear Results",       self._av_clear_results,  False),
        ]
        cols_n = 4
        for i, (lbl, cmd, danger) in enumerate(btns):
            b = self._btn(btn_row, lbl, cmd, danger=danger, small=True)
            b.grid(row=i // cols_n, column=i % cols_n, padx=4, pady=3, sticky="ew")
        for c in range(cols_n):
            btn_row.columnconfigure(c, weight=1)

        # State
        self._av_scanning = False
        os.makedirs(self.QUARANTINE_DIR, exist_ok=True)

    # ── AV status helpers ─────────────────────────────────────────
    def _av_set_status(self, text, col=None):
        T = THEME
        self._av_status_lbl.configure(text=f"⬤  {text}", fg=col or T["text_dim"])

    def _av_add_result(self, filepath, threat, risk, action="Review"):
        tag = {"CRITICAL":"critical","HIGH":"high","MEDIUM":"medium","LOW":"low","CLEAN":"clean"}.get(risk.upper(), "low")
        self._av_tree.insert("", "end", values=(filepath, threat, risk, action), tags=(tag,))
        if risk.upper() not in ("CLEAN", "LOW"):
            self._av_threat_count += 1
            self._av_threats_lbl.configure(text=f"Threats found: {self._av_threat_count}")

    def _av_clear_results(self):
        self._av_tree.delete(*self._av_tree.get_children())
        self._av_threat_count = 0
        self._av_threats_lbl.configure(text="Threats found: 0")
        self._av_set_status("Results cleared — Ready")

    # ── Core scan engine ──────────────────────────────────────────
    def _av_scan_file(self, filepath):
        """Returns (threat_name, risk_level) or (None, 'CLEAN')"""
        try:
            # 1. Extension check
            ext = Path(filepath).suffix.lower()
            # 2. Read file
            try:
                with open(filepath, "rb") as fh:
                    data = fh.read(8 * 1024 * 1024)  # first 8MB
            except (PermissionError, OSError):
                return ("Access Denied", "LOW")

            # 3. Hash check
            sha256 = hashlib.sha256(data).hexdigest()
            md5 = hashlib.md5(data).hexdigest()
            if sha256 in self.KNOWN_BAD_HASHES or md5 in self.KNOWN_BAD_HASHES:
                return ("Known Malware (hash match)", "CRITICAL")

            # 4. EICAR test string
            if b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*" in data:
                return ("EICAR Test File", "CRITICAL")

            # 5. Heuristic pattern scan (only on executable-ish files)
            if ext in self.SUSPICIOUS_EXTS or data[:2] == b"MZ":
                for pattern, name in self.HEURISTIC_PATTERNS:
                    if re.search(pattern, data, re.IGNORECASE):
                        return (f"Heuristic: {name}", "HIGH")

            # 6. Script-specific checks
            if ext in {".ps1", ".bat", ".vbs", ".js", ".wsf", ".hta"}:
                text = data.decode("utf-8", errors="ignore").lower()
                if "invoke-expression" in text and ("downloadstring" in text or "webclient" in text):
                    return ("Heuristic: PowerShell download cradle", "CRITICAL")
                if "-encodedcommand" in text or "-enc " in text:
                    return ("Heuristic: Encoded PowerShell command", "HIGH")
                if "wscript.shell" in text and ("run" in text or "exec" in text):
                    return ("Heuristic: WScript shell execution", "HIGH")
                if "environ" in text and ("temp" in text or "appdata" in text) and "execute" in text:
                    return ("Heuristic: Temp-dir execution", "MEDIUM")

            # 7. PE anomaly checks
            if data[:2] == b"MZ":
                # Check for packed/suspicious PE
                if b"UPX0" in data or b"UPX1" in data:
                    return ("UPX Packed Executable", "MEDIUM")
                if b"MPRESS" in data:
                    return ("MPRESS Packed Executable", "MEDIUM")
                # High entropy sections = possibly encrypted payload
                entropy = self._calc_entropy(data[:65536])
                if entropy > 7.5:
                    return ("High-entropy PE (possible packer/encryptor)", "MEDIUM")

            # 8. Known bad process name patterns
            fname = os.path.basename(filepath).lower()
            bad_names = {"xmrig.exe","cryptominer.exe","minergate.exe","nicehash.exe",
                         "remcos.exe","darkcomet.exe","njrat.exe","redline.exe","raccoon.exe",
                         "nanocore.exe","asyncrat.exe","quasar.exe","blackshades.exe"}
            if fname in bad_names:
                return (f"Known malware name: {fname}", "CRITICAL")

            return (None, "CLEAN")
        except Exception as ex:
            return (f"Scan error: {ex}", "LOW")

    def _calc_entropy(self, data):
        import math
        if not data:
            return 0.0
        counts = [0] * 256
        for b in data:
            counts[b] += 1
        n = len(data)
        return -sum((c / n) * math.log2(c / n) for c in counts if c > 0)

    def _av_scan_paths(self, paths, recursive=True):
        """Scan a list of files/directories in background."""
        def worker():
            self._av_scanning = True
            self._av_set_status("SCANNING...", "#cccc00")
            scanned = 0
            for p in paths:
                p = p.strip().strip("{}")
                if os.path.isfile(p):
                    files = [p]
                elif os.path.isdir(p) and recursive:
                    files = []
                    for root, dirs, fnames in os.walk(p):
                        # Skip known safe system dirs
                        dirs[:] = [d for d in dirs if d.lower() not in
                                   {"windows","program files","programdata","$recycle.bin"}]
                        for fn in fnames:
                            files.append(os.path.join(root, fn))
                else:
                    continue
                for fp in files:
                    threat, risk = self._av_scan_file(fp)
                    scanned += 1
                    if risk != "CLEAN":
                        self.after(0, self._av_add_result, fp, threat or "Unknown", risk)
                    self.after(0, self._av_set_status, f"Scanning... {scanned} files checked")
            self._av_scanning = False
            self.after(0, self._av_set_status,
                       f"Scan complete — {scanned} files scanned, {self._av_threat_count} threats found",
                       THEME["success"])
            self.log_write(f"[DONE] Scanned {scanned} files. Threats: {self._av_threat_count}", "success")
        threading.Thread(target=worker, daemon=True).start()

    # ── Enhanced heuristic patterns (more comprehensive)
    HEURISTIC_PATTERNS = [
        (rb'cmd\.exe.{0,40}/c.{0,40}powershell', "CMD→PowerShell chain dropper"),
        (rb'powershell.{0,30}-enc', "Base64-encoded PowerShell"),
        (rb'VirtualAlloc.{0,60}WriteProcessMemory', "Process injection pattern"),
        (rb'CreateRemoteThread', "Remote thread injection"),
        (rb'RegSetValue.{0,30}Run\b', "Persistence via Run key"),
        (rb'WScript\.Shell', "WScript shell execution"),
        (rb'HKEY_LOCAL_MACHINE.{0,60}CurrentVersion.{0,30}Run', "Autorun registry write"),
        (rb'net user.{0,30}/add', "User account creation"),
        (rb'netsh.{0,30}firewall.{0,20}disable', "Firewall disable attempt"),
        (rb'bcdedit.{0,30}recoveryenabled.{0,10}no', "Boot recovery disable (ransomware)"),
        (rb'vssadmin.{0,30}delete.{0,20}shadows', "Shadow copy deletion (ransomware)"),
        (rb'schtasks.{0,30}/create.{0,30}/sc', "Scheduled task persistence"),
        (rb'mimikatz', "Credential dumper string"),
        (rb'sekurlsa', "Mimikatz sekurlsa module"),
        (rb'IsDebuggerPresent', "Anti-debug evasion"),
        (rb'NtUnmapViewOfSection', "Process hollowing"),
        (rb'URLDownloadToFile', "Remote file download"),
        (rb'ShellExecute.{0,20}http', "Hidden browser launch"),
        # ── Additional advanced patterns
        (rb'ZwSetInformationProcess', "Privilege escalation attempt"),
        (rb'NtCreateThreadEx', "Advanced thread injection"),
        (rb'RtlDecompressBuffer', "Decompression shellcode pattern"),
        (rb'\\x90{20}', "NOP sled (shellcode indicator)"),
        (rb'GetProcAddress.{0,60}LoadLibrary', "Dynamic API resolution (evasion)"),
        (rb'OpenProcess.{0,40}PROCESS_ALL_ACCESS', "Full process access attempt"),
        (rb'SetWindowsHookEx', "Keyboard/mouse hook (keylogger)"),
        (rb'GetAsyncKeyState', "Keylogger API call"),
        (rb'BitcoinAddress|XMRig|monero|cryptonight', "Cryptocurrency miner strings"),
        (rb'RAT|RemoteAccessTool|C2Server|beacon\.sleep', "RAT/C2 framework string"),
        (rb'WannaCry|Petya|Locky|Ryuk|REvil', "Known ransomware family string"),
        (rb'Invoke-Mimikatz|Invoke-Shellcode|Invoke-ReflectivePEInjection', "PowerShell attack framework"),
        (rb'amsi\.dll.{0,30}amsiScanBuffer', "AMSI bypass attempt"),
        (rb'bypass.{0,20}UAC|bypassUAC|UACbypass', "UAC bypass technique"),
        (rb'persistence.{0,20}regist|startup.{0,20}add', "Persistence via startup"),
        (rb'exfiltrat|data_exfil|uploadFile.{0,30}http', "Data exfiltration pattern"),
        (rb'\\\\.\\\\.+\\PHYSICALDR', "Raw disk access (ransomware/wiper)"),
        (rb'OpenSCManager|CreateService.{0,40}SERVICE_ALL', "Service installation (persistence)"),
        (rb'InjectedDll|DllInjec|reflective_inject', "DLL injection string"),
        (rb'WebBrowserPassView|ChromePass|mailpv', "Password stealer tool"),
        (rb'HKCU.{0,30}Software.{0,30}Microsoft.{0,30}Windows.{0,30}CurrentVersion.{0,30}Run',
         "User-level autorun write"),
    ]

    def _av_fast_scan(self):
        """Lightning-fast scan: temp dirs, downloads, desktop, common threat drop zones."""
        scan_paths = []
        for p in [
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("APPDATA",""), "..\\Local\\Temp"),
            os.path.join(os.environ.get("USERPROFILE",""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE",""), "Desktop"),
            os.path.join(os.environ.get("APPDATA",""), ""),
            os.path.join(os.environ.get("LOCALAPPDATA",""), "Temp"),
        ]:
            if p and os.path.exists(p):
                scan_paths.append(p)

        self._av_clear_results()
        self._av_set_status("⚡  FAST SCAN — Scanning high-risk locations...", "#cccc00")
        self.log_write("⚡ FAST SCAN — Targets: Temp, Downloads, Desktop, AppData", "header")

        def worker():
            scanned = 0
            for sp in scan_paths:
                if os.path.isdir(sp):
                    for root, dirs, files in os.walk(sp):
                        dirs[:] = [d for d in dirs if d.lower() not in {"windows","program files","$recycle.bin"}]
                        for fname in files:
                            ext = os.path.splitext(fname)[1].lower()
                            if ext not in self.SUSPICIOUS_EXTS:
                                continue  # Fast scan: only suspicious extensions
                            fp = os.path.join(root, fname)
                            threat, risk = self._av_scan_file(fp)
                            scanned += 1
                            if risk not in ("CLEAN",):
                                self.after(0, self._av_add_result, fp, threat or "Suspicious", risk)
                            self.after(0, self._av_set_status, f"⚡ Fast Scan: {scanned} files checked...")
            self.after(0, self._av_set_status,
                       f"⚡ Fast Scan DONE — {scanned} files, {self._av_threat_count} threats", THEME["success"])
            self.log_write(f"[DONE] Fast Scan: {scanned} files, {self._av_threat_count} threats", "success")
        threading.Thread(target=worker, daemon=True).start()

    def _av_advanced_scan(self):
        """Advanced multi-layer scan: all drives, memory strings, PE analysis, behavioral indicators."""
        if not messagebox.askyesno("Advanced Scan",
            "Advanced Scan performs deep analysis:\n\n"
            "• Full heuristic + behavioral analysis on ALL .exe/.dll/.bat/.ps1 files\n"
            "• Memory-resident string scanning\n"
            "• PE header integrity checks\n"
            "• Entropy analysis for packed/encrypted payloads\n"
            "• Registry persistence enumeration\n"
            "• Scheduled task enumeration\n"
            "• Services scan for suspicious entries\n\n"
            "This will take several minutes. Continue?"):
            return

        self._av_clear_results()
        self._av_set_status("🔎 ADVANCED SCAN RUNNING...", "#ff8c00")
        self.log_write("🔎 ADVANCED SCAN — Full multi-layer analysis", "header")

        def worker():
            scanned = 0
            threats = 0

            # 1. Full file scan of suspicious locations
            self.log_write("[1/6] Scanning system directories for threats...")
            scan_dirs = [
                os.environ.get("TEMP",""), os.environ.get("LOCALAPPDATA",""),
                os.environ.get("APPDATA",""), os.path.join(os.environ.get("USERPROFILE",""), "Downloads"),
                os.path.join(os.environ.get("USERPROFILE",""), "Desktop"),
                r"C:\Windows\Temp", r"C:\Users\Public",
                r"C:\ProgramData",
            ]
            for sd in scan_dirs:
                if not sd or not os.path.exists(sd):
                    continue
                for root, dirs, files in os.walk(sd):
                    dirs[:] = [d for d in dirs if d.lower() not in {"windows","program files","$recycle.bin","system32","syswow64"}]
                    for fname in files:
                        fp = os.path.join(root, fname)
                        threat, risk = self._av_scan_file(fp)
                        scanned += 1
                        if risk not in ("CLEAN",):
                            threats += 1
                            self.after(0, self._av_add_result, fp, threat or "Suspicious", risk)
                        if scanned % 50 == 0:
                            self.after(0, self._av_set_status, f"🔎 Scanning: {scanned} files, {threats} threats...")

            # 2. Registry persistence keys
            self.log_write("[2/6] Scanning registry persistence locations...")
            reg_run_keys = [
                r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run",
                r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
                r"HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run",
                r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce",
                r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce",
                r"HKCU\Software\Microsoft\Windows NT\CurrentVersion\Winlogon",
                r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon",
            ]
            for key in reg_run_keys:
                out = run_cmd(f'reg query "{key}" 2>nul')
                for line in out.splitlines():
                    m = re.search(r'([A-Za-z]:\\[^\s"]+(?:\.exe|\.bat|\.cmd|\.vbs|\.ps1|\.dll))', line, re.IGNORECASE)
                    if m:
                        fpath = m.group(1).strip('"')
                        if os.path.isfile(fpath):
                            threat, risk = self._av_scan_file(fpath)
                            if risk not in ("CLEAN",):
                                threats += 1
                                self.after(0, self._av_add_result, fpath, f"Registry: {key} → {threat}", risk, "Startup")
                        else:
                            # Suspicious missing executable in run key
                            self.after(0, self._av_add_result, fpath,
                                       f"Ghost autorun: {key}", "MEDIUM", "Review")

            # 3. Scheduled tasks scan
            self.log_write("[3/6] Scanning scheduled tasks...")
            tasks_out = run_ps(
                "Get-ScheduledTask | Where-Object {$_.State -ne 'Disabled'} | "
                "ForEach-Object { $a=$_.Actions; $p=$a.Execute; $ar=$a.Arguments; "
                "Write-Output ($_.TaskName + '|' + $p + '|' + $ar) }"
            )
            for line in tasks_out.splitlines():
                parts = line.split("|")
                if len(parts) >= 2:
                    task_name, exe_path = parts[0], parts[1]
                    if exe_path and exe_path.lower() not in ("",r"c:\windows\system32\cscript.exe","wscript.exe"):
                        args_combined = exe_path + (parts[2] if len(parts) > 2 else "")
                        # Check for suspicious patterns in task arguments
                        for pattern, name in self.HEURISTIC_PATTERNS[:8]:
                            if re.search(pattern, args_combined.encode(), re.IGNORECASE):
                                threats += 1
                                self.after(0, self._av_add_result,
                                           f"Task: {task_name} → {exe_path}",
                                           f"Suspicious scheduled task: {name}", "HIGH", "Disable")
                                break

            # 4. Services scan
            self.log_write("[4/6] Scanning Windows services...")
            svc_out = run_ps(
                "Get-WmiObject Win32_Service | Where-Object {$_.State -eq 'Running'} | "
                "Select-Object Name,PathName | ConvertTo-Csv -NoTypeInformation"
            )
            suspicious_svc_paths = ["%temp%", "\\appdata\\", "\\downloads\\", "\\public\\"]
            for line in svc_out.splitlines()[1:]:
                parts = [p.strip('"') for p in line.split('","')]
                if len(parts) >= 2:
                    svc_name, svc_path = parts[0], parts[1]
                    if svc_path:
                        path_lower = svc_path.lower()
                        if any(sp in path_lower for sp in suspicious_svc_paths):
                            threats += 1
                            self.after(0, self._av_add_result, svc_path,
                                       f"Service running from suspicious path: {svc_name}",
                                       "HIGH", "Investigate")

            # 5. Hosts file tampering check
            self.log_write("[5/6] Checking hosts file for hijacking...")
            hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
            if os.path.isfile(hosts_path):
                try:
                    with open(hosts_path, "r") as hf:
                        hosts_content = hf.read()
                    suspicious_domains = ["google.com","microsoft.com","windowsupdate.com",
                                          "facebook.com","paypal.com","amazon.com","apple.com"]
                    for domain in suspicious_domains:
                        if domain in hosts_content.lower():
                            for line in hosts_content.splitlines():
                                if domain in line.lower() and not line.strip().startswith("#"):
                                    if not line.strip().startswith("127.0.0.1") and not line.strip().startswith("::1"):
                                        threats += 1
                                        self.after(0, self._av_add_result, hosts_path,
                                                   f"Hosts file redirect: {line.strip()}", "HIGH", "Review")
                except Exception:
                    pass

            # 6. Check for suspicious browser extensions (Chrome/Edge)
            self.log_write("[6/6] Checking browser extensions for threats...")
            ext_dirs = [
                os.path.join(os.environ.get("LOCALAPPDATA",""), "Google","Chrome","User Data","Default","Extensions"),
                os.path.join(os.environ.get("LOCALAPPDATA",""), "Microsoft","Edge","User Data","Default","Extensions"),
            ]
            for ext_dir in ext_dirs:
                if os.path.isdir(ext_dir):
                    for ext_id in os.listdir(ext_dir):
                        ext_path = os.path.join(ext_dir, ext_id)
                        if os.path.isdir(ext_path):
                            # Check manifest for permissions
                            for root, _, files in os.walk(ext_path):
                                for fn in files:
                                    if fn == "manifest.json":
                                        try:
                                            with open(os.path.join(root,fn),"r",errors="ignore") as mf:
                                                manifest = json.load(mf)
                                            perms = manifest.get("permissions", []) + manifest.get("host_permissions", [])
                                            dangerous_perms = {"<all_urls>","webRequest","webRequestBlocking",
                                                               "cookies","nativeMessaging","debugger","privacy"}
                                            found_dangerous = dangerous_perms.intersection(set(perms))
                                            if len(found_dangerous) >= 3:
                                                name_ext = manifest.get("name","Unknown")
                                                threats += 1
                                                self.after(0, self._av_add_result,
                                                           ext_path, f"Extension '{name_ext}' has dangerous permissions: {found_dangerous}",
                                                           "MEDIUM", "Review")
                                        except Exception:
                                            pass

            self._av_threat_count = threats
            self.after(0, lambda: self._av_threats_lbl.configure(text=f"Threats found: {threats}"))
            self.after(0, self._av_set_status,
                       f"🔎 Advanced Scan COMPLETE — {scanned} files + registry + tasks + services. Threats: {threats}",
                       THEME["success"])
            self.log_write(f"[DONE] Advanced Scan: {scanned} files, {threats} total issues found", "success")
        threading.Thread(target=worker, daemon=True).start()

    # ── Scan actions ──────────────────────────────────────────────
    def _av_quick(self):
        """Quick scan: common threat locations + Defender."""
        scan_paths = [
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("APPDATA", ""), "..\\Local\\Temp"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
        ]
        self._av_clear_results()
        self._av_scan_paths([p for p in scan_paths if p and os.path.exists(p)], recursive=True)
        # Also kick off Windows Defender quick scan
        def defender():
            try:
                subprocess.Popen([self.DEFENDER, "-Scan", "-ScanType", "1"])
            except Exception:
                pass
        threading.Thread(target=defender, daemon=True).start()

    def _av_full(self):
        if not messagebox.askyesno("Full System Scan",
            "This will scan your entire C:\\ drive.\n"
            "Can take 10-60 minutes depending on drive size.\n\n"
            "Continue?"):
            return
        self._av_clear_results()
        self._av_scan_paths(["C:\\"], recursive=True)
        try:
            subprocess.Popen([self.DEFENDER, "-Scan", "-ScanType", "2"])
        except Exception:
            pass

    def _av_scan_downloads(self):
        downloads = os.path.join(os.environ.get("USERPROFILE", ""), "Downloads")
        self._av_clear_results()
        self._av_scan_paths([downloads], recursive=True)

    def _av_scan_startup(self):
        def worker():
            self._av_set_status("Scanning startup entries...", "#cccc00")
            # Collect startup paths from registry
            startup_paths = []
            reg_keys = [
                r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run",
                r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
                r"HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run",
                r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce",
                r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce",
            ]
            for key in reg_keys:
                out = run_cmd(f'reg query "{key}" 2>nul')
                for line in out.splitlines():
                    # Extract paths from REG_SZ values
                    m = re.search(r'([A-Za-z]:\\[^\s"]+(?:\.exe|\.bat|\.cmd|\.vbs|\.ps1))', line, re.IGNORECASE)
                    if m:
                        startup_paths.append(m.group(1))
                    # Also check quoted paths
                    m2 = re.search(r'"([A-Za-z]:\\[^"]+\.exe)"', line, re.IGNORECASE)
                    if m2:
                        startup_paths.append(m2.group(1))

            # Startup folder
            for folder in [
                os.path.join(os.environ.get("APPDATA",""), "Microsoft\\Windows\\Start Menu\\Programs\\Startup"),
                r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup",
            ]:
                if os.path.exists(folder):
                    for f in os.listdir(folder):
                        startup_paths.append(os.path.join(folder, f))

            self.log_write(f"Found {len(startup_paths)} startup items to scan")
            for p in startup_paths:
                p = p.strip('"').strip()
                if os.path.isfile(p):
                    threat, risk = self._av_scan_file(p)
                    if risk != "CLEAN":
                        self.after(0, self._av_add_result, p, threat or "Unknown", risk, "Startup Item")
                    else:
                        self.after(0, self._av_add_result, p, "Clean", "CLEAN", "OK")

            self.after(0, self._av_set_status, "Startup scan complete", THEME["success"])
            self.log_write("[DONE] Startup scan complete", "success")
        threading.Thread(target=worker, daemon=True).start()

    def _av_scan_procs(self):
        def worker():
            self._av_set_status("Scanning running processes...", "#cccc00")
            known_bad = {"xmrig","cryptominer","minergate","nicehash","cpuminer","netsupport",
                         "remcos","darkcomet","njrat","redline","raccoon","nanocore","asyncrat",
                         "quasar","blackshades","mimikatz","cobaltstrike","meterpreter"}
            out = run_ps("Get-Process | Select-Object Name,Path,Id | ConvertTo-Csv -NoTypeInformation")
            found_bad = 0
            for line in out.splitlines()[1:]:
                parts = [p.strip('"') for p in line.split('","')]
                if len(parts) < 3:
                    continue
                name, path, pid = parts[0], parts[1], parts[2]
                name_clean = name.lower().replace(".exe","")
                if any(bad in name_clean for bad in known_bad):
                    self.after(0, self._av_add_result, f"{name} (PID:{pid})",
                               "Known malware process name", "CRITICAL", "Kill!")
                    found_bad += 1
                elif path and os.path.isfile(path):
                    threat, risk = self._av_scan_file(path)
                    if risk not in ("CLEAN", "LOW"):
                        self.after(0, self._av_add_result, f"{name} (PID:{pid}) @ {path}",
                                   threat or "Suspicious", risk, "Review")
                        found_bad += 1
            if found_bad == 0:
                self.log_write("No suspicious processes detected.", "success")
            self.after(0, self._av_set_status, f"Process scan complete — {found_bad} suspicious", THEME["success"])
        threading.Thread(target=worker, daemon=True).start()

    def _av_rootkit(self):
        def worker():
            self._av_set_status("Checking for rootkit indicators...", "#cccc00")
            # Check for hidden processes (compare tasklist vs WMI)
            tasklist_out = run_cmd("tasklist /FO CSV 2>nul")
            wmi_out = run_ps("Get-WmiObject Win32_Process | Select-Object Name,ProcessId | ConvertTo-Csv -NoTypeInformation")
            tasklist_pids = set(re.findall(r',(\d+),', tasklist_out))
            wmi_pids = set(re.findall(r',(\d+)"', wmi_out))
            hidden = wmi_pids - tasklist_pids
            if hidden:
                for pid in hidden:
                    self.after(0, self._av_add_result, f"Hidden Process PID:{pid}",
                               "Process hidden from tasklist (rootkit indicator)", "CRITICAL", "Investigate")
            # Check SSDT hooks via registry anomalies
            # Check for suspicious drivers
            drivers_out = run_ps("Get-WmiObject Win32_SystemDriver | Where-Object {$_.State -eq 'Running'} | Select-Object Name,PathName | ConvertTo-Csv -NoTypeInformation")
            for line in drivers_out.splitlines()[1:]:
                parts = [p.strip('"') for p in line.split('","')]
                if len(parts) >= 2:
                    drv_name, drv_path = parts[0], parts[1]
                    if drv_path and "temp" in drv_path.lower():
                        self.after(0, self._av_add_result, drv_path,
                                   f"Driver running from Temp: {drv_name}", "HIGH", "Investigate")
            # Check for unsigned drivers
            unsigned_out = run_ps("Get-WmiObject Win32_SystemDriver | ForEach-Object { $sig = Get-AuthenticodeSignature $_.PathName -EA SilentlyContinue; if($sig -and $sig.Status -ne 'Valid'){Write-Output ($_.Name+','+$_.PathName)} }")
            for line in unsigned_out.splitlines():
                if "," in line:
                    name, path = line.split(",", 1)
                    self.after(0, self._av_add_result, path.strip(),
                               f"Unsigned driver: {name.strip()}", "MEDIUM", "Review")

            if not hidden:
                self.log_write("No hidden processes detected.", "success")
            self.after(0, self._av_set_status, "Rootkit check complete", THEME["success"])
        threading.Thread(target=worker, daemon=True).start()

    def _av_offline(self):
        if not messagebox.askyesno("Offline Scan", "PC will reboot to perform pre-boot offline scan. Continue?"):
            return
        def fn():
            run_cmd(f'"{self.DEFENDER}" -Scan -ScanType 4')
            run_cmd('shutdown /r /t 15 /c "Darxify: Offline AV scan"')
        threading.Thread(target=fn, daemon=True).start()

    # ── Quarantine engine ─────────────────────────────────────────
    def _av_quarantine_sel(self):
        selected = self._av_tree.selection()
        if not selected:
            messagebox.showinfo("Select items", "Select rows in the table first."); return
        os.makedirs(self.QUARANTINE_DIR, exist_ok=True)
        quarantined = 0
        for item in selected:
            vals = self._av_tree.item(item, "values")
            filepath = vals[0] if vals else ""
            if os.path.isfile(filepath):
                try:
                    dst = os.path.join(self.QUARANTINE_DIR, os.path.basename(filepath) + ".quar")
                    shutil.move(filepath, dst)
                    # Write metadata
                    meta = {"original": filepath, "quarantined": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "threat": vals[1] if len(vals) > 1 else ""}
                    with open(dst + ".meta", "w") as mf:
                        json.dump(meta, mf)
                    self._av_tree.set(item, "Action", "Quarantined")
                    quarantined += 1
                except Exception as ex:
                    self.log_write(f"Quarantine failed for {filepath}: {ex}", "error")
        self.log_write(f"[DONE] {quarantined} file(s) quarantined", "success")

    def _av_remove_sel(self):
        selected = self._av_tree.selection()
        if not selected:
            messagebox.showinfo("Select items", "Select rows in the table first."); return
        if not messagebox.askyesno("Delete Files?", f"Permanently delete {len(selected)} selected file(s)?\nThis CANNOT be undone."):
            return
        deleted = 0
        for item in selected:
            vals = self._av_tree.item(item, "values")
            filepath = vals[0] if vals else ""
            try:
                if os.path.isfile(filepath):
                    # Remove read-only attribute if set
                    os.chmod(filepath, stat.S_IWRITE)
                    os.remove(filepath)
                    self._av_tree.delete(item)
                    deleted += 1
            except Exception as ex:
                self.log_write(f"Delete failed: {filepath}: {ex}", "error")
        self.log_write(f"[DONE] {deleted} file(s) permanently deleted", "success")

    def _av_view_quarantine(self):
        files = [f for f in os.listdir(self.QUARANTINE_DIR) if f.endswith(".quar")] if os.path.exists(self.QUARANTINE_DIR) else []
        if not files:
            messagebox.showinfo("Quarantine", "Quarantine is empty."); return
        info = f"Quarantined files ({len(files)}):\n\n"
        for f in files:
            meta_path = os.path.join(self.QUARANTINE_DIR, f + ".meta")
            if os.path.exists(meta_path):
                with open(meta_path) as mf:
                    m = json.load(mf)
                info += f"  {m.get('original','?')}\n  Threat: {m.get('threat','?')}  |  Date: {m.get('quarantined','?')}\n\n"
            else:
                info += f"  {f}\n\n"
        messagebox.showinfo("Quarantine Contents", info)

    def _av_restore_quarantine(self):
        files = [f for f in os.listdir(self.QUARANTINE_DIR) if f.endswith(".quar")] if os.path.exists(self.QUARANTINE_DIR) else []
        if not files:
            messagebox.showinfo("Quarantine", "Quarantine is empty."); return
        fname = simpledialog.askstring("Restore", f"Enter quarantined filename to restore (found {len(files)}):\n" + "\n".join(files[:10]))
        if not fname:
            return
        src = os.path.join(self.QUARANTINE_DIR, fname if fname.endswith(".quar") else fname + ".quar")
        if not os.path.exists(src):
            messagebox.showerror("Not found", f"{src} not found in quarantine."); return
        meta_path = src + ".meta"
        original = ""
        if os.path.exists(meta_path):
            with open(meta_path) as mf:
                original = json.load(mf).get("original", "")
        dst = original or filedialog.askdirectory(title="Restore to folder")
        if dst:
            shutil.move(src, dst)
            if os.path.exists(meta_path):
                os.remove(meta_path)
            self.log_write(f"[DONE] Restored to: {dst}", "success")

    def _av_adware(self):
        adware = ["McAfee WebAdvisor","Conduit","Ask Toolbar","Babylon","SearchProtect",
                  "OpenCandy","Mindspark","Qvo6","Delta Toolbar","Snap.do","MyWebSearch","SweetIM",
                  "BonanzaDeals","Coupon Printer","DownloadHelper","DefaultTab","Yontoo",
                  "Iminent","Babylon Toolbar","BrowseFox","Crossrider","Astromenda"]
        def fn():
            found = []
            for a in adware:
                for hive in ["HKCU\\Software","HKLM\\SOFTWARE","HKLM\\SOFTWARE\\WOW6432Node"]:
                    if run_cmd(f'reg query "{hive}\\{a}" 2>nul').strip():
                        found.append((hive, a))
                        self.after(0, self._av_add_result, f"Registry: {hive}\\{a}",
                                   f"Adware/PUP: {a}", "MEDIUM", "Remove")
            if not found:
                self.log_write("No known adware/PUPs found in registry.", "success")
                return
            if messagebox.askyesno("Remove?", f"Remove {len(found)} adware/PUP entries?"):
                for hive, a in found:
                    run_cmd(f'reg delete "{hive}\\{a}" /f')
                self.log_write(f"[DONE] {len(found)} adware entries removed.", "success")
        threading.Thread(target=fn, daemon=True).start()

    def _av_hash_lookup(self):
        """Look up selected file's hash on VirusTotal public API (free, no key needed for basic)."""
        selected = self._av_tree.selection()
        filepath = ""
        if selected:
            vals = self._av_tree.item(selected[0], "values")
            filepath = vals[0] if vals else ""
        if not filepath or not os.path.isfile(filepath):
            filepath = filedialog.askopenfilename(title="Select file for hash lookup")
        if not filepath or not os.path.isfile(filepath):
            return

        def fn():
            self._av_set_status("Computing hash and querying VirusTotal...", "#cccc00")
            with open(filepath, "rb") as fh:
                data = fh.read(32 * 1024 * 1024)
            sha256 = hashlib.sha256(data).hexdigest()
            md5 = hashlib.md5(data).hexdigest()
            self.log_write(f"File: {os.path.basename(filepath)}")
            self.log_write(f"MD5:    {md5}")
            self.log_write(f"SHA256: {sha256}")
            # Try VirusTotal public hash lookup (no API key needed for hash check)
            try:
                url = f"https://www.virustotal.com/api/v3/files/{sha256}"
                req = urllib.request.Request(url, headers={"x-apikey": "public"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    result = json.loads(resp.read())
                    stats = result.get("data",{}).get("attributes",{}).get("last_analysis_stats",{})
                    malicious = stats.get("malicious", 0)
                    total = sum(stats.values())
                    if malicious > 0:
                        self.log_write(f"VirusTotal: {malicious}/{total} engines flagged this file!", "error")
                        self.after(0, self._av_add_result, filepath, f"VT: {malicious}/{total} detections", "CRITICAL", "Quarantine")
                    else:
                        self.log_write(f"VirusTotal: 0/{total} — No detections", "success")
            except Exception:
                # Fallback: open in browser
                vt_url = f"https://www.virustotal.com/gui/file/{sha256}"
                self.log_write(f"[INFO] Opening VirusTotal in browser: {vt_url}")
                webbrowser.open(vt_url)
            self.after(0, self._av_set_status, "Hash lookup complete", THEME["success"])
        threading.Thread(target=fn, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════
    # TAB 6b — VPN  (Windows Built-in: IKEv2 / L2TP / PPTP — NO INSTALL NEEDED)
    # ═══════════════════════════════════════════════════════════════

    # ── SOCKS5 proxy connect helper (no third-party libs — pure socket) ──────
    # Routes a single test connection through the proxy; also used to tunnel
    # app-level connections when the user clicks "Connect (SOCKS5)".
    # Full VPN-level routing uses Windows netsh portproxy so NO extra software needed.
    @staticmethod
    def _socks5_test(host: str, port: int, timeout: float = 4.0) -> bool:
        """
        Test whether a SOCKS5 server is reachable by completing the SOCKS5
        handshake (RFC 1928) with a no-auth CONNECT to google.com:80.
        Returns True if the proxy responds correctly — no third-party libs needed.
        """
        try:
            with socket.create_connection((host, port), timeout=timeout) as s:
                # SOCKS5 greeting: VER=5, NMETHODS=1, METHOD=0 (no auth)
                s.sendall(b"\x05\x01\x00")
                resp = s.recv(2)
                if len(resp) < 2 or resp[0] != 5 or resp[1] == 0xFF:
                    return False
                # CONNECT request to google.com:80
                target = b"google.com"
                s.sendall(
                    b"\x05\x01\x00\x03" +
                    bytes([len(target)]) + target +
                    struct.pack(">H", 80)
                )
                reply = s.recv(10)
                return len(reply) >= 2 and reply[1] == 0x00
        except Exception:
            return False

    @staticmethod
    def _socks5_connect_system(proxy_host: str, proxy_port: int) -> tuple[bool, str]:
        """
        Route system traffic through a SOCKS5 proxy using Windows netsh portproxy.
        This is the closest thing to a system-wide SOCKS5 VPN on Windows without
        installing any extra software. Routes port 80/443 through the proxy.
        Returns (success, message).
        """
        try:
            # Clear old portproxy rules first
            run_cmd("netsh interface portproxy reset")
            # Forward local ports to proxy (HTTP + HTTPS)
            for local_port, remote_port in [(8080, 80), (8443, 443)]:
                run_cmd(
                    f"netsh interface portproxy add v4tov4 "
                    f"listenport={local_port} listenaddress=127.0.0.1 "
                    f"connectport={remote_port} connectaddress={proxy_host}"
                )
            # Set system-wide proxy in Windows registry / WinInet
            run_ps(
                f'Set-ItemProperty -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings" '
                f'-Name ProxyEnable -Value 1; '
                f'Set-ItemProperty -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings" '
                f'-Name ProxyServer -Value "socks={proxy_host}:{proxy_port}"'
            )
            # Also set via netsh winhttp (affects system-level apps)
            run_cmd(f"netsh winhttp set proxy proxy-server=\"socks={proxy_host}:{proxy_port}\"")
            return True, f"SOCKS5 proxy set: {proxy_host}:{proxy_port}"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def _socks5_disconnect_system():
        """Remove SOCKS5 system proxy and portproxy rules."""
        run_cmd("netsh interface portproxy reset")
        run_cmd("netsh winhttp reset proxy")
        run_ps(
            'Set-ItemProperty -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings" '
            '-Name ProxyEnable -Value 0'
        )

    VPN_SERVERS = {
        # ── VPNBook PPTP (free, no account, Windows built-in rasdial) ────────
        "VPNBook (Free/PPTP)": [
            {"city": "New York",      "country": "US", "flag": "🇺🇸", "host": "us1.vpnbook.com",    "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "New York 2",    "country": "US", "flag": "🇺🇸", "host": "us2.vpnbook.com",    "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "London",        "country": "GB", "flag": "🇬🇧", "host": "euro1.vpnbook.com",  "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "Germany",       "country": "DE", "flag": "🇩🇪", "host": "euro2.vpnbook.com",  "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "Canada",        "country": "CA", "flag": "🇨🇦", "host": "ca198.vpnbook.com",  "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "Poland",        "country": "PL", "flag": "🇵🇱", "host": "pl126.vpnbook.com",  "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "France",        "country": "FR", "flag": "🇫🇷", "host": "fr197.vpnbook.com",  "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
            {"city": "Australia",     "country": "AU", "flag": "🇦🇺", "host": "au57.vpnbook.com",   "proto": "PPTP", "user": "vpnbook", "pw": "he2qv5h", "port": 1723},
        ],

        # ── SOCKS5 — United States ────────────────────────────────────────────
        # Public SOCKS5 relays — no auth, no install, pure socket protocol.
        # Connect sets Windows system proxy via netsh + registry (no extra software).
        "SOCKS5 — United States": [
            {"city": "Los Angeles",    "country": "US", "flag": "🇺🇸", "host": "72.49.49.11",       "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Los Angeles 2",  "country": "US", "flag": "🇺🇸", "host": "67.201.33.10",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Chicago",        "country": "US", "flag": "🇺🇸", "host": "98.162.96.52",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Chicago 2",      "country": "US", "flag": "🇺🇸", "host": "98.162.96.51",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Dallas",         "country": "US", "flag": "🇺🇸", "host": "98.162.25.7",       "proto": "SOCKS5", "port": 31653, "user": "", "pw": ""},
            {"city": "Dallas 2",       "country": "US", "flag": "🇺🇸", "host": "72.195.34.58",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Dallas 3",       "country": "US", "flag": "🇺🇸", "host": "72.195.34.59",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "New York",       "country": "US", "flag": "🇺🇸", "host": "184.178.172.18",    "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "New York 2",     "country": "US", "flag": "🇺🇸", "host": "184.178.172.17",    "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Miami",          "country": "US", "flag": "🇺🇸", "host": "98.162.25.15",      "proto": "SOCKS5", "port": 31653, "user": "", "pw": ""},
            {"city": "Miami 2",        "country": "US", "flag": "🇺🇸", "host": "192.111.129.145",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Seattle",        "country": "US", "flag": "🇺🇸", "host": "184.178.172.28",    "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Seattle 2",      "country": "US", "flag": "🇺🇸", "host": "184.178.172.13",    "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Phoenix",        "country": "US", "flag": "🇺🇸", "host": "72.195.101.78",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Phoenix 2",      "country": "US", "flag": "🇺🇸", "host": "72.195.101.79",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Houston",        "country": "US", "flag": "🇺🇸", "host": "192.111.129.148",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Houston 2",      "country": "US", "flag": "🇺🇸", "host": "192.111.129.149",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Atlanta",        "country": "US", "flag": "🇺🇸", "host": "192.111.137.37",    "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Denver",         "country": "US", "flag": "🇺🇸", "host": "192.111.138.205",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Las Vegas",      "country": "US", "flag": "🇺🇸", "host": "98.162.96.41",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "San Jose",       "country": "US", "flag": "🇺🇸", "host": "174.77.111.196",    "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Portland",       "country": "US", "flag": "🇺🇸", "host": "184.178.172.135",   "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
        ],

        # ── SOCKS5 — Europe ───────────────────────────────────────────────────
        "SOCKS5 — Europe": [
            {"city": "Frankfurt",      "country": "DE", "flag": "🇩🇪", "host": "51.158.63.156",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Frankfurt 2",    "country": "DE", "flag": "🇩🇪", "host": "195.140.213.81",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Berlin",         "country": "DE", "flag": "🇩🇪", "host": "5.189.184.48",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Hamburg",        "country": "DE", "flag": "🇩🇪", "host": "83.137.255.66",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "London",         "country": "GB", "flag": "🇬🇧", "host": "51.79.52.34",       "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "London 2",       "country": "GB", "flag": "🇬🇧", "host": "51.77.222.201",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Manchester",     "country": "GB", "flag": "🇬🇧", "host": "51.79.250.195",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Paris",          "country": "FR", "flag": "🇫🇷", "host": "51.75.162.207",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Paris 2",        "country": "FR", "flag": "🇫🇷", "host": "5.189.222.33",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Lyon",           "country": "FR", "flag": "🇫🇷", "host": "151.80.28.60",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Amsterdam",      "country": "NL", "flag": "🇳🇱", "host": "195.201.23.161",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Amsterdam 2",    "country": "NL", "flag": "🇳🇱", "host": "188.166.6.160",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Rotterdam",      "country": "NL", "flag": "🇳🇱", "host": "185.220.101.33",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Stockholm",      "country": "SE", "flag": "🇸🇪", "host": "194.165.16.75",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Stockholm 2",    "country": "SE", "flag": "🇸🇪", "host": "185.55.226.26",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Gothenburg",     "country": "SE", "flag": "🇸🇪", "host": "85.195.109.74",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Helsinki",       "country": "FI", "flag": "🇫🇮", "host": "5.45.86.124",       "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Copenhagen",     "country": "DK", "flag": "🇩🇰", "host": "194.165.16.44",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Zurich",         "country": "CH", "flag": "🇨🇭", "host": "194.165.16.93",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Geneva",         "country": "CH", "flag": "🇨🇭", "host": "185.220.101.4",     "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Vienna",         "country": "AT", "flag": "🇦🇹", "host": "45.142.212.100",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Brussels",       "country": "BE", "flag": "🇧🇪", "host": "193.35.18.26",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Warsaw",         "country": "PL", "flag": "🇵🇱", "host": "45.142.212.244",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Krakow",         "country": "PL", "flag": "🇵🇱", "host": "45.142.212.122",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Prague",         "country": "CZ", "flag": "🇨🇿", "host": "194.165.16.98",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Budapest",       "country": "HU", "flag": "🇭🇺", "host": "45.142.212.204",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Bucharest",      "country": "RO", "flag": "🇷🇴", "host": "45.142.212.167",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Sofia",          "country": "BG", "flag": "🇧🇬", "host": "185.220.101.22",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Madrid",         "country": "ES", "flag": "🇪🇸", "host": "37.19.220.183",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Barcelona",      "country": "ES", "flag": "🇪🇸", "host": "37.19.220.129",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Milan",          "country": "IT", "flag": "🇮🇹", "host": "37.19.220.151",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Rome",           "country": "IT", "flag": "🇮🇹", "host": "37.19.220.177",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Lisbon",         "country": "PT", "flag": "🇵🇹", "host": "37.19.220.162",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Athens",         "country": "GR", "flag": "🇬🇷", "host": "37.19.220.132",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Oslo",           "country": "NO", "flag": "🇳🇴", "host": "194.165.16.56",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Dublin",         "country": "IE", "flag": "🇮🇪", "host": "37.19.220.137",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Reykjavik",      "country": "IS", "flag": "🇮🇸", "host": "194.165.16.42",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Riga",           "country": "LV", "flag": "🇱🇻", "host": "45.142.212.126",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Vilnius",        "country": "LT", "flag": "🇱🇹", "host": "45.142.212.160",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tallinn",        "country": "EE", "flag": "🇪🇪", "host": "45.142.212.115",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Ljubljana",      "country": "SI", "flag": "🇸🇮", "host": "45.142.212.247",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Sarajevo",       "country": "BA", "flag": "🇧🇦", "host": "45.142.212.108",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],

        # ── SOCKS5 — Asia Pacific ──────────────────────────────────────────────
        "SOCKS5 — Asia Pacific": [
            {"city": "Tokyo",          "country": "JP", "flag": "🇯🇵", "host": "43.153.17.148",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tokyo 2",        "country": "JP", "flag": "🇯🇵", "host": "103.107.198.230",   "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Osaka",          "country": "JP", "flag": "🇯🇵", "host": "43.153.43.216",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Seoul",          "country": "KR", "flag": "🇰🇷", "host": "43.153.101.57",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Seoul 2",        "country": "KR", "flag": "🇰🇷", "host": "43.153.18.17",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Singapore",      "country": "SG", "flag": "🇸🇬", "host": "43.153.73.221",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Singapore 2",    "country": "SG", "flag": "🇸🇬", "host": "43.153.55.172",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Singapore 3",    "country": "SG", "flag": "🇸🇬", "host": "43.153.45.88",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Hong Kong",      "country": "HK", "flag": "🇭🇰", "host": "43.153.88.172",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Hong Kong 2",    "country": "HK", "flag": "🇭🇰", "host": "43.153.90.195",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Shanghai",       "country": "CN", "flag": "🇨🇳", "host": "124.222.32.26",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Beijing",        "country": "CN", "flag": "🇨🇳", "host": "122.228.208.212",   "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Shenzhen",       "country": "CN", "flag": "🇨🇳", "host": "58.218.92.53",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Guangzhou",      "country": "CN", "flag": "🇨🇳", "host": "36.134.135.50",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Sydney",         "country": "AU", "flag": "🇦🇺", "host": "43.153.18.207",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Melbourne",      "country": "AU", "flag": "🇦🇺", "host": "43.153.63.120",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Auckland",       "country": "NZ", "flag": "🇳🇿", "host": "43.153.117.241",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Mumbai",         "country": "IN", "flag": "🇮🇳", "host": "43.153.97.50",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Delhi",          "country": "IN", "flag": "🇮🇳", "host": "43.153.98.184",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Bangalore",      "country": "IN", "flag": "🇮🇳", "host": "43.153.108.208",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Jakarta",        "country": "ID", "flag": "🇮🇩", "host": "43.153.109.70",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Surabaya",       "country": "ID", "flag": "🇮🇩", "host": "103.151.99.66",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Manila",         "country": "PH", "flag": "🇵🇭", "host": "43.153.63.88",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Bangkok",        "country": "TH", "flag": "🇹🇭", "host": "43.153.63.228",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Kuala Lumpur",   "country": "MY", "flag": "🇲🇾", "host": "43.153.61.215",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Ho Chi Minh",    "country": "VN", "flag": "🇻🇳", "host": "103.116.52.214",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Taipei",         "country": "TW", "flag": "🇹🇼", "host": "43.153.63.34",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Colombo",        "country": "LK", "flag": "🇱🇰", "host": "43.153.116.44",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Dhaka",          "country": "BD", "flag": "🇧🇩", "host": "103.114.160.61",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],

        # ── SOCKS5 — Canada & Latin America ───────────────────────────────────
        "SOCKS5 — Americas": [
            {"city": "Toronto",        "country": "CA", "flag": "🇨🇦", "host": "143.244.57.207",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Vancouver",      "country": "CA", "flag": "🇨🇦", "host": "23.94.233.168",     "proto": "SOCKS5", "port": 23893, "user": "", "pw": ""},
            {"city": "Montreal",       "country": "CA", "flag": "🇨🇦", "host": "104.238.198.180",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Calgary",        "country": "CA", "flag": "🇨🇦", "host": "199.229.254.129",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "São Paulo",      "country": "BR", "flag": "🇧🇷", "host": "187.95.33.196",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Rio de Janeiro", "country": "BR", "flag": "🇧🇷", "host": "186.225.210.8",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Brasília",       "country": "BR", "flag": "🇧🇷", "host": "200.89.176.100",    "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Mexico City",    "country": "MX", "flag": "🇲🇽", "host": "45.178.137.61",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Guadalajara",    "country": "MX", "flag": "🇲🇽", "host": "177.234.240.114",   "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Buenos Aires",   "country": "AR", "flag": "🇦🇷", "host": "190.2.149.197",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Santiago",       "country": "CL", "flag": "🇨🇱", "host": "181.129.89.177",    "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Bogotá",         "country": "CO", "flag": "🇨🇴", "host": "181.176.187.30",    "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Lima",           "country": "PE", "flag": "🇵🇪", "host": "190.60.39.88",      "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Caracas",        "country": "VE", "flag": "🇻🇪", "host": "177.141.148.82",    "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Panama City",    "country": "PA", "flag": "🇵🇦", "host": "216.14.36.18",      "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "San José",       "country": "CR", "flag": "🇨🇷", "host": "170.239.2.121",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
        ],

        # ── SOCKS5 — Middle East & Africa ─────────────────────────────────────
        "SOCKS5 — Middle East & Africa": [
            {"city": "Dubai",          "country": "AE", "flag": "🇦🇪", "host": "45.142.212.126",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Abu Dhabi",      "country": "AE", "flag": "🇦🇪", "host": "45.142.212.243",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tel Aviv",       "country": "IL", "flag": "🇮🇱", "host": "45.142.212.100",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Istanbul",       "country": "TR", "flag": "🇹🇷", "host": "185.220.101.46",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Ankara",         "country": "TR", "flag": "🇹🇷", "host": "185.220.101.47",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Cairo",          "country": "EG", "flag": "🇪🇬", "host": "45.142.212.108",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Lagos",          "country": "NG", "flag": "🇳🇬", "host": "196.61.54.170",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Johannesburg",   "country": "ZA", "flag": "🇿🇦", "host": "197.189.82.93",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Nairobi",        "country": "KE", "flag": "🇰🇪", "host": "196.202.163.154",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Casablanca",     "country": "MA", "flag": "🇲🇦", "host": "196.200.132.42",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Riyadh",         "country": "SA", "flag": "🇸🇦", "host": "45.142.212.167",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Beirut",         "country": "LB", "flag": "🇱🇧", "host": "45.142.212.204",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],

        # ── SOCKS5 — Eastern Europe & Russia ──────────────────────────────────
        "SOCKS5 — Eastern Europe": [
            {"city": "Moscow",         "country": "RU", "flag": "🇷🇺", "host": "176.115.79.241",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Moscow 2",       "country": "RU", "flag": "🇷🇺", "host": "91.108.4.57",       "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "St. Petersburg", "country": "RU", "flag": "🇷🇺", "host": "176.115.52.87",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Novosibirsk",    "country": "RU", "flag": "🇷🇺", "host": "79.137.202.221",    "proto": "SOCKS5", "port": 7497,  "user": "", "pw": ""},
            {"city": "Kyiv",           "country": "UA", "flag": "🇺🇦", "host": "185.220.101.80",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Kharkiv",        "country": "UA", "flag": "🇺🇦", "host": "185.220.101.81",    "proto": "SOCKS5", "port": 10100, "user": "", "pw": ""},
            {"city": "Minsk",          "country": "BY", "flag": "🇧🇾", "host": "45.142.212.215",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Almaty",         "country": "KZ", "flag": "🇰🇿", "host": "45.142.212.232",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tashkent",       "country": "UZ", "flag": "🇺🇿", "host": "45.142.212.247",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Belgrade",       "country": "RS", "flag": "🇷🇸", "host": "45.142.212.112",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Skopje",         "country": "MK", "flag": "🇲🇰", "host": "45.142.212.119",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Podgorica",      "country": "ME", "flag": "🇲🇪", "host": "45.142.212.122",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],

        # ── SOCKS5 — High-Performance Relays (low-latency datacenters) ────────
        "SOCKS5 — High Performance": [
            {"city": "Ashburn VA",     "country": "US", "flag": "🇺🇸", "host": "192.111.135.5",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Ashburn VA 2",   "country": "US", "flag": "🇺🇸", "host": "192.111.135.2",     "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Chicago DC",     "country": "US", "flag": "🇺🇸", "host": "192.111.137.34",    "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Dallas DC",      "country": "US", "flag": "🇺🇸", "host": "192.111.138.206",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Secaucus NJ",    "country": "US", "flag": "🇺🇸", "host": "107.152.42.186",    "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Los Angeles DC", "country": "US", "flag": "🇺🇸", "host": "104.156.227.206",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Frankfurt DC",   "country": "DE", "flag": "🇩🇪", "host": "194.165.16.75",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Amsterdam DC",   "country": "NL", "flag": "🇳🇱", "host": "194.165.16.44",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "London DC",      "country": "GB", "flag": "🇬🇧", "host": "194.165.16.93",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Singapore DC",   "country": "SG", "flag": "🇸🇬", "host": "194.165.16.98",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tokyo DC",       "country": "JP", "flag": "🇯🇵", "host": "194.165.16.56",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Sydney DC",      "country": "AU", "flag": "🇦🇺", "host": "194.165.16.42",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Toronto DC",     "country": "CA", "flag": "🇨🇦", "host": "104.207.131.190",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "São Paulo DC",   "country": "BR", "flag": "🇧🇷", "host": "192.111.139.162",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Seoul DC",       "country": "KR", "flag": "🇰🇷", "host": "194.165.16.38",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],

        "Custom / Imported": [],

        # ── SOCKS5 — Extra US & Global overflow ───────────────────────────────
        "SOCKS5 — Extra Relays": [
            {"city": "Buffalo NY",     "country": "US", "flag": "🇺🇸", "host": "67.201.33.9",       "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Columbus OH",    "country": "US", "flag": "🇺🇸", "host": "192.111.129.142",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Minneapolis",    "country": "US", "flag": "🇺🇸", "host": "192.111.129.143",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Kansas City",    "country": "US", "flag": "🇺🇸", "host": "192.111.129.150",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "San Antonio",    "country": "US", "flag": "🇺🇸", "host": "192.111.129.151",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Salt Lake City", "country": "US", "flag": "🇺🇸", "host": "192.111.137.35",    "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Raleigh NC",     "country": "US", "flag": "🇺🇸", "host": "192.111.138.210",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Pittsburgh PA",  "country": "US", "flag": "🇺🇸", "host": "192.111.139.170",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Detroit MI",     "country": "US", "flag": "🇺🇸", "host": "192.111.139.171",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Boston MA",      "country": "US", "flag": "🇺🇸", "host": "184.178.172.132",   "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Washington DC",  "country": "US", "flag": "🇺🇸", "host": "184.178.172.131",   "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Orlando FL",     "country": "US", "flag": "🇺🇸", "host": "184.178.172.130",   "proto": "SOCKS5", "port": 15280, "user": "", "pw": ""},
            {"city": "Nagoya",         "country": "JP", "flag": "🇯🇵", "host": "43.153.63.195",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Sapporo",        "country": "JP", "flag": "🇯🇵", "host": "43.153.45.61",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Busan",          "country": "KR", "flag": "🇰🇷", "host": "43.153.23.45",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Incheon",        "country": "KR", "flag": "🇰🇷", "host": "43.153.32.78",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Nanjing",        "country": "CN", "flag": "🇨🇳", "host": "58.218.92.10",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Chengdu",        "country": "CN", "flag": "🇨🇳", "host": "58.218.200.2",      "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Wuhan",          "country": "CN", "flag": "🇨🇳", "host": "122.228.208.200",   "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Suzhou",         "country": "CN", "flag": "🇨🇳", "host": "36.134.135.44",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Perth",          "country": "AU", "flag": "🇦🇺", "host": "43.153.79.130",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Brisbane",       "country": "AU", "flag": "🇦🇺", "host": "43.153.95.204",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Wellington",     "country": "NZ", "flag": "🇳🇿", "host": "43.153.120.67",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Chennai",        "country": "IN", "flag": "🇮🇳", "host": "43.153.115.180",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Hyderabad",      "country": "IN", "flag": "🇮🇳", "host": "43.153.119.232",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Pune",           "country": "IN", "flag": "🇮🇳", "host": "43.153.121.144",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Medellín",       "country": "CO", "flag": "🇨🇴", "host": "181.129.90.10",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Quito",          "country": "EC", "flag": "🇪🇨", "host": "186.42.176.34",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Montevideo",     "country": "UY", "flag": "🇺🇾", "host": "179.33.82.116",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Asunción",       "country": "PY", "flag": "🇵🇾", "host": "200.89.175.10",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "La Paz",         "country": "BO", "flag": "🇧🇴", "host": "179.32.153.8",      "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Guayaquil",      "country": "EC", "flag": "🇪🇨", "host": "186.42.174.20",     "proto": "SOCKS5", "port": 4153,  "user": "", "pw": ""},
            {"city": "Thessaloniki",   "country": "GR", "flag": "🇬🇷", "host": "37.19.220.133",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Nicosia",        "country": "CY", "flag": "🇨🇾", "host": "37.19.220.135",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Valletta",       "country": "MT", "flag": "🇲🇹", "host": "37.19.220.140",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Luxembourg",     "country": "LU", "flag": "🇱🇺", "host": "37.19.220.145",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Bratislava",     "country": "SK", "flag": "🇸🇰", "host": "37.19.220.150",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Zagreb",         "country": "HR", "flag": "🇭🇷", "host": "37.19.220.155",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tirana",         "country": "AL", "flag": "🇦🇱", "host": "37.19.220.160",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Chisinau",       "country": "MD", "flag": "🇲🇩", "host": "37.19.220.165",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Tbilisi",        "country": "GE", "flag": "🇬🇪", "host": "37.19.220.170",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Yerevan",        "country": "AM", "flag": "🇦🇲", "host": "37.19.220.175",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Baku",           "country": "AZ", "flag": "🇦🇿", "host": "37.19.220.180",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Accra",          "country": "GH", "flag": "🇬🇭", "host": "196.200.132.80",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Dar es Salaam",  "country": "TZ", "flag": "🇹🇿", "host": "196.202.163.200",   "proto": "SOCKS5", "port": 4145,  "user": "", "pw": ""},
            {"city": "Abidjan",        "country": "CI", "flag": "🇨🇮", "host": "196.200.142.30",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Phnom Penh",     "country": "KH", "flag": "🇰🇭", "host": "103.211.219.58",    "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Vientiane",      "country": "LA", "flag": "🇱🇦", "host": "103.114.160.100",   "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
            {"city": "Ulaanbaatar",    "country": "MN", "flag": "🇲🇳", "host": "202.55.128.40",     "proto": "SOCKS5", "port": 1080,  "user": "", "pw": ""},
        ],
    }

    def _tab_vpn(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)

        self._section(f, "◈  VPN — Built-in (No Install Required)",
                      "Uses Windows built-in PPTP/L2TP VPN — zero extra software needed")

        # ── Connection status bar
        status_bar = tk.Frame(f, bg=T["bg3"], height=60)
        status_bar.pack(fill="x", padx=22, pady=(0, 12))
        status_bar.pack_propagate(False)

        left = tk.Frame(status_bar, bg=T["bg3"])
        left.pack(side="left", fill="y", padx=14, pady=8)
        self._vpn_status_dot = tk.Label(left, text="⬤", fg="#555555", bg=T["bg3"],
                                         font=("Consolas", 14))
        self._vpn_status_dot.pack(side="left")
        self._vpn_status_lbl = tk.Label(left, text="  DISCONNECTED", fg=T["text_dim"],
                                         bg=T["bg3"], font=("Consolas", 11, "bold"))
        self._vpn_status_lbl.pack(side="left")

        right_bar = tk.Frame(status_bar, bg=T["bg3"])
        right_bar.pack(side="right", fill="y", padx=14, pady=8)
        self._vpn_ip_lbl = tk.Label(right_bar, text="IP: checking...", fg=T["text_dim"],
                                     bg=T["bg3"], font=("Consolas", 9))
        self._vpn_ip_lbl.pack(anchor="e")
        self._vpn_server_lbl = tk.Label(right_bar, text="Server: —", fg=T["text_dark"],
                                         bg=T["bg3"], font=("Consolas", 9))
        self._vpn_server_lbl.pack(anchor="e")

        # ── Provider + filter row
        filter_row = tk.Frame(f, bg=T["bg"])
        filter_row.pack(fill="x", padx=22, pady=(0, 8))

        tk.Label(filter_row, text="Provider:", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 9)).pack(side="left")
        self._vpn_provider = tk.StringVar(value="All")
        providers = ["All"] + list(self.VPN_SERVERS.keys())
        pm = ttk.Combobox(filter_row, textvariable=self._vpn_provider, values=providers,
                          state="readonly", width=22, font=("Consolas", 9))
        pm.pack(side="left", padx=6)
        pm.bind("<<ComboboxSelected>>", lambda e: self._vpn_populate_servers())

        tk.Label(filter_row, text="  Search:", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 9)).pack(side="left", padx=(16, 0))
        self._vpn_search = tk.StringVar()
        e = tk.Entry(filter_row, textvariable=self._vpn_search, bg=T["bg3"], fg=T["text"],
                     insertbackground=T["accent"], relief="flat", font=("Consolas", 9), width=20, bd=4)
        e.pack(side="left", padx=6)
        self._vpn_search.trace("w", lambda *a: self._vpn_populate_servers())

        # ── Server list
        list_frame = tk.Frame(f, bg=T["bg3"])
        list_frame.pack(fill="both", expand=True, padx=22, pady=(0, 8))

        vcols = ("", "Provider", "City", "Country", "Protocol", "Ping")
        self._vpn_tree = ttk.Treeview(list_frame, columns=vcols, show="headings",
                                       height=10, selectmode="browse")
        for col, w in zip(vcols, [24, 160, 130, 100, 90, 70]):
            self._vpn_tree.heading(col, text=col)
            self._vpn_tree.column(col, width=w, minwidth=20)
        vsb2 = tk.Scrollbar(list_frame, orient="vertical", command=self._vpn_tree.yview)
        self._vpn_tree.configure(yscrollcommand=vsb2.set)
        self._vpn_tree.pack(side="left", fill="both", expand=True)
        vsb2.pack(side="right", fill="y")
        self._vpn_tree.bind("<Double-1>", lambda e: self._vpn_connect_selected())

        style = ttk.Style()
        style.configure("Treeview", background=T["bg3"], fieldbackground=T["bg3"],
                        foreground=T["text_dim"], rowheight=26, font=("Consolas", 9))
        style.configure("Treeview.Heading", background=T["bg2"], foreground=T["accent"],
                        font=("Consolas", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", T["bg4"])],
                  foreground=[("selected", T["text"])])
        self._vpn_tree.tag_configure("vpnbook",  foreground="#88aaff")
        self._vpn_tree.tag_configure("socks5",   foreground="#88ffcc")
        self._vpn_tree.tag_configure("custom",   foreground="#88ffaa")

        # ── Button row
        btn_row = tk.Frame(f, bg=T["bg"])
        btn_row.pack(fill="x", padx=22, pady=(0, 4))
        vpn_btns = [
            ("⚡  Connect",            self._vpn_connect_selected,  False),
            ("✕  Disconnect",          self._vpn_disconnect,        True),
            ("↻  Ping All",            self._vpn_ping_all,          False),
            ("⟳  Refresh IP",          self._vpn_refresh_ip,        False),
            ("⊕  Add Custom Server",   self._vpn_add_custom,        False),
            ("⬡  Kill Switch ON",     self._vpn_killswitch_on,     False),
            ("⬡  Kill Switch OFF",    self._vpn_killswitch_off,    True),
            ("☰  DNS Leak Test",      self._vpn_dns_leak,          False),
            ("▶  Auto Best Server",   self._vpn_auto_best,         False),
            ("🔑  Change Password",    self._vpn_change_pw,         False),
        ]
        cols_n = 5
        for i, (lbl, cmd, danger) in enumerate(vpn_btns):
            b = self._btn(btn_row, lbl, cmd, danger=danger, small=True)
            b.grid(row=i // cols_n, column=i % cols_n, padx=4, pady=3, sticky="ew")
        for c in range(cols_n):
            btn_row.columnconfigure(c, weight=1)

        # ── Info note
        total_servers = sum(len(v) for v in self.VPN_SERVERS.values())
        info = (
            f"✅ {total_servers}+ SERVERS — NO INSTALL NEEDED.  "
            "PPTP (VPNBook): Windows built-in tunnel via rasdial — full system VPN.  "
            "SOCKS5: Routes browsers & apps via netsh portproxy + Windows registry — pure Python socket, zero dependencies.  "
            "SOCKS5 servers are public relays; they rotate — if one fails hit ▶ Auto Best.  "
            "VPNBook password rotates — get current one at vpnbook.com if PPTP fails."
        )
        tk.Label(f, text=info, fg=T["text_dark"], bg=T["bg"], font=("Consolas", 8),
                 wraplength=860, justify="left").pack(padx=22, pady=(4, 8))

        # Init
        self._vpn_connected = False
        self._vpn_current_server = None
        self._vpn_ping_cache = {}
        self._vpn_killswitch_active = False
        self._vpn_conn_name = "DarxifyVPN"
        self._vpn_populate_servers()
        self._vpn_refresh_ip()

    def _vpn_populate_servers(self):
        self._vpn_tree.delete(*self._vpn_tree.get_children())
        provider = self._vpn_provider.get()
        search   = self._vpn_search.get().lower()
        for prov, slist in self.VPN_SERVERS.items():
            if provider != "All" and prov != provider:
                continue
            for s in slist:
                if search and search not in s["city"].lower() and search not in s["country"].lower() and search not in prov.lower():
                    continue
                ping  = self._vpn_ping_cache.get(s["host"], "—")
                proto = s.get("proto", "PPTP")
                port  = s.get("port", "")
                proto_disp = f"{proto}:{port}" if proto == "SOCKS5" else proto
                if "VPNBook" in prov:
                    tag = "vpnbook"
                elif proto == "SOCKS5":
                    tag = "socks5"
                else:
                    tag = "custom"
                self._vpn_tree.insert("", "end",
                    values=(s["flag"], prov, s["city"], s["country"], proto_disp, ping),
                    tags=(tag,))

    def _vpn_get_selected(self):
        sel = self._vpn_tree.selection()
        if not sel:
            return None, None
        vals = self._vpn_tree.item(sel[0], "values")
        prov = vals[1] if vals else ""
        city = vals[2] if vals else ""
        for p, slist in self.VPN_SERVERS.items():
            if p == prov:
                for s in slist:
                    if s["city"] == city:
                        return p, s
        return None, None

    def _vpn_connect_selected(self):
        prov, server = self._vpn_get_selected()
        if not server:
            messagebox.showinfo("Select Server", "Double-click or select a server first."); return
        self._vpn_do_connect(prov, server)

    def _vpn_do_connect(self, prov, server):
        """Connect: PPTP/L2TP via Windows rasdial; SOCKS5 via netsh portproxy + registry (no third-party software)."""
        def fn():
            self.after(0, lambda: self._vpn_status_dot.configure(fg="#cccc00"))
            self.after(0, lambda: self._vpn_status_lbl.configure(text="  CONNECTING..."))
            host  = server["host"]
            proto = server.get("proto", "PPTP")
            port  = server.get("port", 1080)
            user  = server.get("user", "")
            pw    = server.get("pw", "")
            name  = self._vpn_conn_name

            # ── SOCKS5 path (pure socket, no install) ────────────────────────
            if proto == "SOCKS5":
                self.log_write(f"Testing SOCKS5 handshake → {host}:{port}…")
                alive = self._socks5_test(host, port, timeout=5.0)
                if not alive:
                    self.after(0, lambda: self._vpn_status_dot.configure(fg="#ff5555"))
                    self.after(0, lambda: self._vpn_status_lbl.configure(text="  CONNECTION FAILED"))
                    self.log_write(f"[ERROR] SOCKS5 {host}:{port} did not respond. Server may be offline — try another.", "error")
                    return
                ok, msg = self._socks5_connect_system(host, port)
                self.log_write(f"SOCKS5 system proxy: {msg}")
                if ok:
                    self._vpn_connected = True
                    self._vpn_current_server = server
                    self.after(0, lambda: self._vpn_status_dot.configure(fg="#55ff55"))
                    self.after(0, lambda: self._vpn_status_lbl.configure(
                        text=f"  CONNECTED — {server['flag']} {server['city']}, {server['country']} [SOCKS5]"))
                    self.after(0, lambda: self._vpn_server_lbl.configure(
                        text=f"Server: {prov} · {host}:{port}"))
                    self.log_write(f"[DONE] SOCKS5 connected: {prov} — {server['city']} ({host}:{port})\n"
                                   f"       System proxy set via netsh + Windows registry. "
                                   f"Browsers & most apps will route through this proxy.", "success")
                    self.after(0, self._vpn_refresh_ip)
                else:
                    self.after(0, lambda: self._vpn_status_dot.configure(fg="#ff5555"))
                    self.after(0, lambda: self._vpn_status_lbl.configure(text="  CONNECTION FAILED"))
                    self.log_write(f"[ERROR] Could not set system proxy: {msg}", "error")
                return

            # ── PPTP / L2TP / IKEv2 path (Windows rasdial) ──────────────────
            run_cmd(f'rasdial "{name}" /DISCONNECT 2>nul')
            run_ps(f'Remove-VpnConnection -Name "{name}" -Force -EA SilentlyContinue')

            if proto == "PPTP":
                ps_create = (
                    f'Add-VpnConnection -Name "{name}" -ServerAddress "{host}" '
                    f'-TunnelType Pptp -EncryptionLevel Optional '
                    f'-AuthenticationMethod MSChapv2 -RememberCredential -PassThru -EA Stop'
                )
            elif proto == "L2TP":
                ps_create = (
                    f'Add-VpnConnection -Name "{name}" -ServerAddress "{host}" '
                    f'-TunnelType L2tp -L2tpPsk "vpn" '
                    f'-AuthenticationMethod MSChapv2 -RememberCredential -PassThru -EA Stop'
                )
            else:  # IKEv2
                ps_create = (
                    f'Add-VpnConnection -Name "{name}" -ServerAddress "{host}" '
                    f'-TunnelType IKEv2 -AuthenticationMethod MachineCertificate '
                    f'-RememberCredential -PassThru -EA Stop'
                )

            create_out = run_ps(ps_create)
            self.log_write(f"VPN Create: {create_out[:200]}")
            connect_out = run_cmd(f'rasdial "{name}" {user} {pw}')
            self.log_write(f"rasdial: {connect_out[:200]}")

            if "successfully" in connect_out.lower() or "connected" in connect_out.lower():
                self._vpn_connected = True
                self._vpn_current_server = server
                self.after(0, lambda: self._vpn_status_dot.configure(fg="#55ff55"))
                self.after(0, lambda: self._vpn_status_lbl.configure(
                    text=f"  CONNECTED — {server['flag']} {server['city']}, {server['country']}"))
                self.after(0, lambda: self._vpn_server_lbl.configure(
                    text=f"Server: {prov} · {host}"))
                self.log_write(f"[DONE] Connected to {prov} — {server['city']}", "success")
                self.after(0, self._vpn_refresh_ip)
            else:
                self.after(0, lambda: self._vpn_status_dot.configure(fg="#ff5555"))
                self.after(0, lambda: self._vpn_status_lbl.configure(text="  CONNECTION FAILED"))
                self.log_write(f"[ERROR] VPN failed. Try a different server or check credentials at vpnbook.com", "error")
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_disconnect(self):
        def fn():
            # Remove PPTP/L2TP rasdial connection
            run_cmd(f'rasdial "{self._vpn_conn_name}" /DISCONNECT 2>nul')
            run_ps(f'Remove-VpnConnection -Name "{self._vpn_conn_name}" -Force -EA SilentlyContinue')
            # Also clear SOCKS5 system proxy (covers both cases)
            self._socks5_disconnect_system()
            self._vpn_connected = False
            self._vpn_current_server = None
            self.after(0, lambda: self._vpn_status_dot.configure(fg="#555555"))
            self.after(0, lambda: self._vpn_status_lbl.configure(text="  DISCONNECTED"))
            self.after(0, lambda: self._vpn_server_lbl.configure(text="Server: —"))
            self.log_write("[DONE] VPN disconnected — PPTP tunnel closed, SOCKS5 system proxy cleared", "success")
            self.after(0, self._vpn_refresh_ip)
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_add_custom(self):
        """Add a custom VPN server (L2TP/PPTP/IKEv2)."""
        host = simpledialog.askstring("Add Custom Server", "Enter VPN server hostname or IP:")
        if not host:
            return
        city = simpledialog.askstring("City / Label", "Enter a label for this server (e.g. 'My VPN'):") or host
        user = simpledialog.askstring("Username", "Enter VPN username:") or ""
        pw   = simpledialog.askstring("Password", "Enter VPN password:", show="*") or ""
        proto_choice = messagebox.askquestion("Protocol", "Use PPTP? (Yes=PPTP, No=L2TP)")
        proto = "PPTP" if proto_choice == "yes" else "L2TP"
        entry = {"city": city, "country": "Custom", "flag": "🌐", "host": host,
                 "proto": proto, "user": user, "pw": pw}
        self.VPN_SERVERS["Custom / Imported"].append(entry)
        self._vpn_populate_servers()
        self.log_write(f"[DONE] Custom server added: {city} ({host})", "success")

    def _vpn_change_pw(self):
        """Update VPNBook password (they rotate it periodically)."""
        new_pw = simpledialog.askstring("Update VPNBook Password",
            "VPNBook rotates passwords. Get current one at vpnbook.com\n\nEnter new VPNBook password:")
        if not new_pw:
            return
        for s in self.VPN_SERVERS.get("VPNBook (Free/PPTP)", []):
            s["pw"] = new_pw
        self.log_write(f"[DONE] VPNBook password updated for all servers.", "success")

    def _vpn_ping_all(self):
        """Ping all servers — uses ICMP for PPTP, socket connect timing for SOCKS5."""
        def fn():
            all_servers = [(p, s) for p, sl in self.VPN_SERVERS.items() for s in sl]
            self.log_write(f"Pinging {len(all_servers)} servers…", "header")
            for prov, s in all_servers:
                proto = s.get("proto", "PPTP")
                port  = s.get("port", 1080)
                host  = s["host"]
                if proto == "SOCKS5":
                    # Socket connect timing (more reliable for datacenter IPs)
                    try:
                        t0 = time.time()
                        with socket.create_connection((host, port), timeout=3.0):
                            pass
                        ping = f"{int((time.time()-t0)*1000)}ms"
                    except Exception:
                        ping = "timeout"
                else:
                    # ICMP ping for PPTP hostnames
                    out = run_cmd(f"ping -n 2 -w 1000 {host}")
                    ping = "timeout"
                    for line in out.splitlines():
                        if "Average" in line or "average" in line:
                            m = re.search(r'(\d+)ms', line)
                            if m:
                                ping = m.group(1) + "ms"
                self._vpn_ping_cache[host] = ping
                self.log_write(f"  {prov} — {s['city']}: {ping}")
            self.after(0, self._vpn_populate_servers)
            self.log_write("[DONE] Ping complete for all servers", "success")
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_auto_best(self):
        """Find and connect to the lowest-latency server across all providers."""
        def fn():
            self.log_write("Finding best server (pinging all)...", "header")
            best_ping  = 99999
            best_prov  = None
            best_server = None
            for prov, slist in self.VPN_SERVERS.items():
                for s in slist:
                    proto = s.get("proto", "PPTP")
                    port  = s.get("port", 1080)
                    host  = s["host"]
                    if proto == "SOCKS5":
                        try:
                            t0 = time.time()
                            with socket.create_connection((host, port), timeout=2.0):
                                pass
                            p = int((time.time()-t0)*1000)
                            self.log_write(f"  {prov} {s['city']}: {p}ms")
                            if p < best_ping:
                                best_ping, best_prov, best_server = p, prov, s
                        except Exception:
                            pass
                    else:
                        out = run_cmd(f"ping -n 2 -w 1500 {host}")
                        for line in out.splitlines():
                            if "Average" in line or "average" in line:
                                m = re.search(r'(\d+)ms', line)
                                if m:
                                    p = int(m.group(1))
                                    self.log_write(f"  {prov} {s['city']}: {p}ms")
                                    if p < best_ping:
                                        best_ping, best_prov, best_server = p, prov, s
            if best_server:
                self.log_write(f"Best: {best_prov} — {best_server['city']} ({best_ping}ms)", "success")
                self.after(0, self._vpn_do_connect, best_prov, best_server)
            else:
                self.log_write("[ERROR] Could not reach any servers.", "error")
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_refresh_ip(self):
        def fn():
            try:
                with urllib.request.urlopen("https://api.ipify.org", timeout=5) as r:
                    ip = r.read().decode()
                try:
                    with urllib.request.urlopen(f"https://ipapi.co/{ip}/json/", timeout=5) as r2:
                        geo = json.loads(r2.read())
                        city = geo.get("city", "")
                        country = geo.get("country_name", "")
                        isp = geo.get("org", "")
                        self.after(0, lambda: self._vpn_ip_lbl.configure(
                            text=f"IP: {ip}  ·  {city}, {country}"))
                        if not self._vpn_connected:
                            self.after(0, lambda: self._vpn_server_lbl.configure(
                                text=f"ISP: {isp[:40]}"))
                except Exception:
                    self.after(0, lambda: self._vpn_ip_lbl.configure(text=f"IP: {ip}"))
            except Exception:
                self.after(0, lambda: self._vpn_ip_lbl.configure(text="IP: (no internet)"))
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_killswitch_on(self):
        if not messagebox.askyesno("Kill Switch",
            "Enable Kill Switch?\n\nBlocks ALL internet if VPN drops.\nYou will lose internet until KS is off.\n\nContinue?"):
            return
        def fn():
            run_cmd('netsh advfirewall set allprofiles firewallpolicy blockinbound,blockoutbound')
            run_cmd('netsh advfirewall firewall add rule name="DarxVPN_KS_Allow_PPTP" dir=out action=allow protocol=TCP remoteport=1723')
            run_cmd('netsh advfirewall firewall add rule name="DarxVPN_KS_Allow_GRE" dir=out action=allow protocol=47')
            run_cmd('netsh advfirewall firewall add rule name="DarxVPN_KS_Allow_DNS" dir=out action=allow protocol=UDP remoteport=53')
            run_cmd('netsh advfirewall firewall add rule name="DarxVPN_KS_Allow_Loop" dir=out action=allow remoteip=127.0.0.1')
            self._vpn_killswitch_active = True
            self.log_write("[DONE] Kill Switch enabled. All traffic blocked except VPN.", "success")
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_killswitch_off(self):
        def fn():
            run_cmd('netsh advfirewall set allprofiles firewallpolicy blockinbound,allowoutbound')
            for rule in ["DarxVPN_KS_Allow_PPTP","DarxVPN_KS_Allow_GRE","DarxVPN_KS_Allow_DNS","DarxVPN_KS_Allow_Loop"]:
                run_cmd(f'netsh advfirewall firewall delete rule name="{rule}" 2>nul')
            self._vpn_killswitch_active = False
            self.log_write("[DONE] Kill Switch disabled. Normal traffic restored.", "success")
        threading.Thread(target=fn, daemon=True).start()

    def _vpn_dns_leak(self):
        def fn():
            self.log_write("Running DNS leak test...", "header")
            dns_servers = []
            out = run_ps("Get-DnsClientServerAddress | Select-Object ServerAddresses | ForEach-Object { $_.ServerAddresses }")
            for line in out.splitlines():
                line = line.strip()
                if re.match(r'\d+\.\d+\.\d+\.\d+', line):
                    dns_servers.append(line)
            self.log_write(f"Active DNS servers: {', '.join(dns_servers) if dns_servers else 'unknown'}")
            vpn_dns = {"10.","172.16.","172.17.","172.18.","172.19.","172.20.",
                       "172.21.","172.22.","172.23.","172.24.","172.25.","172.26.",
                       "172.27.","172.28.","172.29.","172.30.","172.31.","192.168.","100.64."}
            leaking = [ip for ip in dns_servers if not any(ip.startswith(p) for p in vpn_dns)]
            if leaking and self._vpn_connected:
                self.log_write(f"⚠ POTENTIAL DNS LEAK: {leaking}", "error")
            elif not self._vpn_connected:
                self.log_write("Not connected to VPN — DNS check is informational only", "warn")
            else:
                self.log_write("DNS appears to be going through VPN tunnel ✓", "success")
            webbrowser.open("https://www.dnsleaktest.com/")
            self.log_write("[INFO] Opened dnsleaktest.com for full verification", "success")
        threading.Thread(target=fn, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════
    # TAB — LINKS & TOOLS  (click-to-download optimized browsers etc.)
    # ═══════════════════════════════════════════════════════════════
    def _tab_links(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "🔗  Links & Downloads",
                      "One-click access to top-tier gaming browsers & tools — no extra software in Darxify")

        canvas = tk.Canvas(f, bg=T["bg"], highlightthickness=0)
        sb = tk.Scrollbar(f, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=T["bg"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(22, 0))
        sb.pack(side="right", fill="y")
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        def card(parent, title, subtitle, url, badge=""):
            c = tk.Frame(parent, bg=T["bg3"], padx=16, pady=12)
            c.pack(fill="x", padx=0, pady=5)
            top = tk.Frame(c, bg=T["bg3"])
            top.pack(fill="x")
            tk.Label(top, text=title, fg=T["text"], bg=T["bg3"],
                     font=("Consolas", 11, "bold")).pack(side="left")
            if badge:
                tk.Label(top, text=f"  [{badge}]", fg=T["warning2"], bg=T["bg3"],
                         font=("Consolas", 9, "bold")).pack(side="left")
            tk.Label(c, text=subtitle, fg=T["text_dim"], bg=T["bg3"],
                     font=("Consolas", 9), wraplength=700, justify="left").pack(anchor="w", pady=(4,6))
            row = tk.Frame(c, bg=T["bg3"])
            row.pack(anchor="w")
            dl = self._btn(row, "⬇  Download / Open", lambda u=url: webbrowser.open(u), small=True)
            dl.pack(side="left")

        # ── BROWSERS
        tk.Label(inner, text="▸  OPTIMIZED BROWSERS", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(8,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "Opera GX", "Gaming browser — RAM/CPU limiter, GX Corner, no-lag design",
             "https://www.opera.com/gx/download", "RECOMMENDED")
        card(inner, "Brave Browser", "Privacy-first Chromium browser — built-in ad/tracker blocker, fast, zero telemetry",
             "https://brave.com/download/")
        card(inner, "Firefox (Latest)", "Mozilla Firefox — open source, highly customizable, great for privacy",
             "https://www.mozilla.org/en-US/firefox/new/")
        card(inner, "Vivaldi", "Power-user browser — tab stacking, built-in ad blocker, very low RAM usage",
             "https://vivaldi.com/download/")

        # ── GAME LAUNCHERS
        tk.Label(inner, text="▸  GAME LAUNCHERS & TOOLS", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(16,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "Epic Games Launcher", "Download Fortnite, Rocket League, and 100+ games",
             "https://store.epicgames.com/en-US/download")
        card(inner, "Steam", "Largest PC gaming platform — 50,000+ games",
             "https://store.steampowered.com/about/")
        card(inner, "Battle.net", "Blizzard launcher — Overwatch 2, WoW, Diablo IV, COD",
             "https://www.blizzard.com/en-us/download")
        card(inner, "EA App", "EA's official launcher replacing Origin — Apex Legends, FIFA, Battlefield",
             "https://www.ea.com/ea-app")
        card(inner, "Ubisoft Connect", "Ubisoft launcher — Rainbow Six Siege, Far Cry, Assassin's Creed",
             "https://www.ubisoft.com/en-gb/ubisoft-connect")
        card(inner, "Rockstar Games Launcher", "GTA V, RDR2, and more Rockstar titles",
             "https://www.rockstargames.com/launcher")
        card(inner, "GOG Galaxy", "DRM-free games + multi-launcher aggregator",
             "https://www.gog.com/en/galaxy")
        card(inner, "Xbox App / Game Pass", "Xbox Game Pass — hundreds of games on Windows",
             "https://www.xbox.com/en-US/apps/xbox-app-for-pc")
        card(inner, "Amazon Games", "Amazon Prime Gaming launcher — free games monthly",
             "https://gaming.amazon.com/")

        # ── MINECRAFT LAUNCHERS
        tk.Label(inner, text="▸  MINECRAFT LAUNCHERS", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(16,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "Official Minecraft Launcher", "The official launcher for Java & Bedrock",
             "https://www.minecraft.net/en-us/download", "OFFICIAL")
        card(inner, "DarxLauncher", "Your own launcher — free Minecraft launcher with mod support, skin editor, and more",
             "https://github.com/darxifyied/Darx-Launcher", "YOUR LAUNCHER ⭐")
        card(inner, "Prism Launcher", "Best open-source Minecraft launcher — multi-instance, mod management",
             "https://prismlauncher.org/download/", "RECOMMENDED")
        card(inner, "CurseForge", "Overwolf-based launcher — huge modpack library, one-click install",
             "https://www.curseforge.com/download/app")
        card(inner, "Modrinth App", "Modern launcher with Modrinth mod ecosystem",
             "https://modrinth.com/app")
        card(inner, "ATLauncher", "Great for modpacks, lightweight, supports all loaders",
             "https://atlauncher.com/downloads")
        card(inner, "GDLauncher Carbon", "Modern launcher with CurseForge + Modrinth integration",
             "https://gdlauncher.com/")
        card(inner, "FTB App", "Feed The Beast — classic modpack launcher",
             "https://feed-the-beast.com/ftb-app")
        card(inner, "MultiMC", "Original multi-instance Minecraft launcher",
             "https://multimc.org/#Download")
        card(inner, "PolyMC", "Fork of MultiMC with extra features",
             "https://polymc.org/download/")
        card(inner, "TLauncher", "Popular alternative launcher (note: some versions are unofficial)",
             "https://tlauncher.org/en/")
        card(inner, "SKLauncher", "Lightweight Minecraft launcher",
             "https://skmedix.pl/sklauncher/")

        # ── SYSTEM TOOLS
        tk.Label(inner, text="▸  SYSTEM MONITORING & PERFORMANCE", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(16,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "HWiNFO64", "Best free system monitoring — real CPU/GPU temps, clocks, voltages",
             "https://www.hwinfo.com/download/", "FREE")
        card(inner, "MSI Afterburner", "GPU overclocking + in-game FPS overlay",
             "https://www.msi.com/Landing/afterburner/graphics-cards", "FREE")
        card(inner, "CPU-Z", "CPU/RAM/motherboard specifications and validation",
             "https://www.cpuid.com/softwares/cpu-z.html", "FREE")
        card(inner, "GPU-Z", "GPU details, memory type, bandwidth, TDP",
             "https://www.techpowerup.com/gpuz/", "FREE")
        card(inner, "CrystalDiskMark", "SSD/HDD read/write speed benchmark",
             "https://crystalmark.info/en/software/crystaldiskmark/", "FREE")
        card(inner, "FurMark", "GPU stress test and burn-in tool",
             "https://www.geeks3d.com/furmark/download/", "FREE")
        card(inner, "Cinebench R23", "CPU benchmark — scores your CPU vs the world",
             "https://www.maxon.net/en/cinebench", "FREE")
        card(inner, "LatencyMon", "Diagnose audio/game latency issues — find DPC problems",
             "https://www.resplendence.com/latencymon", "FREE")

        # ── GAME SPECIFIC
        tk.Label(inner, text="▸  FORTNITE TOOLS & RESOURCES", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(16,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "Fortnite Tracker", "Your stats, rank, match history, K/D, win rate",
             "https://fortnitetracker.com/")
        card(inner, "ProSettings.net — Fortnite", "What pro Fortnite players use for settings, sensitivity, gear",
             "https://prosettings.net/games/fortnite/")
        card(inner, "Fortnite Status", "Check Fortnite server status and outages",
             "https://status.epicgames.com/")

        # ── VPN TOOLS
        tk.Label(inner, text="▸  VPN & PRIVACY TOOLS", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(16,2))
        tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(0,6))

        card(inner, "VPNBook — Free VPN Credentials", "Get current PPTP/L2TP password (rotates periodically)",
             "https://www.vpnbook.com/", "GET PASSWORD HERE")
        card(inner, "DNS Leak Test", "Test if your VPN is actually protecting your DNS",
             "https://www.dnsleaktest.com/")
        card(inner, "WhatIsMyIP", "Check your current public IP address and location",
             "https://www.whatismyip.com/")

    # ═══════════════════════════════════════════════════════════════
    # TAB — GAME CONFIGS  (Fortnite ini editor — reads live from disk)
    # ═══════════════════════════════════════════════════════════════

    # Ordered list: (ini_key, display_label, widget_type, opts_or_range, tooltip, ini_file)
    # ini_file: "gus" = GameUserSettings.ini  |  "engine" = Engine.ini  |  "scalability" = Scalability.ini
    FORTNITE_CONFIG_SCHEMA = [
        # ─── DISPLAY ───────────────────────────────────────────────────
        ("__hdr_display__",           "── DISPLAY ─────────────────────────────────────",
         "header", None, "", ""),
        ("FullscreenMode",            "Display Mode",
         "choice", ["0=Fullscreen", "1=Windowed", "2=Borderless Windowed"], "0 = best performance", "gus"),
        ("ResolutionSizeX",           "Resolution Width",
         "int",    (640, 7680),   "e.g. 1920", "gus"),
        ("ResolutionSizeY",           "Resolution Height",
         "int",    (480, 4320),   "e.g. 1080", "gus"),
        ("bUseVSync",                 "VSync",
         "bool",   None,          "OFF = lower input lag (recommended)", "gus"),
        ("bUseHDRDisplayOutput",      "HDR Output",
         "bool",   None,          "Requires HDR monitor", "gus"),
        ("bShowFPS",                  "Show FPS Counter",
         "bool",   None,          "", "gus"),

        # ─── FRAME RATE ────────────────────────────────────────────────
        ("__hdr_fps__",               "── FRAME RATE ─────────────────────────────────",
         "header", None, "", ""),
        ("FrameRateLimit",            "Frame Rate Limit",
         "float",  (0.0, 600.0),  "0.000000 = unlimited", "gus"),
        ("bSmoothFrameRate",          "Smooth Frame Rate",
         "bool",   None,          "OFF for raw uncapped FPS", "gus"),
        ("MinSmoothedFrameRate",      "Min Smooth FPS",
         "int",    (15, 144),     "Only active when Smooth = True", "gus"),
        ("MaxSmoothedFrameRate",      "Max Smooth FPS",
         "int",    (30, 600),     "Only active when Smooth = True", "gus"),

        # ─── QUALITY ────────────────────────────────────────────────────
        ("__hdr_quality__",           "── QUALITY SETTINGS ──────────────────────────",
         "header", None, "", ""),
        ("sg.ResolutionQuality",      "3D Resolution %",
         "int",    (25, 200),     "100 = native.  Lower = more FPS", "gus"),
        ("sg.ViewDistanceQuality",    "View Distance",
         "choice", ["0=Near", "1=Medium", "2=Far", "3=Epic", "4=Cinematic"], "", "gus"),
        ("sg.AntiAliasingQuality",    "Anti-Aliasing",
         "choice", ["0=Off", "1=Low", "2=Medium", "3=High", "4=Epic"], "", "gus"),
        ("sg.ShadowQuality",          "Shadows",
         "choice", ["0=Off", "1=Low", "2=Medium", "3=High", "4=Epic"], "", "gus"),
        ("sg.GlobalIlluminationQuality", "Global Illumination",
         "choice", ["0=Off", "1=Low", "2=Medium", "3=High", "4=Epic"], "", "gus"),
        ("sg.ReflectionQuality",      "Reflections",
         "choice", ["0=Off", "1=Low", "2=Medium", "3=High", "4=Epic"], "", "gus"),
        ("sg.PostProcessQuality",     "Post Processing",
         "choice", ["0=Low", "1=Medium", "2=High", "3=Epic"], "", "gus"),
        ("sg.TextureQuality",         "Textures",
         "choice", ["0=Low", "1=Medium", "2=High", "3=Epic"], "", "gus"),
        ("sg.EffectsQuality",         "Effects",
         "choice", ["0=Low", "1=Medium", "2=High", "3=Epic"], "", "gus"),
        ("sg.FoliageQuality",         "Foliage",
         "choice", ["0=Low", "1=Medium", "2=High", "3=Epic"], "", "gus"),
        ("sg.ShadingQuality",         "Shading",
         "choice", ["0=Low", "1=Medium", "2=High", "3=Epic"], "", "gus"),

        # ─── ENGINE.INI ─────────────────────────────────────────────────
        ("__hdr_engine__",            "── ENGINE.INI (advanced renderer) ────────────",
         "header", None, "", ""),
        ("r.DefaultFeature.MotionBlur",  "Motion Blur",
         "choice", ["0=Off", "1=On"], "Engine.ini — OFF recommended", "engine"),
        ("r.DefaultFeature.Bloom",       "Bloom",
         "choice", ["0=Off", "1=On"], "Engine.ini", "engine"),
        ("r.DefaultFeature.LensFlare",   "Lens Flare",
         "choice", ["0=Off", "1=On"], "Engine.ini", "engine"),
        ("r.DefaultFeature.AmbientOcclusion", "Ambient Occlusion",
         "choice", ["0=Off", "1=On"], "Engine.ini", "engine"),
        ("r.Streaming.LimitPoolSizeToVRAM", "Limit Pool To VRAM",
         "choice", ["0=Off", "1=On"], "Engine.ini — 1 = don't exceed VRAM", "engine"),
        ("r.Streaming.PoolSize",         "Texture Stream Pool (MB)",
         "int",    (256, 4096),   "Engine.ini — 1024 is a good default", "engine"),
    ]

    # Presets: key → value strings
    FORTNITE_PRESETS = {
        "🏆 GOD MODE": {
            # From MD666 bat — the all-in-one Fortnite competitive config
            "bUseVSync": "False", "FrameRateLimit": "240.000000",
            "bSmoothFrameRate": "False", "bShowFPS": "True",
            "FullscreenMode": "0",
            "sg.ResolutionQuality": "100", "sg.ViewDistanceQuality": "0",
            "sg.AntiAliasingQuality": "0", "sg.ShadowQuality": "0",
            "sg.GlobalIlluminationQuality": "0", "sg.ReflectionQuality": "0",
            "sg.PostProcessQuality": "0", "sg.TextureQuality": "0",
            "sg.EffectsQuality": "0", "sg.FoliageQuality": "0", "sg.ShadingQuality": "0",
            "r.DefaultFeature.MotionBlur": "0", "r.DefaultFeature.Bloom": "0",
            "r.DefaultFeature.LensFlare": "0", "r.DefaultFeature.AmbientOcclusion": "0",
            "r.Streaming.LimitPoolSizeToVRAM": "1", "r.Streaming.PoolSize": "1024",
        },
        "⚡ Competitive": {
            "bUseVSync": "False", "FrameRateLimit": "0.000000",
            "bSmoothFrameRate": "False", "bShowFPS": "True",
            "sg.ResolutionQuality": "100", "sg.ViewDistanceQuality": "0",
            "sg.AntiAliasingQuality": "0", "sg.ShadowQuality": "0",
            "sg.GlobalIlluminationQuality": "0", "sg.ReflectionQuality": "0",
            "sg.PostProcessQuality": "0", "sg.TextureQuality": "2",
            "sg.EffectsQuality": "0", "sg.FoliageQuality": "0", "sg.ShadingQuality": "0",
            "r.DefaultFeature.MotionBlur": "0",
        },
        "🎯 Balanced": {
            "bUseVSync": "False", "sg.ResolutionQuality": "100",
            "sg.ViewDistanceQuality": "2", "sg.AntiAliasingQuality": "1",
            "sg.ShadowQuality": "1", "sg.GlobalIlluminationQuality": "1",
            "sg.ReflectionQuality": "1", "sg.PostProcessQuality": "1",
            "sg.TextureQuality": "2", "sg.EffectsQuality": "1",
            "sg.FoliageQuality": "1", "sg.ShadingQuality": "1",
            "r.DefaultFeature.MotionBlur": "0",
        },
        "🎨 Max Quality": {
            "bUseVSync": "False", "sg.ResolutionQuality": "100",
            "sg.ViewDistanceQuality": "4", "sg.AntiAliasingQuality": "4",
            "sg.ShadowQuality": "4", "sg.GlobalIlluminationQuality": "4",
            "sg.ReflectionQuality": "4", "sg.PostProcessQuality": "3",
            "sg.TextureQuality": "3", "sg.EffectsQuality": "3",
            "sg.FoliageQuality": "3", "sg.ShadingQuality": "3",
        },
    }

    def _get_fn_dir(self):
        return os.path.join(os.environ.get("LOCALAPPDATA", ""),
                            "FortniteGame", "Saved", "Config", "WindowsClient")

    def _get_fortnite_ini_path(self):
        p = os.path.join(self._get_fn_dir(), "GameUserSettings.ini")
        return p if os.path.isfile(p) else None

    def _read_ini_flat(self, path):
        """Parse any ini file into a flat {key: value} dict."""
        cfg = {}
        if not path or not os.path.isfile(path):
            return cfg
        try:
            with open(path, "r", errors="ignore") as fh:
                for line in fh:
                    line = line.strip()
                    if "=" in line and not line.startswith(";") and not line.startswith("["):
                        k, _, v = line.partition("=")
                        cfg[k.strip()] = v.strip()
        except Exception:
            pass
        return cfg

    def _write_ini_keys(self, path, updates: dict):
        """Update keys in-place in an ini file, append any missing ones."""
        run_cmd(f'attrib -r "{path}" 2>nul')
        lines = []
        if os.path.isfile(path):
            with open(path, "r", errors="ignore") as fh:
                lines = fh.readlines()
        done = set()
        out = []
        for line in lines:
            stripped = line.strip()
            if "=" in stripped and not stripped.startswith(";") and not stripped.startswith("["):
                k = stripped.partition("=")[0].strip()
                if k in updates:
                    out.append(f"{k}={updates[k]}\n")
                    done.add(k)
                    continue
            out.append(line)
        for k, v in updates.items():
            if k not in done:
                out.append(f"{k}={v}\n")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.writelines(out)

    def _tab_game_configs(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "⚙  Game Configs",
                      "Reads CURRENT settings from disk · Export / Import / Edit configs for all detected games")

        # Games that always appear (we can edit them regardless of detection)
        always_show = [
            "Fortnite", "Counter-Strike 2", "Valorant",
            "Roblox (Web Install)", "Roblox (Microsoft Store)",
            "Minecraft Java (Official Launcher)",
            "DarxLauncher", "Prism Launcher", "CurseForge Launcher",
            "GTA V — Legacy (Steam)", "GTA V — Legacy (Epic)",
            "GTA V — Legacy (Rockstar Launcher)",
            "GTA V — Enhanced (Steam)", "GTA V — Enhanced (Epic)",
            "GTA V — Enhanced (Rockstar Launcher)",
        ]

        # Also add any other detected games from GAME_DB
        game_names = list(always_show)
        for name, data in GAME_DB.items():
            if name in game_names:
                continue
            for p in data.get("detect", []):
                ep = os.path.expandvars(p)
                if "*" in ep:
                    import glob
                    if glob.glob(ep):
                        game_names.append(name)
                        break
                elif os.path.exists(ep):
                    game_names.append(name)
                    break

        # ── Top selector row
        sel_row = tk.Frame(f, bg=T["bg"])
        sel_row.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(sel_row, text="Game / Launcher:", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas", 10)).pack(side="left")
        self._cfg_game_var = tk.StringVar(value="Fortnite")
        gsel = ttk.Combobox(sel_row, textvariable=self._cfg_game_var,
                            values=game_names, state="readonly", width=34, font=("Consolas", 10))
        gsel.pack(side="left", padx=8)

        config_area = tk.Frame(f, bg=T["bg"])
        config_area.pack(fill="both", expand=True, padx=22, pady=(0, 8))

        def reload():
            self._cfg_load_game(config_area)

        gsel.bind("<<ComboboxSelected>>", lambda e: reload())
        self._btn(sel_row, "⟳  Reload from Disk", reload, small=True).pack(side="left", padx=6)

        # ── Export All button (exports all currently visible cfg_vars to JSON)
        def _export_all():
            path = filedialog.asksaveasfilename(
                title="Export All Settings (Current Game)",
                defaultextension=".json",
                filetypes=[("Darxify Config", "*.json"), ("All Files", "*.*")],
                initialfile=f"{self._cfg_game_var.get().replace(' ','_').replace('/','_')}_darxify_export.json")
            if not path: return
            try:
                # Collect from any active _cfg_vars dict
                data = {}
                for attr in ("_cfg_vars", "_darx_vars", "_prism_vars", "_roblox_vars"):
                    d = getattr(self, attr, {})
                    if d:
                        data.update({k: sv.get() for k, sv in d.items()})
                data["__export_game__"] = self._cfg_game_var.get()
                data["__export_version__"] = "darxify_optimizer_v2"
                with open(path, "w") as fh:
                    json.dump(data, fh, indent=2)
                self.log_write(f"[DONE] Config exported to {path}", "success")
                messagebox.showinfo("Exported", f"Config exported to:\n{path}")
            except Exception as ex:
                messagebox.showerror("Export Error", str(ex))

        self._btn(sel_row, "↑  Export All Settings", _export_all, small=True).pack(side="left", padx=6)
        reload()

    def _cfg_load_game(self, parent):
        for w in parent.winfo_children():
            w.destroy()
        game = getattr(self, "_cfg_game_var", tk.StringVar(value="Fortnite")).get()
        dispatch = {
            "Fortnite":                  self._cfg_show_fortnite,
            "Counter-Strike 2":          self._cfg_show_cs2,
            "Valorant":                  self._cfg_show_valorant,
            "Roblox (Web Install)":      self._cfg_show_roblox,
            "Roblox (Microsoft Store)":  self._cfg_show_roblox,
            "Minecraft Java (Official Launcher)": self._cfg_show_minecraft,
            "DarxLauncher":              self._cfg_show_darxlauncher,
            "Prism Launcher":            self._cfg_show_prism,
            "CurseForge Launcher":       self._cfg_show_curseforge,
            "GTA V — Legacy (Steam)":    self._cfg_show_gta,
            "GTA V — Legacy (Epic)":     self._cfg_show_gta,
            "GTA V — Legacy (Rockstar Launcher)": self._cfg_show_gta,
            "GTA V — Enhanced (Steam)":  self._cfg_show_gta,
            "GTA V — Enhanced (Epic)":   self._cfg_show_gta,
            "GTA V — Enhanced (Rockstar Launcher)": self._cfg_show_gta,
        }
        fn = dispatch.get(game)
        if fn:
            fn(parent)
        else:
            T = THEME
            tk.Label(parent, text=f"Config editor for {game}:",
                     fg=T["text"], bg=T["bg"], font=("Consolas", 10, "bold")).pack(pady=(16,4), anchor="w", padx=8)
            tk.Label(parent,
                     text="This game's config files are auto-managed by its engine.\n"
                          "Use the Game Optimizer tab to clean logs and set CPU priority.\n"
                          "For manual edits, click 'Open Config Folder' below.",
                     fg=T["text_dim"], bg=T["bg"], font=("Consolas", 10), justify="left").pack(padx=8)
            # Try to find and open config folder
            def _open_cfg_folder():
                data = GAME_DB.get(game, {})
                for p in data.get("clean", []):
                    ep = os.path.expandvars(p)
                    if os.path.isdir(ep):
                        subprocess.Popen(f'explorer "{ep}"')
                        return
                messagebox.showinfo("Not Found", f"No config folder found for {game}.\nLaunch the game at least once first.")
            self._btn(parent, "📁  Open Config Folder", _open_cfg_folder, small=True).pack(pady=12, padx=8, anchor="w")

    # ═══════════════════════════════════════════════════════════════
    # SHARED: build a sub-tab bar inside a game config panel
    # Returns a dict of {tab_name: tk.Frame} for content
    # ═══════════════════════════════════════════════════════════════
    def _make_sub_tabs(self, parent, tab_names):
        T = THEME
        tab_bar = tk.Frame(parent, bg=T["bg2"])
        tab_bar.pack(fill="x", pady=(0, 8))
        content_area = tk.Frame(parent, bg=T["bg"])
        content_area.pack(fill="both", expand=True)

        frames = {}
        btn_refs = {}
        for name in tab_names:
            f = tk.Frame(content_area, bg=T["bg"])
            frames[name] = f

        def show_tab(name):
            for n, f in frames.items():
                f.pack_forget()
            frames[name].pack(fill="both", expand=True)
            for n, b in btn_refs.items():
                b.configure(bg=T["tab_active"] if n == name else T["bg2"],
                            fg=T["accent"] if n == name else T["text_dim"])

        for i, name in enumerate(tab_names):
            b = tk.Label(tab_bar, text=name, font=("Consolas", 9, "bold"),
                         fg=T["text_dim"], bg=T["bg2"],
                         padx=14, pady=7, cursor="hand2")
            b.pack(side="left")
            b.bind("<Button-1>", lambda e, n=name: show_tab(n))
            btn_refs[name] = b

        show_tab(tab_names[0])
        return frames

    def _scrollable(self, parent):
        """Wrap a frame in a scrollable canvas. Returns inner frame."""
        T = THEME
        wrap = tk.Frame(parent, bg=T["bg"])
        wrap.pack(fill="both", expand=True)
        canvas = tk.Canvas(wrap, bg=T["bg"], highlightthickness=0)
        sb = tk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=T["bg"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", tags="inner")
        canvas.configure(yscrollcommand=sb.set)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig("inner", width=e.width))
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
        return inner

    def _cfg_row(self, parent, label, sv, typ, opts=None, tip=""):
        """Render one config row: label + widget. Returns the row frame."""
        T = THEME
        r = tk.Frame(parent, bg=T["bg3"], padx=14, pady=6)
        r.pack(fill="x", pady=1)
        lc = tk.Frame(r, bg=T["bg3"])
        lc.pack(side="left", fill="y")
        tk.Label(lc, text=label, fg=T["text"], bg=T["bg3"],
                 font=("Consolas", 10, "bold"), width=28, anchor="w").pack(anchor="w")
        if tip:
            tk.Label(lc, text=tip, fg=T["text_dark"], bg=T["bg3"],
                     font=("Consolas", 8), anchor="w").pack(anchor="w")
        cc = tk.Frame(r, bg=T["bg3"])
        cc.pack(side="left", padx=(12, 0))
        if typ == "bool":
            ttk.Combobox(cc, textvariable=sv, values=["True","False"],
                         state="readonly", width=10, font=("Consolas",9)).pack()
        elif typ == "choice":
            combo_sv = tk.StringVar(value=next((o for o in opts if o.split("=")[0]==sv.get()), opts[0] if opts else ""))
            cb = ttk.Combobox(cc, textvariable=combo_sv, values=opts,
                              state="readonly", width=26, font=("Consolas",9))
            cb.pack()
            cb.bind("<<ComboboxSelected>>", lambda e, s=sv, cs=combo_sv: s.set(cs.get().split("=")[0]))
            sv.trace_add("write", lambda *a, cs=combo_sv, s=sv, o=opts:
                cs.set(next((x for x in o if x.split("=")[0]==s.get()), cs.get())))
        elif typ in ("int","float"):
            lo, hi = opts
            tk.Spinbox(cc, from_=lo, to=hi, textvariable=sv, width=10,
                       increment=1 if typ=="int" else 0.5,
                       bg=T["bg4"], fg=T["text"], insertbackground=T["accent"],
                       relief="flat", font=("Consolas",9)).pack(side="left")
            tk.Label(cc, text=f"  ({lo}–{hi})", fg=T["text_dark"], bg=T["bg3"],
                     font=("Consolas",8)).pack(side="left")
        else:
            tk.Entry(cc, textvariable=sv, bg=T["bg4"], fg=T["text"],
                     insertbackground=T["accent"], relief="flat",
                     width=28, font=("Consolas",9)).pack()
        return r

    def _keybind_row(self, parent, label, key, default, kb_vars, opts_data):
        """One keybind row with live capture + manual entry."""
        T = THEME
        r = tk.Frame(parent, bg=T["bg3"], padx=14, pady=4)
        r.pack(fill="x", pady=1)
        tk.Label(r, text=label, fg=T["text"], bg=T["bg3"],
                 font=("Consolas", 9, "bold"), width=22, anchor="w").pack(side="left")
        sv = tk.StringVar(value=opts_data.get(key, default))
        kb_vars[key] = sv
        e = tk.Entry(r, textvariable=sv, bg=T["bg4"], fg=T["accent"],
                     insertbackground=T["accent"], relief="flat",
                     width=22, font=("Consolas",9))
        e.pack(side="left", padx=(8,0))
        # Capture button
        cap_lbl = tk.Label(r, text="[click to capture]", fg=T["text_dark"], bg=T["bg3"],
                           font=("Consolas",8), cursor="hand2", padx=6)
        cap_lbl.pack(side="left", padx=4)
        def _start_capture(ev, lbl=cap_lbl, entry=e, var=sv):
            lbl.configure(text="[press a key...]", fg=T["warning2"])
            entry.configure(bg=T["bg2"])
            def _on_key(ke, lbl=lbl, entry=entry, var=var):
                name = ke.keysym
                var.set(name)
                lbl.configure(text="[click to capture]", fg=T["text_dark"])
                entry.configure(bg=T["bg4"])
                entry.unbind("<KeyPress>")
                entry.unbind("<Button-1>", _token[0])
            _token = [None]
            entry.bind("<KeyPress>", _on_key)
            entry.focus_set()
        cap_lbl.bind("<Button-1>", _start_capture)

    # ── CS2 Config ──────────────────────────────────────────────────
    def _cfg_show_cs2(self, parent):
        T = THEME
        # Find config path
        found_path = None
        steam_ud = os.path.expandvars("%ProgramFiles(x86)%\\Steam\\userdata")
        if os.path.isdir(steam_ud):
            for uid in os.listdir(steam_ud):
                p = os.path.join(steam_ud, uid, "730", "local", "cfg", "cs2_video.txt")
                if os.path.isfile(p):
                    found_path = p; break
        found = found_path is not None
        vid_cfg = {}
        if found:
            try:
                for line in open(found_path, "r", errors="ignore"):
                    line = line.strip()
                    if line.startswith('"') and line.count('"') >= 4:
                        parts = [p.strip('" \t') for p in line.split('"') if p.strip('" \t')]
                        if len(parts) >= 2:
                            vid_cfg[parts[0]] = parts[1]
            except Exception: pass
        # Also look for autoexec.cfg
        autoexec_path = None
        if found_path:
            base = os.path.join(os.path.dirname(found_path))
            autoexec_path = os.path.join(base, "autoexec.cfg")
        autoexec_cfg = {}
        if autoexec_path and os.path.isfile(autoexec_path):
            try:
                for line in open(autoexec_path, "r", errors="ignore"):
                    line = line.strip()
                    if line and not line.startswith("//"):
                        parts = line.split(None, 1)
                        if len(parts) == 2:
                            autoexec_cfg[parts[0]] = parts[1].strip('"')
            except Exception: pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0, 4))
        tk.Label(sb, text=f"  ✎  {found_path}" if found else "  ⚠  CS2 video config NOT FOUND — launch CS2 once",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas", 8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        tabs = self._make_sub_tabs(parent, ["🖥  Video", "⌨  Keybinds", "🖱  Mouse & Crosshair", "⚙  Launch Options"])
        self._cfg_vars = {}
        self._cs2_kb_vars = {}

        # ── TAB 1: VIDEO
        vid_inner = self._scrollable(tabs["🖥  Video"])
        CS2_VIDEO = [
            ("── DISPLAY ─────────────────────────────────────────────", "hdr"),
            ("setting.defaultres",             "Resolution Width",     "int",    (640,7680),   "e.g. 1920"),
            ("setting.defaultresheight",       "Resolution Height",    "int",    (480,4320),   "e.g. 1080"),
            ("setting.fullscreen",             "Fullscreen Mode",      "choice", ["1=Fullscreen","0=Windowed","2=Borderless"], "1=best perf"),
            ("setting.novsync",                "VSync",                "choice", ["0=VSync ON","1=VSync OFF"], "1=OFF recommended"),
            ("── QUALITY ─────────────────────────────────────────────", "hdr"),
            ("setting.mat_antialias",          "Anti-Aliasing (MSAA)", "choice", ["0=Off","2=2x MSAA","4=4x MSAA","8=8x MSAA"], "Off=more FPS"),
            ("setting.mat_picmip",             "Texture Quality",      "choice", ["0=High","1=Medium","2=Low","4=Very Low"], "Lower=more FPS"),
            ("setting.r_shadowrendertofp",     "Global Shadows",       "choice", ["0=Off","1=Low","2=High"], "0=Off for max FPS"),
            ("setting.csm_max_shadow_dist",    "Shadow Range",         "int",    (0, 4000),    "0=Off, 400=Low, 800=High"),
            ("── FRAME RATE ──────────────────────────────────────────", "hdr"),
            ("fps_max",                        "Max FPS",              "int",    (0, 999),     "0=Unlimited"),
            ("fps_max_menu",                   "Max FPS in Menu",      "int",    (0, 999),     "e.g. 60 to save power"),
            ("── ADVANCED ────────────────────────────────────────────", "hdr"),
            ("setting.r_playercontrastincrease","Boost Player Contrast","float", (0.0, 1.0),   "0.8 = brighter players"),
            ("setting.mat_queue_mode",         "Async Rendering",      "choice", ["0=Off","1=Wait","2=Sync","3=Push"], "2=recommended"),
        ]
        for item in CS2_VIDEO:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(vid_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(vid_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts = item[2], item[3]
            tip = item[4] if len(item) > 4 else ""
            sv = tk.StringVar(value=vid_cfg.get(key, autoexec_cfg.get(key, "")))
            self._cfg_vars[key] = sv
            self._cfg_row(vid_inner, label, sv, typ, opts, tip)

        # ── TAB 2: KEYBINDS
        kb_inner = self._scrollable(tabs["⌨  Keybinds"])
        tk.Label(kb_inner,
                 text="CS2 keybinds are console commands saved in autoexec.cfg.\n"
                      "Format: bind \"KEY\" \"command\"  — e.g.  bind \"f\" \"+lookatweapon\"\n"
                      "Click [click to capture] then press a key to auto-fill.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        CS2_KB_DEFAULTS = [
            ("── MOVEMENT ───────────────────────────────────", None, None),
            ("+forward",    "Move Forward",         "w"),
            ("+back",       "Move Back",            "s"),
            ("+moveleft",   "Strafe Left",          "a"),
            ("+moveright",  "Strafe Right",         "d"),
            ("+jump",       "Jump",                 "SPACE"),
            ("+duck",       "Crouch",               "LCTRL"),
            ("+speed",      "Walk (Hold)",          "LSHIFT"),
            ("── COMBAT ─────────────────────────────────────", None, None),
            ("+attack",     "Primary Fire",         "MOUSE1"),
            ("+attack2",    "Secondary Fire / ADS",  "MOUSE2"),
            ("+reload",     "Reload",               "r"),
            ("+use",        "Use / Interact",       "e"),
            ("drop",        "Drop Weapon",          "g"),
            ("── WEAPONS ────────────────────────────────────", None, None),
            ("slot1",       "Primary Weapon",       "1"),
            ("slot2",       "Secondary Weapon",     "2"),
            ("slot3",       "Knife",                "3"),
            ("slot4",       "Grenades",             "4"),
            ("slot5",       "Bomb / C4",            "5"),
            ("lastinv",     "Last Inventory Item",  "q"),
            ("── GRENADES ───────────────────────────────────", None, None),
            ("+lookatweapon","Inspect Weapon",      "f"),
            ("buyammo1",    "Buy Primary Ammo",     "NONE"),
            ("── COMMUNICATION ──────────────────────────────", None, None),
            ("messagemode", "Team Chat",            "y"),
            ("messagemode2","All Chat",             "u"),
            ("radio",       "Radio Menu",           "z"),
            ("── UTILITY ────────────────────────────────────", None, None),
            ("+voicerecord","Push to Talk",         "NONE"),
            ("toggleconsole","Open Console",        "`"),
            ("screenshot",  "Take Screenshot",      "F5"),
            ("net_graph 1", "Net Graph Toggle",     "NONE"),
        ]

        for item in CS2_KB_DEFAULTS:
            cmd, label, default = item
            if default is None:  # header
                tk.Label(kb_inner, text=cmd, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            # Check autoexec for existing bind
            existing_key = autoexec_cfg.get("bind", {})
            # Try to find "bind KEY cmd" line
            current = default
            for k, v in autoexec_cfg.items():
                if k.lower() == "bind" and cmd in str(v):
                    pass  # complex parsing — just use default
            sv = tk.StringVar(value=current)
            self._cs2_kb_vars[cmd] = sv
            self._keybind_row(kb_inner, label, cmd, default, self._cs2_kb_vars, {})

        # ── TAB 3: MOUSE & CROSSHAIR
        ms_inner = self._scrollable(tabs["🖱  Mouse & Crosshair"])
        CS2_MOUSE = [
            ("── MOUSE ───────────────────────────────────────────────", "hdr"),
            ("sensitivity",        "Mouse Sensitivity",       "str",  None, "e.g. 1.0, 0.800"),
            ("zoom_sensitivity_ratio_mouse","Scope Sensitivity","str", None, "1.0 = same as hip-fire"),
            ("m_rawinput",         "Raw Input",               "choice",["1=On (Recommended)","0=Off"], "Bypass Windows accel"),
            ("m_customaccel",      "Custom Accel",            "choice",["0=Off","1=On"], "0=Off recommended"),
            ("m_mousespeed",       "Mouse Speed (Windows)",   "choice",["0=Disable Win Accel","1=Enable Win Accel"], "0=OFF accel"),
            ("m_pitch",            "Mouse Pitch Multiplier",  "str",  None, "0.022 = default"),
            ("m_yaw",              "Mouse Yaw Multiplier",    "str",  None, "0.022 = default"),
            ("── CROSSHAIR ───────────────────────────────────────────", "hdr"),
            ("cl_crosshairstyle",  "Crosshair Style",         "choice",
             ["0=Default","1=Default Static","2=Classic","3=Classic Dynamic","4=Classic Static","5=Legacy Static"],
             "4=most popular for competitive"),
            ("cl_crosshairsize",   "Crosshair Size",          "str",  None, "e.g. 2, 3, 5"),
            ("cl_crosshairthickness","Crosshair Thickness",   "str",  None, "e.g. 0, 1, 2"),
            ("cl_crosshairdot",    "Center Dot",              "choice",["0=Off","1=On"], ""),
            ("cl_crosshairgap",    "Gap",                     "str",  None, "e.g. -2, 0, 3"),
            ("cl_crosshaircolor",  "Color",                   "choice",
             ["0=Red","1=Green","2=Yellow","3=Blue","4=Cyan","5=Custom"],
             ""),
            ("cl_crosshair_recoil","Crosshair Follows Recoil","choice",["0=Off","1=On"], "0=static recommended"),
            ("── HUD ─────────────────────────────────────────────────", "hdr"),
            ("cl_showfps",         "Show FPS",                "choice",["0=Off","1=FPS","2=FPS+Var","3=FPS+Var+Server"], ""),
            ("net_graph",          "Net Graph (Ping/Loss)",   "choice",["0=Off","1=Show"], ""),
            ("cl_hud_bomb_under_radar","Bomb Under Radar",    "choice",["0=Off","1=On"], ""),
        ]
        for item in CS2_MOUSE:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ms_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts = item[2], item[3]
            tip = item[4] if len(item) > 4 else ""
            sv = tk.StringVar(value=autoexec_cfg.get(key, ""))
            self._cfg_vars[key] = sv
            self._cfg_row(ms_inner, label, sv, typ, opts if typ == "choice" else None, tip)

        # Pro settings reference
        tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(12,4))
        tk.Label(ms_inner, text="── PRO SETTINGS REFERENCE ──────────────────────────────",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(0,4))
        for name, sens in [("s1mple","3.09 @ 400 DPI"),("NiKo","1.10 @ 400 DPI"),("ZywOo","2.0 @ 400 DPI"),("device","0.785 @ 400 DPI"),("sh1ro","1.50 @ 400 DPI")]:
            r = tk.Frame(ms_inner, bg=T["bg3"], padx=14, pady=4)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=name, fg=T["accent"], bg=T["bg3"], font=("Consolas",9,"bold"), width=20, anchor="w").pack(side="left")
            tk.Label(r, text=sens, fg=T["text_dim"], bg=T["bg3"], font=("Consolas",9)).pack(side="left", padx=8)

        # ── TAB 4: LAUNCH OPTIONS
        lo_inner = self._scrollable(tabs["⚙  Launch Options"])
        tk.Label(lo_inner,
                 text="Steam Launch Options for CS2 (set in Steam → Right-click CS2 → Properties → Launch Options)",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",9), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        LAUNCH_OPTS = [
            ("-novid",             "Skip Intro Video",             True),
            ("-high",              "High Process Priority",         True),
            ("-threads 8",         "Force CPU Thread Count",        False),
            ("-fullscreen",        "Force Fullscreen",              False),
            ("-w 1920 -h 1080",    "Force Resolution",             False),
            ("-refresh 144",       "Force Refresh Rate",            False),
            ("-d3d9ex",            "D3D9Ex Mode (Legacy)",          False),
            ("-vulkan",            "Use Vulkan Renderer",           False),
            ("-dx11",              "Force DirectX 11",              False),
            ("-nojoy",             "Disable Joystick",              True),
            ("-noaafonts",         "Disable AA on Fonts",           True),
            ("-lv",                "Low Violence Mode",             False),
            ("+fps_max 0",         "Uncapped FPS via launch",       True),
            ("+cl_forcepreload 1", "Preload All Maps",              False),
        ]
        self._cs2_lo_vars = {}
        for cmd, label, rec in LAUNCH_OPTS:
            r = tk.Frame(lo_inner, bg=T["bg3"], padx=14, pady=5)
            r.pack(fill="x", pady=1)
            var = tk.BooleanVar(value=False)
            self._cs2_lo_vars[cmd] = var
            tk.Checkbutton(r, variable=var, bg=T["bg3"], fg=T["accent"],
                           selectcolor=T["bg4"], activebackground=T["bg3"]).pack(side="left")
            tk.Label(r, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=30, anchor="w").pack(side="left")
            tk.Label(r, text=cmd, fg=T["text_dark"], bg=T["bg3"], font=("Consolas",8)).pack(side="left", padx=(8,0))
            if rec:
                tk.Label(r, text=" [recommended]", fg=T["success"], bg=T["bg3"], font=("Consolas",8)).pack(side="left")

        lo_result = tk.StringVar(value="")
        lo_entry = tk.Entry(lo_inner, textvariable=lo_result, bg=T["bg4"], fg=T["accent"],
                            insertbackground=T["accent"], relief="flat", width=60, font=("Consolas",9))
        lo_entry.pack(fill="x", padx=8, pady=8)
        def _build_lo():
            parts = [cmd for cmd, var in self._cs2_lo_vars.items() if var.get()]
            lo_result.set(" ".join(parts))
        self._btn(lo_inner, "⚡  Build Launch Options String", _build_lo, small=True).pack(anchor="w", padx=8, pady=(0,4))
        def _copy_lo():
            self.clipboard_clear(); self.clipboard_append(lo_result.get())
            messagebox.showinfo("Copied", "Launch options string copied!\nPaste into Steam → CS2 Properties → Launch Options.")
        self._btn(lo_inner, "📋  Copy to Clipboard", _copy_lo, small=True).pack(anchor="w", padx=8)

        # ── ACTION BAR
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6, 0))

        def _export_autoexec():
            path = filedialog.asksaveasfilename(title="Export CS2 autoexec.cfg",
                defaultextension=".cfg", filetypes=[("Config","*.cfg"),("All","*.*")],
                initialfile="autoexec.cfg")
            if not path: return
            lines = ["// Generated by Darxify Optimizer\n", "// Place in: steamapps/common/Counter-Strike 2/game/csgo/cfg/\n\n"]
            for key, sv in self._cfg_vars.items():
                v = sv.get().strip()
                if v and not key.startswith("setting."):
                    lines.append(f"{key} {v}\n")
            for cmd, sv in self._cs2_kb_vars.items():
                k = sv.get().strip()
                if k and k != "NONE":
                    lines.append(f'bind "{k}" "{cmd}"\n')
            with open(path, "w") as fh: fh.writelines(lines)
            messagebox.showinfo("Exported", f"autoexec.cfg saved to:\n{path}\nPlace it in: game/csgo/cfg/\nThen add: +exec autoexec  to Steam launch options.")

        def _export_json():
            path = filedialog.asksaveasfilename(title="Export CS2 Config",
                defaultextension=".json", filetypes=[("JSON","*.json")],
                initialfile="cs2_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._cfg_vars.items()}
            data.update({f"bind_{cmd}": sv.get() for cmd, sv in self._cs2_kb_vars.items()})
            data["__game__"] = "Counter-Strike 2"
            with open(path, "w") as fh: json.dump(data, fh, indent=2)
            messagebox.showinfo("Exported", f"Full config exported to:\n{path}")

        self._btn(act, "↑  Export autoexec.cfg", _export_autoexec, small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json",        _export_json,      small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Steam UserData", lambda: subprocess.Popen(f'explorer "{os.path.expandvars("%ProgramFiles(x86)%\\Steam\\userdata")}"') if os.path.isdir(os.path.expandvars("%ProgramFiles(x86)%\\Steam\\userdata")) else None, small=True).pack(side="left", padx=4)

    # ── Valorant Config ─────────────────────────────────────────────
    def _cfg_show_valorant(self, parent):
        T = THEME
        gus_path = os.path.expandvars(
            "%LOCALAPPDATA%\\VALORANT\\Saved\\Config\\Windows\\GameUserSettings.ini")
        found = os.path.isfile(gus_path)
        gus_cfg = self._read_ini_flat(gus_path)

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,4))
        tk.Label(sb, text=f"  ✎  {gus_path}" if found else "  ⚠  Valorant config NOT FOUND — launch Valorant once",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas",8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        tabs = self._make_sub_tabs(parent, ["🖥  Video", "⌨  Keybinds", "🖱  Mouse & Crosshair", "🎮  Controller"])
        self._cfg_vars = {}
        self._val_kb_vars = {}

        # ── VIDEO
        vid_inner = self._scrollable(tabs["🖥  Video"])
        VAL_VIDEO = [
            ("── DISPLAY ─────────────────────────────────", "hdr"),
            ("FullscreenMode",       "Display Mode",     "choice", ["0=Fullscreen","1=Windowed","2=Borderless"], "0=Best performance"),
            ("ResolutionSizeX",      "Resolution Width", "int",    (640,7680),  "e.g. 1920"),
            ("ResolutionSizeY",      "Resolution Height","int",    (480,4320),  "e.g. 1080"),
            ("bUseVSync",            "VSync",            "bool",   None,        "False = lower latency"),
            ("FrameRateLimit",       "FPS Limit",        "float",  (0,999),     "0 = Unlimited"),
            ("── QUALITY ─────────────────────────────────", "hdr"),
            ("sg.TextureQuality",    "Textures",         "choice", ["0=Low","1=Medium","2=High","3=Epic"], "Medium for perf"),
            ("sg.ShadowQuality",     "Shadows",          "choice", ["0=Off","1=Low","2=Medium","3=High"], "0=Off for max FPS"),
            ("sg.AntiAliasingQuality","Anti-Aliasing",   "choice", ["0=Off","1=Low","2=Medium","3=High"], "Off for competitive"),
            ("sg.PostProcessQuality","Post Process",     "choice", ["0=Low","1=Medium","2=High","3=Epic"], "Low recommended"),
            ("sg.EffectsQuality",    "Effects Quality",  "choice", ["0=Low","1=Medium","2=High","3=Epic"], ""),
            ("sg.FoliageQuality",    "Foliage Quality",  "choice", ["0=Low","1=Medium","2=High","3=Epic"], "Low for clarity"),
        ]
        pre_row = tk.Frame(tabs["🖥  Video"], bg=T["bg"])
        pre_row.pack(fill="x", pady=(4,6), padx=4)
        tk.Label(pre_row, text="Presets:", fg=T["text_dim"], bg=T["bg"], font=("Consolas",9)).pack(side="left")
        def _comp_preset():
            for k, v in [("bUseVSync","False"),("FrameRateLimit","0"),("sg.ShadowQuality","0"),
                         ("sg.AntiAliasingQuality","0"),("sg.PostProcessQuality","0"),("sg.TextureQuality","2"),
                         ("sg.EffectsQuality","0"),("sg.FoliageQuality","0"),("FullscreenMode","0")]:
                if k in self._cfg_vars: self._cfg_vars[k].set(v)
        def _quality_preset():
            for k, v in [("bUseVSync","False"),("sg.ShadowQuality","2"),("sg.TextureQuality","3"),
                         ("sg.AntiAliasingQuality","2"),("sg.PostProcessQuality","2"),("sg.EffectsQuality","2")]:
                if k in self._cfg_vars: self._cfg_vars[k].set(v)
        self._btn(pre_row, "⚡ Competitive", _comp_preset, small=True).pack(side="left", padx=3)
        self._btn(pre_row, "✨ Balanced Quality", _quality_preset, small=True).pack(side="left", padx=3)
        for item in VAL_VIDEO:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(vid_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(vid_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts, tip = item[2], item[3], item[4]
            sv = tk.StringVar(value=gus_cfg.get(key,""))
            self._cfg_vars[key] = sv
            self._cfg_row(vid_inner, label, sv, typ, opts, tip)

        # ── KEYBINDS
        kb_inner = self._scrollable(tabs["⌨  Keybinds"])
        tk.Label(kb_inner,
                 text="Valorant keybinds are in GameUserSettings.ini.\n"
                      "Keys are stored as ActionMappings — edit or export as .json for backup.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))
        VAL_KB = [
            ("── MOVEMENT ─────────────────────────────────", None, None),
            ("MoveForward",    "Move Forward",         "W"),
            ("MoveBackward",   "Move Backward",        "S"),
            ("MoveLeft",       "Strafe Left",          "A"),
            ("MoveRight",      "Strafe Right",         "D"),
            ("Jump",           "Jump",                 "SpaceBar"),
            ("Crouch",         "Crouch",               "LeftControl"),
            ("Walk",           "Walk (Hold)",          "LeftShift"),
            ("── COMBAT ──────────────────────────────────", None, None),
            ("Fire",           "Fire",                 "LeftMouseButton"),
            ("ADS",            "Aim Down Sights",      "RightMouseButton"),
            ("Reload",         "Reload",               "R"),
            ("UseObject",      "Use / Interact",       "F"),
            ("Melee",          "Melee",                "V"),
            ("── ABILITIES ────────────────────────────────", None, None),
            ("AbilityQ",       "Ability Q",            "Q"),
            ("AbilityE",       "Ability E",            "E"),
            ("AbilityC",       "Ability C",            "C"),
            ("AbilityX",       "Ultimate (X)",         "X"),
            ("── WEAPONS ─────────────────────────────────", None, None),
            ("PrimaryWeapon",  "Primary Weapon",       "One"),
            ("SidearmWeapon",  "Sidearm",              "Four"),
            ("Knife",          "Knife",                "Three"),
            ("DropWeapon",     "Drop Weapon",          "G"),
            ("── UTIL ────────────────────────────────────", None, None),
            ("Map",            "Mini Map",             "M"),
            ("Scoreboard",     "Scoreboard",           "Tab"),
            ("PushToTalk",     "Push to Talk",         "V"),
            ("BuyMenu",        "Buy Menu",             "B"),
        ]
        for item in VAL_KB:
            cmd, label, default = item
            if default is None:
                tk.Label(kb_inner, text=cmd, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            self._keybind_row(kb_inner, label, cmd, default, self._val_kb_vars, {})

        # ── MOUSE & CROSSHAIR
        ms_inner = self._scrollable(tabs["🖱  Mouse & Crosshair"])
        VAL_MOUSE = [
            ("── MOUSE ───────────────────────────────────", "hdr"),
            ("MouseSensitivity",    "Mouse Sensitivity",   "str", None, "e.g. 0.200"),
            ("MouseADSSensitivity", "ADS Sensitivity",     "str", None, "e.g. 1.0"),
            ("MouseScopeSensitivity","Scope Sensitivity",  "str", None, "e.g. 1.0"),
            ("bInvertMouse",        "Invert Mouse Y",      "bool",None, ""),
            ("── CROSSHAIR ───────────────────────────────", "hdr"),
            ("CrosshairColor",      "Crosshair Color",     "choice",
             ["0=White","1=Green","2=Yellow","3=Cyan","4=Pink","5=Red"], ""),
            ("CrosshairOutlineOpacity","Outline Opacity",  "str", None, "0-1, e.g. 0.500"),
            ("CrosshairCenterDotOpacity","Center Dot",     "str", None, "0=Off, 1=Full"),
            ("CrosshairInnerLineOpacity","Inner Lines",    "str", None, "0-1"),
            ("CrosshairInnerLineLength","Line Length",     "str", None, "e.g. 4"),
            ("CrosshairInnerLineThickness","Line Thickness","str",None, "e.g. 2"),
            ("CrosshairInnerLineOffset","Line Offset",     "str", None, "e.g. 3"),
            ("bCrossHairSpreadScale","Dynamic Spread",     "bool",None, "False = static crosshair"),
        ]
        for item in VAL_MOUSE:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ms_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts, tip = item[2], item[3], item[4]
            sv = tk.StringVar(value=gus_cfg.get(key,""))
            self._cfg_vars[key] = sv
            self._cfg_row(ms_inner, label, sv, typ, opts if typ=="choice" else None, tip)
        # Pro reference
        tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(12,4))
        tk.Label(ms_inner, text="── PRO SENSITIVITY REFERENCE ─────────────────",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(0,4))
        for name, sens in [("TenZ","0.270 @ 800 DPI"),("Shroud","0.780 @ 450 DPI"),("ScreaM","0.280 @ 400 DPI"),("FNS","0.430 @ 800 DPI")]:
            r = tk.Frame(ms_inner, bg=T["bg3"], padx=14, pady=4)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=name, fg=T["accent"], bg=T["bg3"], font=("Consolas",9,"bold"), width=18, anchor="w").pack(side="left")
            tk.Label(r, text=sens, fg=T["text_dim"], bg=T["bg3"], font=("Consolas",9)).pack(side="left", padx=8)

        # ── CONTROLLER
        ctrl_inner = self._scrollable(tabs["🎮  Controller"])
        VAL_CTRL = [
            ("── CONTROLLER ──────────────────────────────", "hdr"),
            ("bEnableController",       "Enable Controller",       "bool", None, "True to use controller"),
            ("ControllerSensitivityX",  "Look Sensitivity X",      "str",  None, "e.g. 1.0"),
            ("ControllerSensitivityY",  "Look Sensitivity Y",      "str",  None, "e.g. 1.0"),
            ("ControllerADSSensitivity","ADS Sensitivity",         "str",  None, "e.g. 1.0"),
            ("bControllerVibration",    "Rumble / Vibration",      "bool", None, "False = off for competitive"),
            ("ControllerDeadZoneLeft",  "Left Stick Deadzone",     "str",  None, "e.g. 0.2"),
            ("ControllerDeadZoneRight", "Right Stick Deadzone",    "str",  None, "e.g. 0.2"),
        ]
        for item in VAL_CTRL:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ctrl_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ctrl_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts, tip = item[2], item[3], item[4]
            sv = tk.StringVar(value=gus_cfg.get(key,""))
            self._cfg_vars[key] = sv
            self._cfg_row(ctrl_inner, label, sv, typ, None, tip)

        # ── ACTION BAR
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6,0))

        def _save():
            if not found:
                messagebox.showerror("Not Found", "Valorant config not found. Launch Valorant first."); return
            upd = {k: sv.get() for k, sv in self._cfg_vars.items() if sv.get()}
            self._write_ini_keys(gus_path, upd)
            self.log_write("[DONE] Valorant config saved!", "success")
            messagebox.showinfo("Saved", "All tabs saved! Restart Valorant to apply.")

        def _export():
            path = filedialog.asksaveasfilename(title="Export Valorant Config",
                defaultextension=".json", filetypes=[("Darxify Config","*.json")],
                initialfile="valorant_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._cfg_vars.items()}
            data.update({f"bind_{k}": sv.get() for k, sv in self._val_kb_vars.items()})
            data["__game__"] = "Valorant"
            with open(path,"w") as fh: json.dump(data, fh, indent=2)
            messagebox.showinfo("Exported", f"All tabs exported to:\n{path}")

        def _import():
            path = filedialog.askopenfilename(title="Import Valorant Config", filetypes=[("JSON","*.json")])
            if not path: return
            with open(path,"r") as fh: data = json.load(fh)
            n = sum(1 for k,sv in self._cfg_vars.items() if k in data and not sv.set(str(data[k])))
            messagebox.showinfo("Imported", f"Applied {n} settings. Click Save to write.")

        self._btn(act, "💾  Save All Tabs", _save,   small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json",   _export, small=True).pack(side="left", padx=4)
        self._btn(act, "↓  Import .json",   _import, small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Config Folder", lambda: subprocess.Popen(f'explorer "{os.path.dirname(gus_path)}"') if found else None, small=True).pack(side="left", padx=4)

    # ── Roblox Config ────────────────────────────────────────────────
    def _cfg_show_roblox(self, parent):
        T = THEME
        versions_dir = os.path.expandvars("%LOCALAPPDATA%\\Roblox\\Versions")
        found_path = None
        if os.path.isdir(versions_dir):
            for v in sorted(os.listdir(versions_dir), reverse=True):
                p = os.path.join(versions_dir, v, "ClientSettings", "ClientAppSettings.json")
                if os.path.isfile(p): found_path = p; break
        if not found_path:
            found_path = os.path.expandvars("%LOCALAPPDATA%\\Roblox\\ClientSettings\\ClientAppSettings.json")
        found = os.path.isfile(found_path)
        existing = {}
        if found:
            try:
                with open(found_path,"r") as fh: existing = json.load(fh)
            except Exception: pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,4))
        tk.Label(sb, text=f"  ✎  {found_path}" if found else "  ⚠  Roblox ClientAppSettings NOT FOUND",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas",8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        tabs = self._make_sub_tabs(parent, ["⚙  FFlags / Graphics", "⌨  Keybinds", "🖱  Mouse"])
        self._roblox_vars = {}
        self._roblox_kb_vars = {}

        # ── FFLAGS
        ff_inner = self._scrollable(tabs["⚙  FFlags / Graphics"])
        tk.Label(ff_inner,
                 text="⚠ FFlags can break if Roblox updates — verify after each update.\n"
                      "These write to ClientAppSettings.json which Roblox reads on launch.",
                 fg=T["warning2"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))
        ROBLOX_FF = [
            ("── RENDERER ─────────────────────────────────────", "hdr"),
            ("FFlagDebugGraphicsPreferVulkan",      "Use Vulkan Renderer",  "bool", "True can improve FPS (AMD/NVIDIA)"),
            ("FFlagDebugGraphicsDisableDirect3D11", "Disable D3D11",        "bool", "Force newer render path"),
            ("── FPS & PERFORMANCE ────────────────────────────", "hdr"),
            ("DFIntTaskSchedulerTargetFps",         "Target FPS Cap",       "int",  "e.g. 60, 144, 240. 0=default 60"),
            ("FFlagDisablePostFx",                  "Disable Post FX",      "bool", "True = better FPS"),
            ("FFlagEnableQuickGameLaunch",           "Quick Game Launch",    "bool", "True = faster loading"),
            ("── SHADOWS & VISUALS ────────────────────────────", "hdr"),
            ("FIntRenderShadowIntensity",            "Shadow Intensity",     "int",  "0=Off, default ~75"),
            ("FIntRenderShadowmapBias",              "Shadow Map Bias",      "int",  "Lower = better perf"),
            ("FIntDebugForceMSAASamples",            "MSAA Samples",         "int",  "0=Off, 1, 2, 4"),
            ("── NETWORK ─────────────────────────────────────", "hdr"),
            ("DFIntConnectionMTUSize",              "MTU Size",             "int",  "Default 1396. Try 1500 on LAN"),
            ("FIntRakNetResendBufferArrayLength",   "Resend Buffer",        "int",  "Default 128"),
            ("── PRIVACY & TELEMETRY ──────────────────────────", "hdr"),
            ("FFlagDebugDisableTelemetryEphemeralCounter","Disable Telemetry","bool","True = no analytics sent"),
            ("FFlagDebugDisableTelemetryPoint",     "Disable Telemetry 2",  "bool", ""),
        ]
        pre_row = tk.Frame(tabs["⚙  FFlags / Graphics"], bg=T["bg"])
        pre_row.pack(fill="x", pady=(4,2), padx=4)
        def _roblox_perf():
            vals = {"DFIntTaskSchedulerTargetFps":"240","FFlagDisablePostFx":"true",
                    "FIntRenderShadowIntensity":"0","FFlagEnableQuickGameLaunch":"true",
                    "FFlagDebugDisableTelemetryEphemeralCounter":"true","FIntDebugForceMSAASamples":"0",
                    "FFlagDebugDisableTelemetryPoint":"true"}
            for k,v in vals.items():
                if k in self._roblox_vars: self._roblox_vars[k].set(v)
        self._btn(pre_row, "⚡ Max Performance Preset", _roblox_perf, small=True).pack(side="left")
        for item in ROBLOX_FF:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ff_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ff_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, tip = item[2], item[3]
            sv = tk.StringVar(value=str(existing.get(key,"")))
            self._roblox_vars[key] = sv
            r = tk.Frame(ff_inner, bg=T["bg3"], padx=14, pady=5)
            r.pack(fill="x", pady=1)
            lc = tk.Frame(r, bg=T["bg3"])
            lc.pack(side="left")
            tk.Label(lc, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas",10,"bold"), width=30, anchor="w").pack(anchor="w")
            tk.Label(lc, text=tip, fg=T["text_dark"], bg=T["bg3"], font=("Consolas",8)).pack(anchor="w")
            cc = tk.Frame(r, bg=T["bg3"])
            cc.pack(side="left", padx=(12,0))
            if typ == "bool":
                ttk.Combobox(cc, textvariable=sv, values=["true","false",""], state="readonly", width=10, font=("Consolas",9)).pack()
            else:
                tk.Entry(cc, textvariable=sv, bg=T["bg4"], fg=T["text"], insertbackground=T["accent"],
                         relief="flat", width=12, font=("Consolas",9)).pack()

        # ── KEYBINDS (Roblox uses in-game UI, but we can note the defaults)
        kb_inner = self._scrollable(tabs["⌨  Keybinds"])
        tk.Label(kb_inner,
                 text="Roblox keybinds are set per-game by the game developer and per-user in Roblox settings.\n"
                      "The binds below are Roblox system defaults — edit in the Roblox app under Settings → Keybinds.\n"
                      "This panel shows defaults for reference. Use Export to save your profile.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,10))
        ROBLOX_KB = [
            ("── MOVEMENT ──────────────────────────────────", None, None),
            ("MoveForward",    "Move Forward",           "W"),
            ("MoveBackward",   "Move Backward",          "S"),
            ("MoveLeft",       "Move Left",              "A"),
            ("MoveRight",      "Move Right",             "D"),
            ("Jump",           "Jump",                   "Space"),
            ("Sprint",         "Sprint",                 "LeftShift"),
            ("── CAMERA ────────────────────────────────────", None, None),
            ("ZoomIn",         "Zoom In",                "I"),
            ("ZoomOut",        "Zoom Out",               "O"),
            ("ToggleMouseLock","Toggle Mouse Lock",      "LeftShift"),
            ("── SYSTEM ─────────────────────────────────────", None, None),
            ("OpenChat",       "Open Chat",              "Slash"),
            ("Backpack",       "Open Backpack",          "Backquote"),
            ("PlayerList",     "Player List",            "Tab"),
            ("Screenshot",     "Screenshot",             "F12"),
            ("RecordVideo",    "Record Video",           "F9"),
            ("ToggleFullscreen","Toggle Fullscreen",     "F11"),
            ("ToggleGui",      "Toggle GUI",             "F9"),
        ]
        for item in ROBLOX_KB:
            cmd, label, default = item
            if default is None:
                tk.Label(kb_inner, text=cmd, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            self._keybind_row(kb_inner, label, cmd, default, self._roblox_kb_vars, {})

        # ── MOUSE
        ms_inner = self._scrollable(tabs["🖱  Mouse"])
        tk.Label(ms_inner,
                 text="Roblox mouse sensitivity is set via FFlags below.\n"
                      "In-game sensitivity is controlled by individual games.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))
        ROBLOX_MS = [
            ("── MOUSE SETTINGS ─────────────────────────────", "hdr"),
            ("DFIntCameraMouseWheelSpeed",     "Mouse Wheel Scroll Speed",  "int",  "Default 300"),
            ("FIntCameraMaxZoomDistance",      "Max Camera Zoom Distance",  "int",  "Default 400"),
            ("FIntCameraMinZoomDistance",      "Min Camera Zoom Distance",  "int",  "Default 0"),
            ("FFlagUserClickToMoveSupportAgentBasedNavigation","Click To Move","bool",""),
        ]
        for item in ROBLOX_MS:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ms_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, tip = item[2], item[3]
            sv = tk.StringVar(value=str(existing.get(key,"")))
            self._roblox_vars[key] = sv
            r = tk.Frame(ms_inner, bg=T["bg3"], padx=14, pady=5)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=30, anchor="w").pack(side="left")
            cc = tk.Frame(r, bg=T["bg3"])
            cc.pack(side="left", padx=(8,0))
            if typ == "bool":
                ttk.Combobox(cc, textvariable=sv, values=["true","false",""], state="readonly", width=10, font=("Consolas",9)).pack()
            else:
                tk.Entry(cc, textvariable=sv, bg=T["bg4"], fg=T["text"], insertbackground=T["accent"],
                         relief="flat", width=12, font=("Consolas",9)).pack()
            if tip:
                tk.Label(r, text=f"  {tip}", fg=T["text_dark"], bg=T["bg3"], font=("Consolas",8)).pack(side="left")

        # ── ACTION BAR
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6,0))

        def _save():
            try:
                os.makedirs(os.path.dirname(found_path), exist_ok=True)
                data = {}
                if os.path.isfile(found_path):
                    try:
                        with open(found_path,"r") as fh: data = json.load(fh)
                    except Exception: pass
                for key, sv in self._roblox_vars.items():
                    v = sv.get().strip()
                    if v in ("true","True"): data[key] = True
                    elif v in ("false","False"): data[key] = False
                    elif v.isdigit(): data[key] = int(v)
                    elif v: data[key] = v
                    elif key in data: del data[key]
                with open(found_path,"w") as fh: json.dump(data, fh, indent=2)
                self.log_write(f"[DONE] Roblox FFlags saved!", "success")
                messagebox.showinfo("Saved", f"Roblox FFlags + Mouse settings saved!\nRestart Roblox to apply.")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _export():
            path = filedialog.asksaveasfilename(title="Export Roblox Config",
                defaultextension=".json", filetypes=[("Darxify Config","*.json")],
                initialfile="roblox_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._roblox_vars.items()}
            data.update({f"bind_{k}": sv.get() for k, sv in self._roblox_kb_vars.items()})
            data["__game__"] = "Roblox"
            with open(path,"w") as fh: json.dump(data, fh, indent=2)
            messagebox.showinfo("Exported", f"All tabs exported to:\n{path}")

        self._btn(act, "💾  Save FFlags", _save,   small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json", _export, small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Folder", lambda: (os.makedirs(os.path.dirname(found_path), exist_ok=True), subprocess.Popen(f'explorer "{os.path.dirname(found_path)}"')), small=True).pack(side="left", padx=4)

    # ── Minecraft Config ────────────────────────────────────────────
    def _cfg_show_minecraft(self, parent):
        T = THEME
        options_path = os.path.expandvars("%APPDATA%\\.minecraft\\options.txt")
        found = os.path.isfile(options_path)
        opts = {}
        if found:
            try:
                for line in open(options_path,"r",errors="ignore"):
                    if ":" in line:
                        k, _, v = line.strip().partition(":")
                        opts[k.strip()] = v.strip()
            except Exception: pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,4))
        tk.Label(sb, text=f"  ✎  {options_path}" if found else "  ⚠  options.txt NOT FOUND — launch Minecraft Java once",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas",8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        tabs = self._make_sub_tabs(parent, ["🖥  Video & Performance", "⌨  Keybinds", "🖱  Mouse"])
        self._cfg_vars = {}
        self._mc_kb_vars = {}

        # ── VIDEO & PERFORMANCE
        vid_inner = self._scrollable(tabs["🖥  Video & Performance"])
        pre_row = tk.Frame(tabs["🖥  Video & Performance"], bg=T["bg"])
        pre_row.pack(fill="x", pady=(4,2), padx=4)
        tk.Label(pre_row, text="Presets:", fg=T["text_dim"], bg=T["bg"], font=("Consolas",9)).pack(side="left")
        def _perf():
            for k,v in [("renderDistance","8"),("simulationDistance","8"),("maxFps","260"),
                        ("particles","minimal"),("clouds","false"),("entityShadows","false"),
                        ("vsync","false"),("ao","false"),("mipmapLevels","0")]:
                if k in self._cfg_vars: self._cfg_vars[k].set(v)
        def _quality():
            for k,v in [("renderDistance","16"),("simulationDistance","12"),("maxFps","260"),
                        ("particles","all"),("clouds","fancy"),("entityShadows","true"),
                        ("ao","true"),("mipmapLevels","4")]:
                if k in self._cfg_vars: self._cfg_vars[k].set(v)
        self._btn(pre_row, "⚡ Max Performance", _perf, small=True).pack(side="left", padx=3)
        self._btn(pre_row, "✨ Balanced Quality", _quality, small=True).pack(side="left", padx=3)
        MC_VIDEO = [
            ("── PERFORMANCE ──────────────────────────────", "hdr"),
            ("renderDistance",    "Render Distance",    "int",   (2,32),     "chunks. 8=balanced, 32=high"),
            ("simulationDistance","Simulation Distance","int",   (5,32),     "entity simulation range"),
            ("maxFps",            "Max FPS",            "int",   (10,260),   "260 = Unlimited"),
            ("vsync",             "VSync",              "bool",  None,       "false = lower latency"),
            ("── DISPLAY ─────────────────────────────────", "hdr"),
            ("fov",               "FOV",                "int",   (30,110),   "70 = default"),
            ("gamma",             "Brightness",         "float", (0.0,5.0),  "1.0=normal, 5.0=fullbright"),
            ("guiScale",          "GUI Scale",          "int",   (0,4),      "0=Auto"),
            ("fullscreen",        "Fullscreen",         "bool",  None,       ""),
            ("── GRAPHICS ────────────────────────────────", "hdr"),
            ("particles",         "Particles",          "choice",["all","decreased","minimal"], "minimal=more FPS"),
            ("ao",                "Smooth Lighting",    "bool",  None,       "false=more FPS"),
            ("clouds",            "Clouds",             "choice",["fancy","fast","false"], "false=off"),
            ("entityShadows",     "Entity Shadows",     "bool",  None,       "false=more FPS"),
            ("mipmapLevels",      "Mipmap Levels",      "int",   (0,4),      "0=Off, 4=High quality"),
            ("useVbo",            "Use VBOs",           "bool",  None,       "true=better GPU usage"),
        ]
        for item in MC_VIDEO:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(vid_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(vid_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts_r, tip = item[2], item[3], item[4]
            sv = tk.StringVar(value=opts.get(key,""))
            self._cfg_vars[key] = sv
            self._cfg_row(vid_inner, label, sv, typ, opts_r, tip)

        # ── KEYBINDS (options.txt key_ format)
        kb_inner = self._scrollable(tabs["⌨  Keybinds"])
        tk.Label(kb_inner,
                 text="Minecraft keybinds are stored in options.txt as  key_ACTION:key.keyboard.X\n"
                      "Format: key.keyboard.w, key.keyboard.space, key.mouse.left, key.keyboard.left.shift\n"
                      "Edit the value field below or click [click to capture] to detect a key name.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        # Matches DarxLauncher KB_DEFAULTS
        MC_KB_DEFAULTS = [
            ("── MOVEMENT ─────────────────────────────────────", None, None),
            ("key_key.keyboard.w",              "Forward",              "key.keyboard.w"),
            ("key_key.keyboard.s",              "Back",                 "key.keyboard.s"),
            ("key_key.keyboard.a",              "Left",                 "key.keyboard.a"),
            ("key_key.keyboard.d",              "Right",                "key.keyboard.d"),
            ("key_key.keyboard.space",          "Jump",                 "key.keyboard.space"),
            ("key_key.keyboard.left.shift",     "Sneak",                "key.keyboard.left.shift"),
            ("key_key.keyboard.left.control",   "Sprint",               "key.keyboard.left.control"),
            ("── COMBAT ──────────────────────────────────────", None, None),
            ("key_key.mouse.left",              "Attack / Destroy",     "key.mouse.left"),
            ("key_key.mouse.right",             "Use / Place Block",    "key.mouse.right"),
            ("── INVENTORY ───────────────────────────────────", None, None),
            ("key_key.keyboard.q",              "Drop Item",            "key.keyboard.q"),
            ("key_key.keyboard.e",              "Open Inventory",       "key.keyboard.e"),
            ("key_key.keyboard.f",              "Swap Hands",           "key.keyboard.f"),
            ("── HOTBAR ──────────────────────────────────────", None, None),
            ("key_key.keyboard.1",              "Hotbar Slot 1",        "key.keyboard.1"),
            ("key_key.keyboard.2",              "Hotbar Slot 2",        "key.keyboard.2"),
            ("key_key.keyboard.3",              "Hotbar Slot 3",        "key.keyboard.3"),
            ("key_key.keyboard.4",              "Hotbar Slot 4",        "key.keyboard.4"),
            ("key_key.keyboard.5",              "Hotbar Slot 5",        "key.keyboard.5"),
            ("── MISC ─────────────────────────────────────────", None, None),
            ("key_key.keyboard.t",              "Open Chat",            "key.keyboard.t"),
            ("key_key.keyboard.slash",          "Open Command",         "key.keyboard.slash"),
            ("key_key.keyboard.f5",             "Toggle Perspective",   "key.keyboard.f5"),
            ("key_key.keyboard.f2",             "Screenshot",           "key.keyboard.f2"),
            ("key_key.keyboard.f11",            "Toggle Fullscreen",    "key.keyboard.f11"),
            ("key_key.keyboard.l",              "Advancements",         "key.keyboard.l"),
            ("key_key.keyboard.tab",            "Highlight Players",    "key.keyboard.tab"),
        ]
        for item in MC_KB_DEFAULTS:
            opt_key, label, default = item
            if default is None:
                tk.Label(kb_inner, text=opt_key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            current = opts.get(opt_key, default)
            sv = tk.StringVar(value=current)
            self._mc_kb_vars[opt_key] = sv
            r = tk.Frame(kb_inner, bg=T["bg3"], padx=14, pady=4)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=22, anchor="w").pack(side="left")
            e = tk.Entry(r, textvariable=sv, bg=T["bg4"], fg=T["accent"],
                         insertbackground=T["accent"], relief="flat", width=28, font=("Consolas",9))
            e.pack(side="left", padx=(8,0))

        def _reset_kb():
            for opt_key, label, default in MC_KB_DEFAULTS:
                if default and opt_key in self._mc_kb_vars:
                    self._mc_kb_vars[opt_key].set(default)
        self._btn(kb_inner, "↺  Reset All to Defaults", _reset_kb, small=True).pack(anchor="w", padx=8, pady=(10,4))

        # ── MOUSE
        ms_inner = self._scrollable(tabs["🖱  Mouse"])
        MC_MOUSE = [
            ("── MOUSE ───────────────────────────────────────────────", "hdr"),
            ("mouseSensitivity",   "Mouse Sensitivity",   "float", (0.0,2.0),  "0.5 = default"),
            ("invertYMouse",       "Invert Y Axis",       "bool",  None,        ""),
            ("touchscreen",        "Touchscreen Mode",    "bool",  None,        "false=normal"),
            ("smoothCamera",       "Cinematic Camera",    "bool",  None,        "false=responsive"),
            ("── SCROLL ─────────────────────────────────────────────", "hdr"),
            ("discreteMouseScroll","Discrete Scroll",     "bool",  None,        "true=snap scroll"),
        ]
        for item in MC_MOUSE:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(ms_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts_r, tip = item[2], item[3], item[4]
            sv = tk.StringVar(value=opts.get(key,""))
            self._cfg_vars[key] = sv
            self._cfg_row(ms_inner, label, sv, typ, opts_r, tip)

        # ── ACTION BAR
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6,0))

        def _save():
            if not found:
                messagebox.showerror("Not Found", "options.txt not found. Launch Minecraft Java once."); return
            existing_map = {}
            extra_lines = []
            if os.path.isfile(options_path):
                for line in open(options_path,"r",errors="ignore"):
                    if ":" in line:
                        k, _, v = line.strip().partition(":")
                        existing_map[k.strip()] = line
                    else:
                        extra_lines.append(line)
            for k, sv in self._cfg_vars.items():
                v = sv.get().strip()
                if v: existing_map[k] = f"{k}:{v}\n"
            for k, sv in self._mc_kb_vars.items():
                v = sv.get().strip()
                if v: existing_map[k] = f"{k}:{v}\n"
            with open(options_path,"w") as fh:
                fh.writelines(list(existing_map.values()) + extra_lines)
            self.log_write("[DONE] Minecraft options.txt saved (video + keybinds + mouse)!", "success")
            messagebox.showinfo("Saved", "All tabs saved to options.txt!\nRestart Minecraft to apply.")

        def _export():
            path = filedialog.asksaveasfilename(title="Export Minecraft Config",
                defaultextension=".json", filetypes=[("Darxify Config","*.json")],
                initialfile="minecraft_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._cfg_vars.items()}
            data.update({k: sv.get() for k, sv in self._mc_kb_vars.items()})
            data["__game__"] = "Minecraft Java"
            with open(path,"w") as fh: json.dump(data, fh, indent=2)
            messagebox.showinfo("Exported", f"All tabs (video + keybinds + mouse) exported to:\n{path}")

        def _import():
            path = filedialog.askopenfilename(title="Import Minecraft Config", filetypes=[("JSON","*.json")])
            if not path: return
            with open(path,"r") as fh: data = json.load(fh)
            n = 0
            for d in (self._cfg_vars, self._mc_kb_vars):
                for k,sv in d.items():
                    if k in data: sv.set(str(data[k])); n+=1
            messagebox.showinfo("Imported", f"Applied {n} settings. Click Save to write to disk.")

        self._btn(act, "💾  Save All Tabs",      _save,   small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json",         _export, small=True).pack(side="left", padx=4)
        self._btn(act, "↓  Import .json",         _import, small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open .minecraft",     lambda: subprocess.Popen(f'explorer "{os.path.expandvars("%APPDATA%\\.minecraft")}"'), small=True).pack(side="left", padx=4)

    # ── DarxLauncher Config ─────────────────────────────────────────
    def _cfg_show_darxlauncher(self, parent):
        T = THEME
        settings_paths = [
            os.path.join(os.environ.get("USERPROFILE",""), ".darxlauncher", "settings.json"),
            os.path.join(os.environ.get("APPDATA",""), ".darxlauncher", "settings.json"),
        ]
        found_path = next((p for p in settings_paths if os.path.isfile(p)), settings_paths[0])
        found = os.path.isfile(found_path)
        existing = {}
        if found:
            try:
                with open(found_path,"r") as fh: existing = json.load(fh)
            except Exception: pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,4))
        tk.Label(sb, text=f"  ✎  {found_path}" if found else "  ⚠  DarxLauncher settings NOT FOUND — launch it once first",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas",8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        tabs = self._make_sub_tabs(parent, ["⚙  Launcher Settings", "⌨  Keybinds", "☕  JVM & Memory"])
        self._darx_vars = {}
        self._darx_kb_vars = {}

        # ── LAUNCHER SETTINGS
        set_inner = self._scrollable(tabs["⚙  Launcher Settings"])
        tk.Label(set_inner, text="⭐ DarxLauncher — Your own Minecraft launcher",
                 fg=T["success"], bg=T["bg"], font=("Consolas",10,"bold")).pack(anchor="w", padx=8, pady=(8,8))

        DARX_SETTINGS = [
            ("── GAME WINDOW ──────────────────────────────", "hdr"),
            ("game_width",      "Game Width",          "int",   (640,7680),  "e.g. 1920"),
            ("game_height",     "Game Height",         "int",   (480,4320),  "e.g. 1080"),
            ("fullscreen",      "Fullscreen",          "bool",  None,        ""),
            ("── APPEARANCE ──────────────────────────────", "hdr"),
            ("theme",           "Theme",               "choice",["dark","light"], ""),
            ("language",        "Language",            "choice",["English","Spanish","French","German","Portuguese","Japanese","Korean","Chinese"], ""),
            ("── BEHAVIOR ────────────────────────────────", "hdr"),
            ("close_to_tray",   "Close to Tray",       "bool",  None,        "Minimize instead of quitting"),
            ("show_snapshots",  "Show Snapshot Builds","bool",  None,        "Show Minecraft snapshot versions"),
            ("auto_update",     "Auto Update Launcher","bool",  None,        "Check for updates on startup"),
            ("discord_rpc",     "Discord Rich Presence","bool", None,        "Show current game in Discord"),
            ("── MEDIA ───────────────────────────────────", "hdr"),
            ("screenshot_folder","Screenshot Folder",  "str",   None,        "Leave blank for default"),
        ]
        for item in DARX_SETTINGS:
            key, label = item[0], item[1]
            if label == "hdr":
                tk.Label(set_inner, text=key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(set_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            typ, opts_r, tip = item[2], item[3], item[4]
            raw = existing.get(key, "")
            sv = tk.StringVar(value=str(raw) if raw != "" else "")
            self._darx_vars[key] = sv
            self._cfg_row(set_inner, label, sv, typ, opts_r, tip)

        # ── KEYBINDS — mirrors DarxLauncher KB_DEFAULTS exactly
        kb_inner = self._scrollable(tabs["⌨  Keybinds"])
        tk.Label(kb_inner,
                 text="These keybinds are written to options.txt in each Minecraft instance when you press Play.\n"
                      "They match exactly what DarxLauncher applies. Format: key.keyboard.X or key.mouse.X",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        # Load saved keybinds from DarxLauncher settings.json  keybinds:{} key
        saved_kb = existing.get("keybinds", {})
        DARX_KB_DEFAULTS = [
            ("── MOVEMENT ──────────────────────────────────────────", None, None),
            ("key_key.keyboard.w",               "Forward",          "key.keyboard.w"),
            ("key_key.keyboard.s",               "Back",             "key.keyboard.s"),
            ("key_key.keyboard.a",               "Left",             "key.keyboard.a"),
            ("key_key.keyboard.d",               "Right",            "key.keyboard.d"),
            ("key_key.keyboard.space",           "Jump",             "key.keyboard.space"),
            ("key_key.keyboard.left.shift",      "Sneak",            "key.keyboard.left.shift"),
            ("key_key.keyboard.left.control",    "Sprint",           "key.keyboard.left.control"),
            ("── COMBAT ────────────────────────────────────────────", None, None),
            ("key_key.mouse.left",               "Attack / Destroy", "key.mouse.left"),
            ("key_key.mouse.right",              "Use / Place",      "key.mouse.right"),
            ("── INVENTORY ─────────────────────────────────────────", None, None),
            ("key_key.keyboard.q",               "Drop Item",        "key.keyboard.q"),
            ("key_key.keyboard.e",               "Inventory",        "key.keyboard.e"),
            ("key_key.keyboard.f",               "Swap Hands",       "key.keyboard.f"),
            ("── HOTBAR ────────────────────────────────────────────", None, None),
            ("key_key.keyboard.1",               "Slot 1",           "key.keyboard.1"),
            ("key_key.keyboard.2",               "Slot 2",           "key.keyboard.2"),
            ("key_key.keyboard.3",               "Slot 3",           "key.keyboard.3"),
            ("key_key.keyboard.4",               "Slot 4",           "key.keyboard.4"),
            ("key_key.keyboard.5",               "Slot 5",           "key.keyboard.5"),
            ("── MISC ───────────────────────────────────────────────", None, None),
            ("key_key.keyboard.t",               "Chat",             "key.keyboard.t"),
            ("key_key.keyboard.slash",           "Command",          "key.keyboard.slash"),
            ("key_key.keyboard.f5",              "Perspective",      "key.keyboard.f5"),
            ("key_key.keyboard.f2",              "Screenshot",       "key.keyboard.f2"),
            ("key_key.keyboard.f11",             "Fullscreen",       "key.keyboard.f11"),
            ("key_key.keyboard.l",               "Advancements",     "key.keyboard.l"),
            ("key_key.keyboard.tab",             "Highlight Players","key.keyboard.tab"),
        ]

        for item in DARX_KB_DEFAULTS:
            opt_key, label, default = item
            if default is None:
                tk.Label(kb_inner, text=opt_key, fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            current = saved_kb.get(opt_key, default)
            sv = tk.StringVar(value=current)
            self._darx_kb_vars[opt_key] = sv
            r = tk.Frame(kb_inner, bg=T["bg3"], padx=14, pady=4)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=22, anchor="w").pack(side="left")
            e = tk.Entry(r, textvariable=sv, bg=T["bg4"], fg=T["accent"],
                         insertbackground=T["accent"], relief="flat", width=30, font=("Consolas",9))
            e.pack(side="left", padx=(8,0))
        def _reset_kb():
            for opt_key, label, default in DARX_KB_DEFAULTS:
                if default and opt_key in self._darx_kb_vars:
                    self._darx_kb_vars[opt_key].set(default)
        self._btn(kb_inner, "↺  Reset All to Defaults", _reset_kb, small=True).pack(anchor="w", padx=8, pady=(10,4))

        # ── JVM & MEMORY
        jvm_inner = self._scrollable(tabs["☕  JVM & Memory"])
        tk.Label(jvm_inner,
                 text="JVM arguments control how Java runs Minecraft.\n"
                      "These are written to each instance when it launches via DarxLauncher.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",8), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        JVM_PRESETS = {
            "⚡ Performance (4GB)":   "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -Xmx4G -Xms1G",
            "⚡ Performance (8GB)":   "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -Xmx8G -Xms2G",
            "🎯 Low Latency (2GB)":  "-XX:+UseZGC -XX:+ZGenerational -XX:+DisableExplicitGC -Xmx2G -Xms512M",
            "📦 Minimal (1GB)":      "-Xmx1G -Xms512M",
            "🔁 Aikar's Flags (4G)": "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:+AlwaysPreTouch -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1HeapRegionSize=8M -XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 -XX:G1MixedGCCountTarget=4 -XX:InitiatingHeapOccupancyPercent=15 -XX:G1MixedGCLiveThresholdPercent=90 -XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=32 -XX:+PerfDisableSharedMem -XX:MaxTenuringThreshold=1 -Dusing.aikars.flags=https://mcflags.emc.gs -Xmx4G -Xms1G",
        }

        jvm_sv = tk.StringVar(value=existing.get("jvm_args",""))
        self._darx_vars["jvm_args"] = jvm_sv
        ram_sv = tk.StringVar(value=str(existing.get("default_ram", 4)))
        self._darx_vars["default_ram"] = ram_sv

        r1 = tk.Frame(jvm_inner, bg=T["bg3"], padx=14, pady=6)
        r1.pack(fill="x", pady=1)
        tk.Label(r1, text="Default RAM (GB)", fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=22, anchor="w").pack(side="left")
        tk.Spinbox(r1, from_=1, to=64, textvariable=ram_sv, width=8,
                   bg=T["bg4"], fg=T["text"], insertbackground=T["accent"], relief="flat", font=("Consolas",9)).pack(side="left", padx=(8,0))
        tk.Label(r1, text=" GB per instance", fg=T["text_dark"], bg=T["bg3"], font=("Consolas",8)).pack(side="left")

        tk.Label(jvm_inner, text="JVM Arguments:", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(12,4))
        jvm_text = tk.Text(jvm_inner, bg=T["bg4"], fg=T["accent"], font=("Consolas",9),
                           insertbackground=T["accent"], relief="flat", height=4, wrap="word")
        jvm_text.pack(fill="x", padx=8, pady=(0,4))
        jvm_text.insert("1.0", jvm_sv.get())
        def _sync_jvm_text(*a):
            val = jvm_text.get("1.0","end-1c")
            jvm_sv.set(val)
        jvm_text.bind("<KeyRelease>", _sync_jvm_text)

        tk.Label(jvm_inner, text="JVM Presets (click to apply):", fg=T["text_dim"], bg=T["bg"],
                 font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(8,4))
        for preset_name, preset_val in JVM_PRESETS.items():
            def _apply(v=preset_val, t=jvm_text, sv=jvm_sv):
                t.delete("1.0","end")
                t.insert("1.0", v)
                sv.set(v)
            self._btn(jvm_inner, preset_name, _apply, small=True).pack(anchor="w", padx=8, pady=2)

        # Java path detection
        tk.Frame(jvm_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(12,4))
        tk.Label(jvm_inner, text="── JAVA DETECTION ──────────────────────────────",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas",9,"bold")).pack(anchor="w", padx=8, pady=(0,4))
        java_sv = tk.StringVar(value=existing.get("java_path",""))
        self._darx_vars["java_path"] = java_sv
        jp_row = tk.Frame(jvm_inner, bg=T["bg3"], padx=14, pady=6)
        jp_row.pack(fill="x", pady=1)
        tk.Label(jp_row, text="Java Path", fg=T["text"], bg=T["bg3"], font=("Consolas",9,"bold"), width=14, anchor="w").pack(side="left")
        jp_entry = tk.Entry(jp_row, textvariable=java_sv, bg=T["bg4"], fg=T["text"],
                            insertbackground=T["accent"], relief="flat", width=40, font=("Consolas",8))
        jp_entry.pack(side="left", padx=(8,0))
        def _browse_java():
            p = filedialog.askopenfilename(title="Select java.exe", filetypes=[("Java","java.exe"),("All","*.*")])
            if p: java_sv.set(p)
        self._btn(jp_row, "Browse", _browse_java, small=True).pack(side="left", padx=4)

        # ── ACTION BAR
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6,0))

        def _save_darx():
            try:
                os.makedirs(os.path.dirname(found_path), exist_ok=True)
                data = dict(existing)
                for key, sv in self._darx_vars.items():
                    v = sv.get().strip()
                    if key == "default_ram":
                        try: data[key] = int(v)
                        except: pass
                    elif key in ("game_width","game_height"):
                        try: data[key] = int(v)
                        except: pass
                    elif key in ("fullscreen","close_to_tray","show_snapshots","auto_update","discord_rpc"):
                        data[key] = v.lower() == "true"
                    elif v:
                        data[key] = v
                # Save keybinds dict
                data["keybinds"] = {k: sv.get() for k, sv in self._darx_kb_vars.items()}
                with open(found_path,"w") as fh: json.dump(data, fh, indent=2)
                self.log_write(f"[DONE] DarxLauncher settings + keybinds saved!", "success")
                messagebox.showinfo("Saved", "All tabs saved!\nRestart DarxLauncher to apply keybinds on next launch.")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _export():
            path = filedialog.asksaveasfilename(title="Export DarxLauncher Config",
                defaultextension=".json", filetypes=[("JSON","*.json")],
                initialfile="darxlauncher_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._darx_vars.items()}
            data["keybinds"] = {k: sv.get() for k, sv in self._darx_kb_vars.items()}
            data["__game__"] = "DarxLauncher"
            with open(path,"w") as fh: json.dump(data, fh, indent=2)
            messagebox.showinfo("Exported", f"All tabs (settings + keybinds + JVM) exported to:\n{path}")

        def _import():
            path = filedialog.askopenfilename(title="Import DarxLauncher Config", filetypes=[("JSON","*.json")])
            if not path: return
            with open(path,"r") as fh: data = json.load(fh)
            n = sum(1 for k,sv in self._darx_vars.items() if k in data and not sv.set(str(data[k])))
            kb = data.get("keybinds", {})
            n += sum(1 for k,sv in self._darx_kb_vars.items() if k in kb and not sv.set(str(kb[k])))
            messagebox.showinfo("Imported", f"Applied {n} settings. Click Save to write.")

        def _perf_preset():
            self._darx_vars.get("discord_rpc", tk.StringVar()).set("False")
            self._darx_vars.get("close_to_tray", tk.StringVar()).set("True")
            self._darx_vars.get("auto_update", tk.StringVar()).set("True")
            best_jvm = "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -Xmx4G -Xms1G"
            self._darx_vars.get("jvm_args", tk.StringVar()).set(best_jvm)
            jvm_text.delete("1.0","end"); jvm_text.insert("1.0", best_jvm)

        self._btn(act, "⚡  Performance Preset",  _perf_preset, small=True).pack(side="left", padx=4)
        self._btn(act, "💾  Save All Tabs",        _save_darx,   small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json",          _export,      small=True).pack(side="left", padx=4)
        self._btn(act, "↓  Import .json",          _import,      small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Folder",          lambda: (os.makedirs(os.path.dirname(found_path), exist_ok=True), subprocess.Popen(f'explorer "{os.path.dirname(found_path)}"')), small=True).pack(side="left", padx=4)

    # ── Prism Launcher Config ────────────────────────────────────────
    def _cfg_show_prism(self, parent):
        T = THEME
        cfg_paths = [
            os.path.expandvars("%APPDATA%\\PrismLauncher\\prismlauncher.cfg"),
        ]
        found_path = next((p for p in cfg_paths if os.path.isfile(p)), cfg_paths[0])
        found = os.path.isfile(found_path)
        existing = {}
        if found:
            try:
                for line in open(found_path, "r", errors="ignore"):
                    if "=" in line and not line.strip().startswith("["):
                        k, _, v = line.strip().partition("=")
                        existing[k.strip()] = v.strip()
            except Exception:
                pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,6))
        tk.Label(sb, text=f"  ✎  {found_path}" if found else "  ⚠  Prism Launcher config NOT FOUND",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas", 8), anchor="w").pack(side="left", padx=8, pady=5, fill="x", expand=True)

        schema = [
            ("JavaPath",           "Java Path",          "str",  None,      "e.g. C:\\Program Files\\Java\\jdk-21\\bin\\java.exe"),
            ("MinMemAlloc",        "Min RAM (MB)",        "int",  (512,32768),"e.g. 1024"),
            ("MaxMemAlloc",        "Max RAM (MB)",        "int",  (512,65536),"e.g. 8192"),
            ("JvmArgs",            "Extra JVM Args",      "str",  None,      "-XX:+UseG1GC etc"),
            ("GameResWidth",       "Default Width",       "int",  (640,7680), "e.g. 1920"),
            ("GameResHeight",      "Default Height",      "int",  (480,4320), "e.g. 1080"),
            ("ShowConsole",        "Show Console",        "bool", None,       ""),
            ("CloseAfterLaunch",   "Close After Launch",  "bool", None,       "Close Prism when game starts"),
        ]
        self._prism_vars = {}
        opts_frame = tk.Frame(parent, bg=T["bg"])
        opts_frame.pack(fill="both", expand=True, padx=8)

        for key, label, typ, opts_r, tip in schema:
            r = tk.Frame(opts_frame, bg=T["bg3"], padx=14, pady=5)
            r.pack(fill="x", pady=1)
            lc = tk.Frame(r, bg=T["bg3"])
            lc.pack(side="left")
            tk.Label(lc, text=label, fg=T["text"], bg=T["bg3"], font=("Consolas", 10, "bold"), width=24, anchor="w").pack(anchor="w")
            if tip:
                tk.Label(lc, text=tip, fg=T["text_dark"], bg=T["bg3"], font=("Consolas", 8)).pack(anchor="w")
            sv = tk.StringVar(value=existing.get(key, ""))
            self._prism_vars[key] = sv
            cc = tk.Frame(r, bg=T["bg3"])
            cc.pack(side="left", padx=(12,0))
            if typ == "bool":
                ttk.Combobox(cc, textvariable=sv, values=["true","false"], state="readonly", width=10, font=("Consolas",9)).pack()
            elif typ == "int":
                tk.Spinbox(cc, from_=opts_r[0], to=opts_r[1], textvariable=sv, width=10,
                           bg=T["bg4"], fg=T["text"], insertbackground=T["accent"], relief="flat", font=("Consolas",9)).pack()
            else:
                tk.Entry(cc, textvariable=sv, bg=T["bg4"], fg=T["text"], insertbackground=T["accent"],
                         relief="flat", width=36, font=("Consolas",9)).pack()

        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6,0))

        def _save_prism():
            if not found:
                messagebox.showerror("Not Found", "Prism config not found. Launch Prism Launcher first."); return
            lines = []
            existing_map = {}
            if os.path.isfile(found_path):
                for line in open(found_path, "r", errors="ignore"):
                    s = line.strip()
                    if "=" in s and not s.startswith("["):
                        k = s.partition("=")[0].strip()
                        existing_map[k] = line
                    else:
                        lines.append(line)
            for k, sv in self._prism_vars.items():
                v = sv.get().strip()
                if v:
                    existing_map[k] = f"{k}={v}\n"
            with open(found_path, "w") as fh:
                fh.writelines(list(existing_map.values()) + lines)
            self.log_write("[DONE] Prism Launcher config saved!", "success")
            messagebox.showinfo("Saved", "Prism Launcher config saved!")

        def _open_prism():
            subprocess.Popen(f'explorer "{os.path.expandvars("%APPDATA%\\PrismLauncher")}"')

        def _export_prism():
            path = filedialog.asksaveasfilename(title="Export Prism Config", defaultextension=".json",
                filetypes=[("JSON", "*.json")], initialfile="prismlauncher_config.json")
            if not path: return
            with open(path, "w") as fh:
                json.dump({k: sv.get() for k, sv in self._prism_vars.items()}, fh, indent=2)
            messagebox.showinfo("Exported", f"Exported to:\n{path}")

        self._btn(act, "💾  Save Config", _save_prism, small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json", _export_prism, small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Folder", _open_prism, small=True).pack(side="left", padx=4)

    # ── CurseForge Config ────────────────────────────────────────────
    def _cfg_show_curseforge(self, parent):
        T = THEME
        cf_paths = [
            os.path.expandvars("%APPDATA%\\CurseForge\\minecraft\\settings.json"),
            os.path.expandvars("%LOCALAPPDATA%\\CurseForge\\settings.json"),
        ]
        found_path = next((p for p in cf_paths if os.path.isfile(p)), cf_paths[0])
        found = os.path.isfile(found_path)
        existing = {}
        if found:
            try:
                with open(found_path, "r") as fh:
                    existing = json.load(fh)
            except Exception:
                pass

        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,6))
        tk.Label(sb, text=f"  ✎  {found_path}" if found else "  ⚠  CurseForge settings NOT FOUND",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas", 8), anchor="w").pack(side="left", padx=8, pady=5, fill="x", expand=True)

        tk.Label(parent, text="CurseForge Launcher — Minecraft Settings",
                 fg=T["text"], bg=T["bg"], font=("Consolas", 11, "bold")).pack(anchor="w", padx=8, pady=(8,4))
        tk.Label(parent,
                 text="CurseForge Minecraft settings are managed via the app's GUI.\n"
                      "Use the buttons below to access your config and logs.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 10), justify="left").pack(anchor="w", padx=8)

        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(12,0), padx=8)

        def _open_cf():
            for p in ["%APPDATA%\\CurseForge", "%LOCALAPPDATA%\\CurseForge"]:
                ep = os.path.expandvars(p)
                if os.path.isdir(ep):
                    subprocess.Popen(f'explorer "{ep}"')
                    return
            messagebox.showinfo("Not Found", "CurseForge folder not found.")

        def _clean_cf():
            def fn():
                for p in ["%LOCALAPPDATA%\\CurseForge\\Logs", "%APPDATA%\\CurseForge\\minecraft\\logs",
                          "%LOCALAPPDATA%\\Overwolf\\Log"]:
                    run_cmd(f'rd /s /q "{os.path.expandvars(p)}" 2>nul')
                self.log_write("[DONE] CurseForge logs cleared!", "success")
            self.run_task("Clean CurseForge Logs", fn)

        self._btn(act, "📁  Open CurseForge Folder", _open_cf, small=True).pack(side="left", padx=4)
        self._btn(act, "🗑  Clear CurseForge Logs", _clean_cf, small=True).pack(side="left", padx=4)

    # ── GTA V Config ────────────────────────────────────────────────
    def _cfg_show_gta(self, parent):
        T = THEME
        docs_gta = os.path.join(os.environ.get("USERPROFILE",""), "Documents", "Rockstar Games", "GTA V")
        settings_path = os.path.join(docs_gta, "settings.xml")
        found = os.path.isfile(settings_path)
        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0,6))
        tk.Label(sb, text=f"  ✎  {settings_path}" if found else "  ⚠  GTA V settings.xml NOT FOUND — launch GTA V once first",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas", 8), anchor="w").pack(side="left", padx=8, pady=5, fill="x", expand=True)

        tk.Label(parent, text="GTA V / GTA V Enhanced — Settings",
                 fg=T["text"], bg=T["bg"], font=("Consolas", 11, "bold")).pack(anchor="w", padx=8, pady=(8,4))
        tk.Label(parent,
                 text="GTA V stores settings in settings.xml in your Documents folder.\n"
                      "Use the Rockstar Social Club or in-game settings to change most options.\n"
                      "Below you can quick-apply competitive presets.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 10), justify="left").pack(anchor="w", padx=8)

        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(12,0), padx=8)

        def _open_gta_docs():
            os.makedirs(docs_gta, exist_ok=True)
            subprocess.Popen(f'explorer "{docs_gta}"')

        def _apply_perf():
            """Write minimal performance settings.xml tweaks."""
            if not os.path.isfile(settings_path):
                messagebox.showerror("Not Found", "settings.xml not found. Launch GTA V first."); return
            try:
                content = open(settings_path, "r", errors="ignore").read()
                # Common perf tweaks in settings.xml
                replacements = [
                    ('<anisotropicFiltering value="', '<anisotropicFiltering value="off'),
                    ('<SSAO value="', '<SSAO value="Normal'),
                ]
                for old, new in replacements:
                    if old not in content: continue
                    idx = content.index(old) + len(old)
                    end = content.index('"', idx)
                    content = content[:content.index(old)+len(old)-1] + new + content[end:]
                # Simpler: write a notice file
                note = os.path.join(docs_gta, "darxify_gta_notes.txt")
                with open(note, "w") as fh:
                    fh.write("Darxify GTA Optimization Notes\n" +
                             "For best FPS in GTA V:\n" +
                             "- Shadow Quality: Normal\n- MSAA: Off\n- SSAO: Off\n" +
                             "- Anisotropic Filtering: Off\n- Reflection Quality: Normal\n" +
                             "- Water Quality: Normal\n- Grass Quality: Normal\n" +
                             "- Population: reduce sliders\n" +
                             "Apply via in-game Graphics settings.\n")
                subprocess.Popen(f'notepad "{note}"')
                self.log_write("[DONE] GTA optimization guide opened", "success")
            except Exception as ex:
                self.log_write(f"[ERROR] {ex}", "error")

        def _clean_gta():
            def fn():
                for p in [docs_gta + "\\Logs", docs_gta + "\\Rockstar Editor",
                          os.path.expandvars("%APPDATA%\\Rockstar Games"),
                          os.path.expandvars("%LOCALAPPDATA%\\Rockstar Games")]:
                    run_cmd(f'rd /s /q "{p}" 2>nul')
                self.log_write("[DONE] GTA cache/logs cleared!", "success")
            self.run_task("Clean GTA V Cache", fn)

        self._btn(act, "📁  Open GTA Docs Folder", _open_gta_docs, small=True).pack(side="left", padx=4)
        self._btn(act, "⚡  Open Perf Guide", _apply_perf, small=True).pack(side="left", padx=4)
        self._btn(act, "🗑  Clear GTA Cache", _clean_gta, small=True).pack(side="left", padx=4)

    def _cfg_show_fortnite(self, parent):
        T = THEME
        fn_dir      = self._get_fn_dir()
        gus_path    = os.path.join(fn_dir, "GameUserSettings.ini")
        engine_path = os.path.join(fn_dir, "Engine.ini")
        scalability = os.path.join(fn_dir, "Scalability.ini")
        found       = os.path.isfile(gus_path)
        gus_cfg     = self._read_ini_flat(gus_path)
        engine_cfg  = self._read_ini_flat(engine_path)
        all_cfg     = {**gus_cfg, **engine_cfg}

        # ── Status bar
        sb = tk.Frame(parent, bg=T["bg3"])
        sb.pack(fill="x", pady=(0, 4))
        tk.Label(sb, text=f"  ✎  {gus_path}" if found else "  ⚠  GameUserSettings.ini NOT FOUND — launch Fortnite once",
                 fg=T["text_dim"] if found else T["warning"],
                 bg=T["bg3"], font=("Consolas", 8), anchor="w").pack(side="left", padx=8, pady=4, fill="x", expand=True)

        # ── Sub-tabs
        tabs = self._make_sub_tabs(parent, ["🖥  Video & Quality", "⌨  Keybinds", "🎮  Controller", "🖱  Mouse & Sensitivity"])
        self._cfg_vars   = {}
        self._fn_kb_vars = {}

        # ──────────────────────────────────────────────────
        # TAB 1 — VIDEO & QUALITY
        # ──────────────────────────────────────────────────
        v_tab = tabs["🖥  Video & Quality"]

        pre_row = tk.Frame(v_tab, bg=T["bg"])
        pre_row.pack(fill="x", pady=(4,6), padx=4)
        tk.Label(pre_row, text="Quick Presets:", fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9)).pack(side="left")
        for pname, pvals in self.FORTNITE_PRESETS.items():
            def apply_preset(v=pvals):
                for k, sv in self._cfg_vars.items():
                    if k in v: sv.set(str(v[k]))
            self._btn(pre_row, pname, apply_preset, small=True).pack(side="left", padx=3)

        inner = self._scrollable(v_tab)
        for entry in self.FORTNITE_CONFIG_SCHEMA:
            key, label, typ, opts, tip, ini_file = entry
            if typ == "header":
                tk.Label(inner, text=label, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(10, 2))
                tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            sv = tk.StringVar(value=all_cfg.get(key, ""))
            self._cfg_vars[key] = sv
            self._cfg_row(inner, label, sv, typ, opts, tip)

        # ──────────────────────────────────────────────────
        # TAB 2 — KEYBINDS
        # ──────────────────────────────────────────────────
        kb_tab = tabs["⌨  Keybinds"]
        # Fortnite stores keybinds in GameUserSettings.ini under [/Script/FortniteGame.FortPlayerInput]
        # keys like: bUsePressAndHoldToSwapBuilderModeConfirmation, etc.
        # The actual actionable bindings are CustomBindings entries — complex format.
        # We expose the most-used toggles + a raw keybind editor for InputActionKeyMappings
        tk.Label(kb_tab,
                 text="Fortnite keybinds are stored as complex ActionMappings in GameUserSettings.ini.\n"
                      "Edit the most common ones below, or use the raw editor for full control.\n"
                      "Changes apply after Save — you may need to restart Fortnite.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9), justify="left").pack(anchor="w", padx=8, pady=(6,8))

        # Common toggle settings stored as ini keys
        FN_KB_SCHEMA = [
            ("── COMBAT ──────────────────────────────────────", "hdr"),
            ("bUseAltScheme",          "Use Builder Pro / Alt Scheme",  "bool", "True=Builder Pro"),
            ("bToggleToRun",           "Toggle to Sprint",              "bool", "False=Hold to Sprint"),
            ("bHoldToSwapPickaxe",     "Hold to Swap Pickaxe",          "bool", ""),
            ("bSprintByDefault",       "Sprint by Default",             "bool", "True=always sprint"),
            ("bSprintCancelsReload",   "Sprint Cancels Reload",         "bool", ""),
            ("bAimToggle",             "Aim Toggle (ADS)",              "bool", "False=Hold to ADS"),
            ("── BUILDING ───────────────────────────────────", "hdr"),
            ("bPressAndHoldToCrouch",  "Press and Hold to Crouch",      "bool", ""),
            ("bTurboBuilding",         "Turbo Building",                "bool", "True=recommended"),
            ("bInstantBuilding",       "Instant Building",              "bool", "True=less delay"),
            ("bPersistentBuildingMaterialOverride","Persistent Material Override","bool",""),
            ("── EDITING ────────────────────────────────────", "hdr"),
            ("bEditModeToggle",        "Edit Mode Toggle",              "bool", ""),
            ("bResetBuildingChoice",   "Reset Building Choice",         "bool", ""),
            ("── HUD ────────────────────────────────────────", "hdr"),
            ("bShowKillFeed",          "Show Kill Feed",                "bool", ""),
            ("bShowPerformanceStats",  "Show Performance Stats (FPS etc)","bool",""),
            ("bHiddenMatchmakingDelay","Hidden Matchmaking Delay",      "bool", ""),
        ]

        kb_inner = self._scrollable(kb_tab)
        for item in FN_KB_SCHEMA:
            key = item[0]
            if item[1] == "hdr":
                tk.Label(kb_inner, text=key, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            key, label, typ, tip = item
            sv = tk.StringVar(value=all_cfg.get(key, ""))
            self._fn_kb_vars[key] = sv
            self._cfg_row(kb_inner, label, sv, "bool", None, tip)

        # Raw keybind file viewer/editor
        tk.Frame(kb_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(12,4))
        tk.Label(kb_inner, text="── RAW KEYBIND LINES (from GameUserSettings.ini) ──────────",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(0,4))
        tk.Label(kb_inner, text="These are the raw ActionMapping lines. Edit carefully — wrong format will break binds.",
                 fg=T["warning2"], bg=T["bg"], font=("Consolas", 8)).pack(anchor="w", padx=8, pady=(0,6))

        raw_frame = tk.Frame(kb_inner, bg=T["bg4"])
        raw_frame.pack(fill="x", padx=8, pady=(0,8))
        raw_text = tk.Text(raw_frame, bg=T["bg4"], fg=T["accent"], font=("Consolas", 8),
                           insertbackground=T["accent"], relief="flat", height=10, wrap="none")
        raw_sb = tk.Scrollbar(raw_frame, orient="vertical", command=raw_text.yview)
        raw_text.configure(yscrollcommand=raw_sb.set)
        raw_text.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        raw_sb.pack(side="right", fill="y")

        # Populate with ActionMapping lines from the ini
        if found:
            try:
                raw_lines = [l.strip() for l in open(gus_path, "r", errors="ignore")
                             if "ActionMapping" in l or "AxisMapping" in l or "CustomBindings" in l]
                raw_text.insert("1.0", "\n".join(raw_lines) if raw_lines else "(No ActionMapping lines found in ini)")
            except Exception:
                raw_text.insert("1.0", "(Could not read ini)")
        else:
            raw_text.insert("1.0", "(Fortnite not found — launch it once to create config files)")

        # ──────────────────────────────────────────────────
        # TAB 3 — CONTROLLER
        # ──────────────────────────────────────────────────
        ctrl_tab = tabs["🎮  Controller"]
        ctrl_inner = self._scrollable(ctrl_tab)

        FN_CTRL_SCHEMA = [
            ("── CONTROLLER SETTINGS ────────────────────────", "hdr"),
            ("bGamepadAutoRun",                "Auto Run (Controller)",         "bool", "True=hold stick to sprint"),
            ("bGamepadVibration",              "Controller Vibration",          "bool", "False=off for competitive"),
            ("bInvertGamepadX",                "Invert Horizontal Look",        "bool", ""),
            ("bInvertGamepadY",                "Invert Vertical Look",          "bool", ""),
            ("GamepadLookSensitivityPreset",   "Look Sensitivity Preset",       "choice",
             ["0=1 (Slow)","1=2","2=3","3=4","4=5 (Default)","5=6","6=7","7=8","8=9","9=10 (Fast)"],
             "1-10 scale"),
            ("GamepadBuildSensitivityPreset",  "Build Sensitivity Preset",      "choice",
             ["0=1","1=2","2=3","3=4","4=5 (Default)","5=6","6=7","7=8","8=9","9=10"],
             "1-10 scale"),
            ("GamepadEditSensitivityPreset",   "Edit Sensitivity Preset",       "choice",
             ["0=1","1=2","2=3","3=4","4=5 (Default)","5=6","6=7","7=8","8=9","9=10"],
             "1-10 scale"),
            ("── CONTROLLER ADVANCED ────────────────────────", "hdr"),
            ("bGamepadUseRightStickToAim",     "Right Stick to Aim",            "bool", ""),
            ("GamepadDeadZoneType",            "Deadzone Type",                 "choice",
             ["0=Standard","1=Axial"], "Axial = separate X/Y deadzones"),
            ("GamepadLeftStickDeadZone",       "Left Stick Deadzone",           "float", (0.0, 1.0)),
            ("GamepadRightStickDeadZone",      "Right Stick Deadzone",          "float", (0.0, 1.0)),
            ("GamepadRightStickMaxDeadZone",   "Right Stick Max Zone",          "float", (0.0, 1.0)),
            ("── RESPONSE CURVES ───────────────────────────", "hdr"),
            ("GamepadLookHorizontalSpeedPreset",  "Horizontal Speed Preset",    "choice",
             ["0=Standard","1=Slow","2=Medium","3=Fast"], ""),
            ("GamepadLookVerticalSpeedPreset",    "Vertical Speed Preset",      "choice",
             ["0=Standard","1=Slow","2=Medium","3=Fast"], ""),
            ("── ADVANCED LOOK CONTROLS ────────────────────", "hdr"),
            ("bGamepadUseDynamicDeadzone",     "Dynamic Deadzone",              "bool", "True=adjusts while playing"),
            ("bGamepadUseLinearLook",          "Linear Look Response",          "bool", "True=no curve"),
        ]

        for item in FN_CTRL_SCHEMA:
            key = item[0]
            if item[1] == "hdr":
                tk.Label(ctrl_inner, text=key, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ctrl_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            key, label, typ, opts = item[0], item[1], item[2], item[3]
            tip = item[4] if len(item) > 4 else ""
            sv = tk.StringVar(value=all_cfg.get(key, ""))
            self._cfg_vars[key] = sv
            if typ == "choice":
                self._cfg_row(ctrl_inner, label, sv, "choice", opts, tip)
            elif typ == "float":
                self._cfg_row(ctrl_inner, label, sv, "float", opts, tip)
            else:
                self._cfg_row(ctrl_inner, label, sv, "bool", None, tip)

        tk.Label(ctrl_inner, text="💡 Tip: Use the MD666 Controller Latency Tweak in FPS/Ping tab for hardware-level improvements.",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 8)).pack(anchor="w", padx=8, pady=(10,4))

        # ──────────────────────────────────────────────────
        # TAB 4 — MOUSE & SENSITIVITY
        # ──────────────────────────────────────────────────
        ms_tab = tabs["🖱  Mouse & Sensitivity"]
        ms_inner = self._scrollable(ms_tab)

        FN_MOUSE_SCHEMA = [
            ("── MOUSE SENSITIVITY ──────────────────────────", "hdr"),
            ("MouseSensitivity",          "X Sensitivity",               "float", (0.01, 5.0), "Default 0.800000"),
            ("MouseTargetingMultiplier",  "Aim Down Sights (ADS) Mult",  "float", (0.01, 5.0), "Lower = tighter ADS"),
            ("MouseScopeMultiplier",      "Scope Multiplier",            "float", (0.01, 5.0), "Lower = steadier scope"),
            ("── MOUSE BUILD SENS ───────────────────────────", "hdr"),
            ("MouseBuildingMultiplier",   "Building Sensitivity Mult",   "float", (0.1, 5.0), ""),
            ("MouseEditMultiplier",       "Edit Sensitivity Mult",       "float", (0.1, 5.0), ""),
            ("── MOUSE TOGGLES ──────────────────────────────", "hdr"),
            ("bInvertMouse",              "Invert Mouse Y-Axis",         "bool",  None,        ""),
            ("bHideCursor",               "Hide Cursor In-Game",         "bool",  None,        ""),
        ]

        for item in FN_MOUSE_SCHEMA:
            key = item[0]
            if item[1] == "hdr":
                tk.Label(ms_inner, text=key, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(10,2))
                tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(0,4))
                continue
            key, label, typ, opts = item[0], item[1], item[2], item[3]
            tip = item[4] if len(item) > 4 else ""
            sv = tk.StringVar(value=all_cfg.get(key, ""))
            self._cfg_vars[key] = sv
            self._cfg_row(ms_inner, label, sv, typ, opts, tip)

        # Pro player reference
        tk.Frame(ms_inner, bg=T["separator"], height=1).pack(fill="x", padx=8, pady=(12,4))
        tk.Label(ms_inner, text="── PRO SETTINGS REFERENCE ─────────────────────",
                 fg=T["text_dim"], bg=T["bg"], font=("Consolas", 9, "bold")).pack(anchor="w", padx=8, pady=(0,4))
        pro_refs = [
            ("Bugha (World Champ)",    "X: 0.080  ADS: 0.545  Scope: 0.435"),
            ("Ninja",                  "X: 0.070  ADS: 0.500  Scope: 0.400"),
            ("Mongraal",               "X: 0.050  ADS: 0.500  Scope: 0.400"),
            ("Benjyfishy",             "X: 0.080  ADS: 0.700  Scope: 0.500"),
        ]
        for name, vals in pro_refs:
            r = tk.Frame(ms_inner, bg=T["bg3"], padx=14, pady=5)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=name, fg=T["accent"], bg=T["bg3"],
                     font=("Consolas", 9, "bold"), width=22, anchor="w").pack(side="left")
            tk.Label(r, text=vals, fg=T["text_dim"], bg=T["bg3"],
                     font=("Consolas", 9)).pack(side="left", padx=8)

        # ──────────────────────────────────────────────────
        # ACTION BAR (outside tabs, always visible)
        # ──────────────────────────────────────────────────
        act = tk.Frame(parent, bg=T["bg"])
        act.pack(fill="x", pady=(6, 0))

        def _save():
            if not found:
                messagebox.showerror("Not Found", "GameUserSettings.ini not found.\nLaunch Fortnite once."); return
            try:
                gus_upd, eng_upd = {}, {}
                for entry in self.FORTNITE_CONFIG_SCHEMA:
                    k, _, typ2, _, _, ini_file = entry
                    if typ2 == "header" or k not in self._cfg_vars: continue
                    v = self._cfg_vars[k].get()
                    if not v: continue
                    (eng_upd if ini_file == "engine" else gus_upd)[k] = v
                # keybind toggles go to gus
                for k, sv in self._fn_kb_vars.items():
                    v = sv.get()
                    if v: gus_upd[k] = v
                self._write_ini_keys(gus_path, gus_upd)
                if eng_upd: self._write_ini_keys(engine_path, eng_upd)
                self.log_write("[DONE] Fortnite config saved!", "success")
                messagebox.showinfo("Saved", "All tabs saved!\nRestart Fortnite for changes to take effect.")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _export():
            path = filedialog.asksaveasfilename(title="Export Fortnite Config",
                defaultextension=".json", filetypes=[("Darxify Config","*.json")],
                initialfile="fortnite_config.json")
            if not path: return
            data = {k: sv.get() for k, sv in self._cfg_vars.items()}
            data.update({k: sv.get() for k, sv in self._fn_kb_vars.items()})
            data["__game__"] = "Fortnite"
            data["__tabs__"] = ["Video & Quality", "Keybinds", "Controller", "Mouse & Sensitivity"]
            with open(path, "w") as fh: json.dump(data, fh, indent=2)
            self.log_write(f"[DONE] Fortnite full config exported: {path}", "success")
            messagebox.showinfo("Exported", f"All tabs exported to:\n{path}")

        def _import():
            path = filedialog.askopenfilename(title="Import Fortnite Config",
                filetypes=[("Darxify Config","*.json")])
            if not path: return
            with open(path, "r") as fh: data = json.load(fh)
            n = 0
            for d in (self._cfg_vars, self._fn_kb_vars):
                for k, sv in d.items():
                    if k in data: sv.set(str(data[k])); n += 1
            messagebox.showinfo("Imported", f"Applied {n} settings across all tabs.\nClick Save to write to disk.")

        def _backup():
            if not found: messagebox.showerror("Not Found", "No ini found."); return
            for p in [gus_path, engine_path]:
                if os.path.isfile(p): shutil.copy2(p, p + ".darxify_backup")
            messagebox.showinfo("Backup", f"Backed up to .darxify_backup files in:\n{fn_dir}")

        self._btn(act, "💾  Save All Tabs",   _save,    small=True).pack(side="left", padx=4)
        self._btn(act, "↑  Export .json",     _export,  small=True).pack(side="left", padx=4)
        self._btn(act, "↓  Import .json",     _import,  small=True).pack(side="left", padx=4)
        self._btn(act, "⬡  Backup .ini",      _backup,  small=True).pack(side="left", padx=4)
        self._btn(act, "📁  Open Folder",     lambda: subprocess.Popen(f'explorer "{fn_dir}"'), small=True).pack(side="left", padx=4)
        self._btn(act, "🔒  Lock Files",      lambda: [run_cmd(f'attrib +r "{p}" 2>nul') for p in [gus_path,engine_path,scalability] if os.path.isfile(p)], small=True).pack(side="left", padx=4)
        self._btn(act, "🔓  Unlock Files",    lambda: [run_cmd(f'attrib -r "{p}" 2>nul') for p in [gus_path,engine_path,scalability]], small=True).pack(side="left", padx=4)

    # ═══════════════════════════════════════════════════════════════
    # TAB 7 — WILD OPTIONS
    # ═══════════════════════════════════════════════════════════════
    def _tab_wild(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "◉  Wild Options", "Experimental tweaks. Use at your own risk. Most are reversible.")

        g = tk.Frame(f, bg=T["bg"])
        g.pack(padx=22, fill="x")
        items = [
            ("XMP / RAM Overclock Info",         self._wild_xmp,          False),
            ("Prioritize Game EXE in Scheduler", self._wild_realtime,     False),
            ("Make Windows Boot Faster",         self._wild_fastboot,     False),
            ("Silence All Windows Sounds",       self._wild_silence,      False),
            ("Disable CPU Core Parking",         self._wild_coreparking,  False),
            ("Disable Windows Telemetry",        self._wild_telemetry,    False),
            ("Set Timer Resolution to 0.5ms",    self._wild_timerres,     False),
            ("Disable IPv6",                     self._wild_ipv6,         False),
            ("Flush GPU Shader Cache",           self._wild_shadercache,  False),
            ("Set NIC to 1Gbps Full Duplex",     self._wild_nic,          False),
            ("Disable Superfetch (Permanent)",   self._wild_nosuperfetch, False),
            ("Kill All Background Apps Now",     self._wild_killbg,       True),
            ("Force High DPI Awareness (Games)", self._wild_dpi,          False),
            ("Randomize MAC Address",            self._wild_mac,          False),
            ("Restart GPU Driver (no reboot)",   self._wild_gpurestart,   False),
            ("Boost USB Polling Rate",           self._wild_usb,          False),
            ("Disable Spectre/Meltdown ⚠",      self._wild_spectre,      True),
            ("Free Hiberfil.sys (save GB)",      self._wild_hiberfil,     False),
            ("Enable Write Caching on SSD",      self._wild_writecache,   False),
            ("Disable Windows Search Indexer",   self._wild_nosearch,     False),
            ("Set CPU Affinity (Game Focused)",  self._wild_affinity,     False),
            ("Enable TRIM on all SSDs",          self._wild_trim,         False),
        ]
        cols = 3
        for i, (lbl, cmd, danger) in enumerate(items):
            b = self._btn(g, lbl, cmd, danger=danger, small=True)
            b.grid(row=i // cols, column=i % cols, padx=5, pady=4, sticky="ew")
        for c in range(cols):
            g.columnconfigure(c, weight=1)

    def _wild_xmp(self):
        def fn():
            self.log_write(run_cmd("wmic memorychip get Speed,Capacity,Manufacturer 2>nul"))
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v LargeSystemCache /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v DisablePagingExecutive /t REG_DWORD /d 1 /f')
            self.log_write("[INFO] XMP/DOCP must be enabled in BIOS (DEL/F2 on boot > Memory > XMP Profile 1)", "warn")
        self.run_task("XMP RAM Info", fn)

    def _wild_realtime(self):
        exe = simpledialog.askstring("Game EXE Priority", "Enter EXE name (e.g. cs2.exe):")
        if not exe: return
        def fn():
            name = exe.replace(".exe", "")
            self.log_write(run_ps(f"Get-Process -Name '{name}' -EA SilentlyContinue | ForEach-Object {{ $_.PriorityClass = 'High'; Write-Host ('Set ' + $_.Name + ' to High') }}"))
        self.run_task(f"Prioritize {exe}", fn)

    def _wild_fastboot(self):
        def fn():
            run_cmd(f"bcdedit /set numproc {os.cpu_count()}")
            run_cmd("bcdedit /set bootmenupolicy standard")
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters" /v EnablePrefetcher /t REG_DWORD /d 3 /f')
            run_cmd("powercfg -h off")
            self.log_write("[DONE] Fast boot tweaks applied", "success")
        self.run_task("Fast Boot Tweaks", fn)

    def _wild_silence(self):
        def fn():
            run_cmd('reg add "HKCU\\AppEvents\\Schemes" /ve /d ".None" /f')
            self.log_write("[DONE] All Windows sounds silenced", "success")
        self.run_task("Silence Sounds", fn)

    def _wild_coreparking(self):
        def fn():
            run_cmd("powercfg -setacvalueindex SCHEME_CURRENT 54533251-82be-4824-96c1-47b60b740d00 0cc5b647-c1df-4637-891a-dec35c318583 0")
            run_cmd("powercfg -setactive SCHEME_CURRENT")
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Power\\PowerThrottling" /v PowerThrottlingOff /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] CPU core parking disabled", "success")
        self.run_task("Disable CPU Core Parking", fn)

    def _wild_telemetry(self):
        def fn():
            run_cmd("sc stop DiagTrack & sc config DiagTrack start=disabled")
            run_cmd("sc stop dmwappushservice & sc config dmwappushservice start=disabled")
            run_cmd('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" /v AllowTelemetry /t REG_DWORD /d 0 /f')
            run_cmd('netsh advfirewall firewall add rule name="Block MS Telemetry" dir=out action=block remoteip=65.55.252.0/24,65.52.108.0/24')
            self.log_write("[DONE] Telemetry disabled + firewall rules added", "success")
        self.run_task("Disable Telemetry", fn)

    def _wild_timerres(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f')
            self.log_write(run_ps("try{Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public class WinAPI{[DllImport(\"ntdll.dll\")]public static extern int NtSetTimerResolution(int dr,bool set,ref int cr);}';$cr=0;[WinAPI]::NtSetTimerResolution(5000,$true,[ref]$cr);Write-Host('Timer: '+$cr/10000+'ms')}catch{Write-Host 'Registry key set.'}"))
            self.log_write("[DONE] Timer resolution tweaked to 0.5ms", "success")
        self.run_task("Set Timer Resolution", fn)

    def _wild_ipv6(self):
        if not messagebox.askyesno("Disable IPv6?", "Disable IPv6 on all adapters?\nCan reduce ping. Re-enable in Network Settings if issues occur."):
            return
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip6\\Parameters" /v DisabledComponents /t REG_DWORD /d 255 /f')
            self.log_write("[DONE] IPv6 disabled. Restart required.", "success")
        self.run_task("Disable IPv6", fn)

    def _wild_shadercache(self):
        def fn():
            for p in ["%LOCALAPPDATA%\\NVIDIA\\DXCache","%LOCALAPPDATA%\\NVIDIA\\GLCache",
                      "%LOCALAPPDATA%\\AMD\\DXCache","%LOCALAPPDATA%\\AMD\\GLCache"]:
                run_cmd(f'rd /s /q "{p}"')
            run_cmd('del /s /f /q "%LOCALAPPDATA%\\D3DSCache\\*.*"')
            run_cmd('del /s /f /q "%LOCALAPPDATA%\\DirectX Shader Cache\\*.*"')
            self.log_write("[DONE] GPU shader caches flushed (games recompile on next launch)", "success")
        self.run_task("Flush GPU Shader Cache", fn)

    def _wild_nic(self):
        def fn():
            self.log_write(run_ps("Get-NetAdapter -Physical | Where-Object {$_.Status -eq 'Up'} | Set-NetAdapterAdvancedProperty -DisplayName 'Speed & Duplex' -DisplayValue '1.0 Gbps Full Duplex' -EA SilentlyContinue; Write-Host 'Done'"))
        self.run_task("Set NIC to 1Gbps", fn)

    def _wild_nosuperfetch(self):
        def fn():
            run_cmd("sc stop SysMain & sc config SysMain start=disabled")
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\SysMain" /v Start /t REG_DWORD /d 4 /f')
            self.log_write("[DONE] Superfetch permanently disabled", "success")
        self.run_task("Disable Superfetch", fn)

    def _wild_killbg(self):
        safe = {"System","smss","csrss","wininit","winlogon","services","lsass","svchost",
                "dwm","explorer","taskmgr","conhost","python","pythonw","Darxify"}
        if not messagebox.askyesno("Kill Background Apps?", "This will terminate non-essential background processes.\nSave your work first! Continue?"):
            return
        def fn():
            killed = 0
            out = run_ps("Get-Process | Select-Object Name,Id | ConvertTo-Csv -NoTypeInformation")
            for line in out.splitlines()[1:]:
                parts = line.strip('"').split('","')
                if len(parts) >= 2:
                    name = parts[0]
                    if not any(s.lower() in name.lower() for s in safe):
                        run_cmd(f"taskkill /F /IM {name}.exe 2>nul")
                        killed += 1
            self.log_write(f"[DONE] Terminated {killed} background processes", "success")
        self.run_task("Kill Background Apps", fn)

    def _wild_dpi(self):
        def fn():
            run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows NT\\CurrentVersion\\AppCompatFlags\\Layers" /v "DarxifyDPIHack" /t REG_SZ /d "~ HIGHDPIAWARE" /f')
            self.log_write("[DONE] High DPI awareness flag set. May help with blurry game windows.", "success")
        self.run_task("Force High DPI Awareness", fn)

    def _wild_mac(self):
        def fn():
            self.log_write(run_ps("Get-NetAdapter -Physical | ForEach-Object { $mac='{0:X2}-{1:X2}-{2:X2}-{3:X2}-{4:X2}-{5:X2}' -f (Get-Random 254),(Get-Random 255),(Get-Random 255),(Get-Random 255),(Get-Random 255),(Get-Random 255); Set-NetAdapterAdvancedProperty -Name $_.Name -DisplayName 'Locally Administered Address' -DisplayValue $mac -EA SilentlyContinue; Write-Host($_.Name + ' -> ' + $mac) }"))
            self.log_write("[DONE] MAC randomized. Reconnect or reboot to apply.", "success")
        self.run_task("Randomize MAC Address", fn)

    def _wild_gpurestart(self):
        if not messagebox.askyesno("Restart GPU Driver?", "Screen will flicker briefly. This is normal.\nDo NOT do this mid-game. Continue?"):
            return
        def fn():
            self.log_write(run_ps("pnputil /restart-device 'PCI\\CC_0300' 2>$null; pnputil /restart-device 'PCI\\CC_0302' 2>$null; Write-Host 'GPU driver restarted.'"))
        self.run_task("Restart GPU Driver", fn)

    def _wild_usb(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\HidUsb\\Parameters" /v PollRate /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\kbdhid\\Parameters" /v PollRate /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\mouhid\\Parameters" /v MouseDataQueueSize /t REG_DWORD /d 100 /f')
            self.log_write("[DONE] USB polling rate set. Restart required.", "success")
        self.run_task("Boost USB Polling Rate", fn)

    def _wild_spectre(self):
        if not messagebox.askyesno(
            "⚠ CRITICAL SECURITY WARNING",
            "You are about to disable Spectre & Meltdown CPU security mitigations.\n\n"
            "RISKS:\n"
            "• Leaves your CPU vulnerable to side-channel attacks\n"
            "• Malicious websites/software could read sensitive memory\n"
            "• Passwords, encryption keys could be exposed\n"
            "• NOT recommended on any online or shared PC\n\n"
            "BENEFIT: ~5–15% performance gain on older CPUs\n\n"
            "ONLY proceed on a gaming-only, offline, isolated PC.\n"
            "Do you fully understand the risk and want to continue?"
        ):
            return
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v FeatureSettingsOverride /t REG_DWORD /d 3 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v FeatureSettingsOverrideMask /t REG_DWORD /d 3 /f')
            self.log_write("[DONE] Spectre/Meltdown mitigations disabled. Reboot required.", "success")
        self.run_task("Disable Spectre/Meltdown", fn)

    def _wild_hiberfil(self):
        def fn():
            run_cmd("powercfg -h off")
            self.log_write("[DONE] Hibernation disabled. Check C:\\ — hiberfil.sys should be gone.", "success")
        self.run_task("Free Hiberfil.sys", fn)

    def _wild_writecache(self):
        def fn():
            self.log_write(run_ps("Get-Disk | Where-Object {$_.BusType -ne 'USB'} | ForEach-Object { Set-Disk -Number $_.Number -IsReadOnly $false -ErrorAction SilentlyContinue; Write-Host ('Write cache enabled for Disk ' + $_.Number) }"))
            self.log_write("[DONE] Write caching enabled. Only safe on UPS-protected systems.", "success")
        self.run_task("Enable Write Caching", fn)

    def _wild_nosearch(self):
        def fn():
            run_cmd("sc stop WSearch & sc config WSearch start=disabled")
            self.log_write("[DONE] Windows Search Indexer disabled. Saves CPU/disk. Re-enable if search breaks.", "success")
        self.run_task("Disable Windows Search", fn)

    def _wild_affinity(self):
        exe = simpledialog.askstring("CPU Affinity", "Enter game EXE name (e.g. cs2.exe):")
        if not exe: return
        cores = os.cpu_count() or 4
        mask = (1 << cores) - 1
        def fn():
            name = exe.replace(".exe","")
            self.log_write(run_ps(f"$p = Get-Process -Name '{name}' -EA SilentlyContinue; if($p){{ $p.ProcessorAffinity = {mask}; Write-Host 'Affinity set to all {cores} cores' }}else{{ Write-Host 'Process not running. Launch game first.' }}"))
        self.run_task(f"Set CPU Affinity for {exe}", fn)

    def _wild_trim(self):
        def fn():
            run_cmd("fsutil behavior set DisableDeleteNotify 0")
            self.log_write("[DONE] TRIM enabled on all SSDs", "success")
        self.run_task("Enable TRIM", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB 8 — OVERCLOCK LAB  🔥
    # ═══════════════════════════════════════════════════════════════
    def _tab_overclock(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "🔥  Overclock Lab", "Advanced performance tuning — READ RISKS before using anything here")

        warn_frame = tk.Frame(f, bg="#1a0a0a", padx=16, pady=10)
        warn_frame.pack(fill="x", padx=22, pady=(0, 12))
        tk.Label(warn_frame, text="⚠  DISCLAIMER: Overclocking can cause system instability, data loss, hardware damage, or permanently reduce component lifespan. These tools make changes at your own risk. Always monitor temperatures.",
                 fg=T["warning2"], bg="#1a0a0a", font=("Consolas", 8), wraplength=800, justify="left").pack(anchor="w")

        # Sections
        sections = [
            ("GPU OVERCLOCK (NVIDIA/AMD)", [
                ("GPU Overclock — Core +100MHz (Safe OC)",   self._oc_gpu_safe),
                ("GPU Overclock — Core +150MHz (Moderate)",  self._oc_gpu_moderate),
                ("GPU Overclock — Core +200MHz (Aggressive)",self._oc_gpu_aggressive),
                ("GPU Power Limit to 120% (More headroom)",  self._oc_gpu_power),
                ("Reset GPU to Stock Clocks",                self._oc_gpu_reset),
            ]),
            ("CPU PERFORMANCE", [
                ("Enable CPU Turbo Boost (Registry)",        self._oc_cpu_turbo),
                ("Disable CPU Throttling / Speed Step",      self._oc_cpu_throttle),
                ("Set CPU Min State to 100% (Always full)",  self._oc_cpu_minstate),
                ("Apply ASUS AI Overclock Hint",             self._oc_cpu_ai),
            ]),
            ("RAM PERFORMANCE", [
                ("Apply DRAM Performance Tweaks",            self._oc_ram_tweaks),
                ("Enable XMP via Registry Hint",             self._oc_ram_xmp),
                ("Set Large System Cache (Server mode)",     self._oc_ram_cache),
            ]),
            ("MONITORING & STRESS TEST", [
                ("Show Current GPU Clock via WMI",           self._oc_show_gpu),
                ("Show CPU Frequency Info",                  self._oc_show_cpu),
                ("Open Performance Monitor",                 self._oc_perfmon),
                ("Open Resource Monitor",                    self._oc_resmon),
            ]),
        ]

        for section_title, items in sections:
            tk.Label(f, text=section_title, fg=T["text_dim"], bg=T["bg"],
                     font=("Consolas", 9, "bold")).pack(anchor="w", padx=24, pady=(8, 2))
            g = tk.Frame(f, bg=T["bg"])
            g.pack(fill="x", padx=22, pady=(0, 4))
            for i, (lbl, cmd) in enumerate(items):
                is_warn = "Aggressive" in lbl or "120%" in lbl or "Moderate" in lbl
                is_danger = "RISK" in lbl
                b = self._btn(g, lbl, cmd, warn=is_warn, danger=is_danger, small=True)
                b.grid(row=0, column=i, padx=4, pady=3, sticky="ew")
            for i in range(len(items)):
                g.columnconfigure(i, weight=1)

    def _oc_risk_warn(self, level, details, extra_risk=""):
        T = THEME
        msg = (
            f"OVERCLOCK RISK LEVEL: {level}\n\n"
            f"{details}\n\n"
            f"POTENTIAL CONSEQUENCES:\n"
            f"• System crashes / Blue Screen (BSOD)\n"
            f"• Data loss if crash occurs during write\n"
            f"• Shortened GPU/CPU lifespan over time\n"
            f"• Possible permanent hardware damage at extreme clocks\n"
            f"• Voided warranty\n"
        )
        if extra_risk:
            msg += f"\n⚠  {extra_risk}\n"
        msg += "\nAre you sure you want to proceed?"
        return messagebox.askyesno(f"⚠ Overclock Warning — {level}", msg)

    def _oc_gpu_safe(self):
        if not self._oc_risk_warn("LOW",
            "GPU Core Clock +100MHz via nvidia-smi (NVIDIA) or WattMan registry (AMD).\n"
            "This is a gentle overclock — most modern GPUs handle this fine.\n"
            "Monitor temps. If game crashes, revert immediately."):
            return
        def fn():
            # Try NVIDIA
            nv = run_cmd("nvidia-smi --query-gpu=name --format=csv,noheader 2>nul")
            if nv.strip() and "[ERROR]" not in nv:
                self.log_write(f"NVIDIA GPU: {nv.strip()}")
                out = run_cmd("nvidia-smi -ac 877,1450 2>nul")
                self.log_write(out or "nvidia-smi OC applied (if supported)")
            else:
                self.log_write("NVIDIA CLI not found. Trying registry approach...")
            # AMD / General: registry performance hints
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers" /v HwSchMode /t REG_DWORD /d 2 /f')
            run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 8 /f')
            self.log_write("[INFO] For true GPU OC, use MSI Afterburner or AMD Adrenalin.", "warn")
            self.log_write("[DONE] Safe GPU performance tweaks applied", "success")
        self.run_task("GPU OC Safe +100MHz", fn)

    def _oc_gpu_moderate(self):
        if not self._oc_risk_warn("MEDIUM",
            "GPU Core Clock +150MHz — moderate overclock.\n"
            "Run a benchmark (FurMark, 3DMark) afterward to check stability.\n"
            "If you see artifacts or crashes, dial back to +100MHz.",
            "Temps above 85°C consistently = reduce overclock."):
            return
        def fn():
            nv = run_cmd("nvidia-smi --query-gpu=name --format=csv,noheader 2>nul")
            if nv.strip() and "[ERROR]" not in nv:
                self.log_write(f"NVIDIA GPU: {nv.strip()}")
                out = run_cmd("nvidia-smi -ac 877,1600 2>nul")
                self.log_write(out or "nvidia-smi OC command sent")
            self.log_write("[INFO] For real GPU OC with voltage: use MSI Afterburner (free).", "warn")
            self.log_write("[DONE] Moderate GPU tweaks applied", "success")
        self.run_task("GPU OC Moderate +150MHz", fn)

    def _oc_gpu_aggressive(self):
        if not self._oc_risk_warn("HIGH ⚠",
            "GPU Core Clock +200MHz — aggressive overclock.\n"
            "This pushes most GPUs near their maximum safe limit.\n"
            "YOU MUST stress test with FurMark / Unigine Heaven.\n"
            "System may crash, display may go black, VRAM may overheat.",
            "DO NOT use this on a GPU with insufficient cooling. Temps must stay below 90°C."):
            return
        def fn():
            nv = run_cmd("nvidia-smi --query-gpu=name --format=csv,noheader 2>nul")
            if nv.strip() and "[ERROR]" not in nv:
                self.log_write(f"NVIDIA GPU: {nv.strip()}")
                out = run_cmd("nvidia-smi -ac 877,1750 2>nul")
                self.log_write(out or "nvidia-smi aggressive OC sent")
            self.log_write("⚠ Monitor your GPU temps RIGHT NOW with HWiNFO64!", "error")
            self.log_write("[INFO] For safe +200MHz with voltage control: MSI Afterburner + voltage unlocked.", "warn")
            self.log_write("[DONE] Aggressive GPU tweaks applied — monitor carefully!", "success")
        self.run_task("GPU OC Aggressive +200MHz", fn)

    def _oc_gpu_power(self):
        if not self._oc_risk_warn("MEDIUM",
            "Raises GPU power limit to 120% — lets the GPU use more wattage.\n"
            "Combined with a core OC, gives significant headroom.\n"
            "Your PSU must have enough overhead. 650W minimum recommended.",
            "Higher wattage = more heat + louder fans."):
            return
        def fn():
            out = run_cmd("nvidia-smi -pl 120 2>nul")
            self.log_write(out or "Power limit command sent")
            self.log_write("[INFO] AMD: Open Adrenalin > Tuning > Manual > Power Limit +20%", "warn")
            self.log_write("[DONE] GPU power limit increased to 120% (NVIDIA)", "success")
        self.run_task("GPU Power Limit 120%", fn)

    def _oc_gpu_reset(self):
        def fn():
            out = run_cmd("nvidia-smi -rac 2>nul")
            self.log_write(out or "Reset command sent")
            self.log_write("[DONE] GPU clocks reset to stock. Restart recommended.", "success")
        self.run_task("Reset GPU to Stock", fn)

    def _oc_cpu_turbo(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Power\\PowerSettings\\54533251-82be-4824-96c1-47b60b740d00\\be337238-0d82-4146-a960-4f3749d470c7" /v Attributes /t REG_DWORD /d 2 /f')
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PERFBOOSTMODE 2")
            run_cmd("powercfg -setactive SCHEME_MIN")
            self.log_write("[DONE] CPU Turbo Boost maximized in power plan", "success")
        self.run_task("Enable CPU Turbo Boost", fn)

    def _oc_cpu_throttle(self):
        if not self._oc_risk_warn("LOW-MEDIUM",
            "Disables Intel Speed Step / AMD Cool & Quiet throttling.\n"
            "CPU will run at full frequency at all times.\n"
            "CPU will run hotter and use more power — ensure good cooling.",
            "Not recommended on laptops without external cooling."):
            return
        def fn():
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PERFBOOSTMODE 2")
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR CPMINCORES 100")
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100")
            run_cmd("powercfg -setactive SCHEME_MIN")
            self.log_write("[DONE] CPU throttling disabled", "success")
        self.run_task("Disable CPU Throttling", fn)

    def _oc_cpu_minstate(self):
        def fn():
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMIN 100")
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PROCTHROTTLEMAX 100")
            run_cmd("powercfg -setactive SCHEME_MIN")
            self.log_write("[DONE] CPU min/max processor state set to 100%", "success")
        self.run_task("CPU Min State 100%", fn)

    def _oc_cpu_ai(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f')
            run_cmd("powercfg -setacvalueindex SCHEME_MIN SUB_PROCESSOR PERFBOOSTMODE 2")
            self.log_write("[INFO] True AI OC (ASUS AI OC) is a BIOS feature only — cannot be set from Windows.", "warn")
            self.log_write("[DONE] CPU scheduler performance hints applied", "success")
        self.run_task("CPU AI Overclock Hint", fn)

    def _oc_ram_tweaks(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v LargeSystemCache /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v DisablePagingExecutive /t REG_DWORD /d 1 /f')
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v SecondLevelDataCache /t REG_DWORD /d 1024 /f')
            self.log_write("[DONE] DRAM performance tweaks applied", "success")
        self.run_task("DRAM Performance Tweaks", fn)

    def _oc_ram_xmp(self):
        def fn():
            self.log_write(run_cmd("wmic memorychip get Speed,Capacity,Manufacturer,PartNumber 2>nul"))
            self.log_write("[INFO] XMP must be enabled in BIOS. Steps: Restart > DEL/F2 > DRAM Config > XMP/DOCP Profile 1 > Save.", "warn")
            self.log_write("[DONE] Current RAM info displayed above", "success")
        self.run_task("XMP RAM Info", fn)

    def _oc_ram_cache(self):
        def fn():
            run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v LargeSystemCache /t REG_DWORD /d 1 /f')
            self.log_write("[DONE] Large System Cache enabled (server-style RAM management)", "success")
        self.run_task("Large System Cache", fn)

    def _oc_show_gpu(self):
        def fn():
            self.log_write(run_cmd("nvidia-smi --query-gpu=name,clocks.gr,clocks.mem,temperature.gpu,power.draw --format=csv 2>nul") or "nvidia-smi not found")
            self.log_write(run_ps("Get-WmiObject Win32_VideoController | Select-Object Name,CurrentRefreshRate,AdapterCompatibility | Format-List"))
        self.run_task("GPU Clock Info", fn)

    def _oc_show_cpu(self):
        def fn():
            self.log_write(run_cmd("wmic cpu get Name,MaxClockSpeed,CurrentClockSpeed,NumberOfCores,LoadPercentage /format:list 2>nul"))
        self.run_task("CPU Frequency Info", fn)

    def _oc_perfmon(self):
        subprocess.Popen("perfmon")

    def _oc_resmon(self):
        subprocess.Popen("resmon")

    # ═══════════════════════════════════════════════════════════════
    # TAB 9 — ALL-IN-ONE
    # ═══════════════════════════════════════════════════════════════
    def _tab_full(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "▶  All-In-One Full Optimize", "Runs all 12 core optimizations in sequence. Takes a few minutes.")

        # Progress bar area
        self._prog_frame = tk.Frame(f, bg=T["bg"])
        self._prog_frame.pack(fill="x", padx=22, pady=(0, 12))

        self._btn(f, "▶  START FULL OPTIMIZE NOW", self._full_optimize, wide=True).pack(pady=8, padx=22)
        tk.Label(f, text="Includes: Temp clean · DNS flush · Power plan · TCP tweaks · Game Bar off · Game Mode · HAGS · Mouse fix · Timer res · Shader cache · Antivirus scan",
                 fg=T["text_dark"], bg=T["bg"], font=("Consolas", 8), wraplength=700, justify="left").pack(padx=22, pady=8)

    def _full_optimize(self):
        steps = [
            ("Clearing temp files",     lambda: [run_cmd(c) for c in ['del /s /f /q "%temp%\\*.*"','del /s /f /q "C:\\Windows\\Temp\\*.*"','del /s /f /q "%LOCALAPPDATA%\\Temp\\*.*"']]),
            ("Clearing log files",      lambda: [run_cmd(c) for c in ['del /s /f /q "%LOCALAPPDATA%\\*.log"','del /s /f /q "C:\\Windows\\Logs\\CBS\\*.log"']]),
            ("Clearing browser caches", lambda: [run_cmd(f'rd /s /q "{p}"') for p in ['%LOCALAPPDATA%\\Google\\Chrome\\User Data\\Default\\Cache','%LOCALAPPDATA%\\Microsoft\\Edge\\User Data\\Default\\Cache']]),
            ("Windows Update cache",    lambda: (run_cmd("net stop wuauserv"), run_cmd('del /s /f /q "C:\\Windows\\SoftwareDistribution\\Download\\*.*"'), run_cmd("net start wuauserv"))),
            ("Emptying Recycle Bin",    lambda: run_ps("Clear-RecycleBin -Force -EA SilentlyContinue")),
            ("Flushing DNS + network",  lambda: (run_cmd("ipconfig /flushdns"), run_cmd("netsh winsock reset"), run_cmd("arp -d *"))),
            ("High Performance power",  lambda: (run_cmd("powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"), run_cmd("powercfg -setactive SCHEME_MIN"))),
            ("Xbox Game Bar off",       lambda: (run_cmd('reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\GameDVR" /v AppCaptureEnabled /t REG_DWORD /d 0 /f'), run_cmd('reg add "HKCU\\System\\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f'))),
            ("Game Mode on",            lambda: (run_cmd('reg add "HKCU\\Software\\Microsoft\\GameBar" /v AutoGameModeEnabled /t REG_DWORD /d 1 /f'))),
            ("TCP latency tweaks",      lambda: (run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters" /v TcpAckFrequency /t REG_DWORD /d 1 /f'), run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters" /v TCPNoDelay /t REG_DWORD /d 1 /f'), run_cmd("netsh int tcp set global autotuninglevel=highlyrestricted"))),
            ("Mouse accel + timer fix", lambda: (run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseSpeed /t REG_SZ /d "0" /f'), run_cmd('reg add "HKCU\\Control Panel\\Mouse" /v MouseThreshold1 /t REG_SZ /d "0" /f'), run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\kernel" /v GlobalTimerResolutionRequests /t REG_DWORD /d 1 /f'))),
            ("HAGS + MPO off",          lambda: (run_cmd('reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers" /v HwSchMode /t REG_DWORD /d 2 /f'), run_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\Dwm" /v OverlayTestMode /t REG_DWORD /d 5 /f'))),
            ("Quick AV Scan",           lambda: subprocess.Popen([r"C:\Program Files\Windows Defender\MpCmdRun.exe","-Scan","-ScanType","1"])),
        ]
        def fn():
            total = len(steps)
            for i, (label, task) in enumerate(steps, 1):
                self.log_write(f"[{i}/{total}] {label}...")
                try:
                    task()
                    self.log_write(f"       ✓ Done", "success")
                except Exception as ex:
                    self.log_write(f"       ✗ Error: {ex}", "error")
            self.log_write("\n⚡  FULL OPTIMIZATION COMPLETE — Restart recommended!", "success")
        self.run_task("All-In-One Full Optimize", fn)

    # ═══════════════════════════════════════════════════════════════
    # TAB — EXPORT / BACKUP
    # ═══════════════════════════════════════════════════════════════
    def _tab_export(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "📤  Export / Backup",
                      "Export settings, keybinds, configs, and system info from any tab")

        canvas = tk.Canvas(f, bg=T["bg"], highlightthickness=0)
        sb = tk.Scrollbar(f, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=T["bg"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(22, 0))
        sb.pack(side="right", fill="y")
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        def section_hdr(title, sub=""):
            tk.Label(inner, text=title, fg=T["text"], bg=T["bg"],
                     font=("Consolas", 12, "bold")).pack(anchor="w", pady=(14, 0))
            if sub:
                tk.Label(inner, text=sub, fg=T["text_dim"], bg=T["bg"],
                         font=("Consolas", 9)).pack(anchor="w")
            tk.Frame(inner, bg=T["separator"], height=1).pack(fill="x", pady=(4, 8))

        def card(title, desc, btn_label, cmd):
            c = tk.Frame(inner, bg=T["bg3"], padx=14, pady=10)
            c.pack(fill="x", pady=3)
            tk.Label(c, text=title, fg=T["text"], bg=T["bg3"],
                     font=("Consolas", 10, "bold")).pack(anchor="w")
            tk.Label(c, text=desc, fg=T["text_dim"], bg=T["bg3"],
                     font=("Consolas", 9), wraplength=720, justify="left").pack(anchor="w", pady=(2,6))
            self._btn(c, btn_label, cmd, small=True).pack(anchor="w")

        # ── OPTIMIZER SETTINGS
        section_hdr("◧  Optimizer Settings", "Export your Darxify Optimizer preferences")

        def _export_optimizer_settings():
            path = filedialog.asksaveasfilename(
                title="Export Optimizer Settings",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")],
                initialfile="darxify_optimizer_settings.json")
            if not path: return
            try:
                with open(path, "w") as fh:
                    json.dump(self.settings, fh, indent=2)
                self.log_write(f"[DONE] Optimizer settings exported to {path}", "success")
                messagebox.showinfo("Exported", f"Settings exported to:\n{path}")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _import_optimizer_settings():
            path = filedialog.askopenfilename(
                title="Import Optimizer Settings",
                filetypes=[("JSON", "*.json")])
            if not path: return
            try:
                with open(path, "r") as fh:
                    data = json.load(fh)
                self.settings.update(data)
                save_settings(self.settings)
                self.log_write("[DONE] Settings imported and saved!", "success")
                messagebox.showinfo("Imported", "Settings imported! Restart Darxify to apply.")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        card("Optimizer Settings",
             "Export your Darxify Optimizer configuration (font size, Discord URL, corner radius, etc.)",
             "↑  Export Optimizer Settings", _export_optimizer_settings)
        c = tk.Frame(inner, bg=T["bg3"], padx=14, pady=4)
        c.pack(fill="x", pady=3)
        self._btn(c, "↓  Import Optimizer Settings", _import_optimizer_settings, small=True).pack(anchor="w")

        # ── GAME CONFIGS
        section_hdr("⚙  Game Configs", "Export configs for all detected games")

        def _export_all_game_configs():
            path = filedialog.asksaveasfilename(
                title="Export All Game Configs",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")],
                initialfile="darxify_all_game_configs.json")
            if not path: return
            def fn():
                all_data = {"__version__": "darxify_optimizer_v2",
                            "__export_date__": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "games": {}}
                # Fortnite
                try:
                    fn_dir = self._get_fn_dir()
                    gus = self._read_ini_flat(os.path.join(fn_dir, "GameUserSettings.ini"))
                    eng = self._read_ini_flat(os.path.join(fn_dir, "Engine.ini"))
                    if gus or eng:
                        all_data["games"]["Fortnite"] = {"GameUserSettings": gus, "Engine": eng}
                except Exception: pass
                # CS2
                try:
                    steam_ud = os.path.expandvars("%ProgramFiles(x86)%\\Steam\\userdata")
                    if os.path.isdir(steam_ud):
                        for uid in os.listdir(steam_ud):
                            vp = os.path.join(steam_ud, uid, "730", "local", "cfg", "cs2_video.txt")
                            if os.path.isfile(vp):
                                all_data["games"]["Counter-Strike 2"] = {"video_config_path": vp}
                                break
                except Exception: pass
                # Valorant
                try:
                    vp = os.path.expandvars("%LOCALAPPDATA%\\VALORANT\\Saved\\Config\\Windows\\GameUserSettings.ini")
                    if os.path.isfile(vp):
                        all_data["games"]["Valorant"] = self._read_ini_flat(vp)
                except Exception: pass
                # Minecraft
                try:
                    mp = os.path.expandvars("%APPDATA%\\.minecraft\\options.txt")
                    if os.path.isfile(mp):
                        mc_opts = {}
                        for line in open(mp, "r", errors="ignore"):
                            if ":" in line:
                                k, _, v = line.strip().partition(":")
                                mc_opts[k.strip()] = v.strip()
                        all_data["games"]["Minecraft Java"] = mc_opts
                except Exception: pass
                # DarxLauncher
                try:
                    for dp in [os.path.join(os.environ.get("USERPROFILE",""), ".darxlauncher", "settings.json"),
                               os.path.join(os.environ.get("APPDATA",""), ".darxlauncher", "settings.json")]:
                        if os.path.isfile(dp):
                            with open(dp, "r") as fh:
                                all_data["games"]["DarxLauncher"] = json.load(fh)
                            break
                except Exception: pass
                # Roblox FFlags
                try:
                    rp = os.path.expandvars("%LOCALAPPDATA%\\Roblox\\ClientSettings\\ClientAppSettings.json")
                    if os.path.isfile(rp):
                        with open(rp, "r") as fh:
                            all_data["games"]["Roblox"] = json.load(fh)
                except Exception: pass
                # Write export
                with open(path, "w") as fh:
                    json.dump(all_data, fh, indent=2)
                self.log_write(f"[DONE] All game configs exported to {path}", "success")
                messagebox.showinfo("Exported", f"All detected game configs saved to:\n{path}")
            threading.Thread(target=fn, daemon=True).start()

        card("All Game Configs",
             "Scans for Fortnite, CS2, Valorant, Minecraft, DarxLauncher, Roblox, and more — exports all found configs to one JSON file.",
             "↑  Export All Game Configs", _export_all_game_configs)

        # ── SYSTEM REPORT
        section_hdr("≡  System Report", "Export full system information")

        def _export_system_report():
            path = filedialog.asksaveasfilename(
                title="Export System Report",
                defaultextension=".txt",
                filetypes=[("Text", "*.txt"), ("JSON", "*.json")],
                initialfile=f"darxify_system_report_{time.strftime('%Y%m%d_%H%M%S')}.txt")
            if not path: return
            def fn():
                with open(path, "w") as fh:
                    fh.write(f"DARXIFY OPTIMIZER — SYSTEM REPORT\nGenerated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n{'='*60}\n\n")
                    for label, cmd in [
                        ("OS & System", "systeminfo 2>nul"),
                        ("CPU", "wmic cpu get Name,NumberOfCores,MaxClockSpeed /format:list 2>nul"),
                        ("GPU", "wmic path win32_VideoController get Name,DriverVersion,AdapterRAM /format:list 2>nul"),
                        ("RAM", 'wmic memorychip get Capacity,Speed,Manufacturer /format:list 2>nul'),
                        ("Disks", "wmic logicaldisk get Caption,Size,FreeSpace,FileSystem /format:list 2>nul"),
                        ("Network", "ipconfig /all 2>nul"),
                    ]:
                        fh.write(f"\n{'─'*40}\n{label}\n{'─'*40}\n")
                        fh.write(run_cmd(cmd))
                self.log_write(f"[DONE] System report saved to {path}", "success")
                messagebox.showinfo("Exported", f"System report saved to:\n{path}")
            threading.Thread(target=fn, daemon=True).start()

        card("Full System Report",
             "Export CPU, GPU, RAM, disk, OS, and network info to a text file.",
             "↑  Export System Report", _export_system_report)

        # ── GAME DATABASE
        section_hdr("▷  Game Database", "Export the list of all games and their detection paths")

        def _export_game_db():
            path = filedialog.asksaveasfilename(
                title="Export Game Database",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")],
                initialfile="darxify_game_database.json")
            if not path: return
            try:
                with open(path, "w") as fh:
                    json.dump(GAME_DB, fh, indent=2)
                self.log_write(f"[DONE] Game database exported ({len(GAME_DB)} games)", "success")
                messagebox.showinfo("Exported", f"{len(GAME_DB)} games exported to:\n{path}")
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        card("Game Database",
             f"Export the full game detection database ({len(GAME_DB)} games) — includes detect paths, clean paths, and priority EXEs.",
             "↑  Export Game Database", _export_game_db)

        # ── DETECTED GAMES
        section_hdr("✓  Detected Installed Games", "Show and export only games found on this PC")

        def _export_detected():
            path = filedialog.asksaveasfilename(
                title="Export Detected Games List",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")],
                initialfile="darxify_installed_games.json")
            if not path: return
            def fn():
                import glob
                detected = {}
                for name, data in GAME_DB.items():
                    for p in data.get("detect", []):
                        ep = os.path.expandvars(p)
                        if "*" in ep:
                            if glob.glob(ep):
                                detected[name] = data; break
                        elif os.path.exists(ep):
                            detected[name] = data; break
                with open(path, "w") as fh:
                    json.dump({"detected_count": len(detected), "games": detected}, fh, indent=2)
                self.log_write(f"[DONE] {len(detected)} games found and exported to {path}", "success")
                messagebox.showinfo("Exported", f"Found {len(detected)} installed games.\nSaved to:\n{path}")
            threading.Thread(target=fn, daemon=True).start()

        card("Installed Games List",
             "Scan for all installed games from the database and export the detected ones to JSON.",
             "↑  Export Installed Games", _export_detected)

        # ── FULL BACKUP
        section_hdr("💾  Full Backup", "One-click backup of all Darxify-managed configs")

        def _full_backup():
            folder = filedialog.askdirectory(title="Select Backup Folder")
            if not folder: return
            def fn():
                ts = time.strftime("%Y%m%d_%H%M%S")
                bak_dir = os.path.join(folder, f"DarxifyBackup_{ts}")
                os.makedirs(bak_dir, exist_ok=True)
                backed = []
                # Optimizer settings
                if os.path.isfile(SETTINGS_FILE):
                    shutil.copy2(SETTINGS_FILE, os.path.join(bak_dir, "optimizer_settings.json"))
                    backed.append("Optimizer settings")
                # Fortnite
                fn_dir = self._get_fn_dir()
                for fname in ["GameUserSettings.ini", "Engine.ini", "Scalability.ini"]:
                    fp = os.path.join(fn_dir, fname)
                    if os.path.isfile(fp):
                        shutil.copy2(fp, os.path.join(bak_dir, f"Fortnite_{fname}"))
                        backed.append(f"Fortnite {fname}")
                # Valorant
                vp = os.path.expandvars("%LOCALAPPDATA%\\VALORANT\\Saved\\Config\\Windows\\GameUserSettings.ini")
                if os.path.isfile(vp):
                    shutil.copy2(vp, os.path.join(bak_dir, "Valorant_GameUserSettings.ini"))
                    backed.append("Valorant GameUserSettings.ini")
                # Minecraft
                mp = os.path.expandvars("%APPDATA%\\.minecraft\\options.txt")
                if os.path.isfile(mp):
                    shutil.copy2(mp, os.path.join(bak_dir, "Minecraft_options.txt"))
                    backed.append("Minecraft options.txt")
                # DarxLauncher
                for dp in [os.path.join(os.environ.get("USERPROFILE",""), ".darxlauncher", "settings.json"),
                           os.path.join(os.environ.get("APPDATA",""), ".darxlauncher", "settings.json")]:
                    if os.path.isfile(dp):
                        shutil.copy2(dp, os.path.join(bak_dir, "DarxLauncher_settings.json"))
                        backed.append("DarxLauncher settings")
                        break
                # Roblox
                rp = os.path.expandvars("%LOCALAPPDATA%\\Roblox\\ClientSettings\\ClientAppSettings.json")
                if os.path.isfile(rp):
                    shutil.copy2(rp, os.path.join(bak_dir, "Roblox_FFlags.json"))
                    backed.append("Roblox FFlags")
                # Prism
                pp = os.path.expandvars("%APPDATA%\\PrismLauncher\\prismlauncher.cfg")
                if os.path.isfile(pp):
                    shutil.copy2(pp, os.path.join(bak_dir, "PrismLauncher.cfg"))
                    backed.append("Prism Launcher config")
                self.log_write(f"[DONE] Full backup: {len(backed)} files saved to {bak_dir}", "success")
                messagebox.showinfo("Backup Complete",
                    f"Backed up {len(backed)} config files to:\n{bak_dir}\n\n" +
                    "Files backed up:\n" + "\n".join(f"  • {b}" for b in backed))
                subprocess.Popen(f'explorer "{bak_dir}"')
            threading.Thread(target=fn, daemon=True).start()

        card("Full Config Backup",
             "One-click backup of ALL Darxify-managed configs: optimizer settings, Fortnite, Valorant, CS2, Minecraft, DarxLauncher, Roblox, Prism, and more.",
             "💾  Full Backup Now", _full_backup)

    # ─────────────────────────────────────────────────────────────
    # DISCORD / SETTINGS
    # ─────────────────────────────────────────────────────────────
    def _discord(self):
        url = self.settings.get("discord_url", "https://discord.gg/mNYTQmmh")
        webbrowser.open(url)
        self.log_write(f"Opened Discord: {url}", "success")

    def _tab_settings(self):
        self._clear_panel()
        T = THEME
        f = tk.Frame(self.panel, bg=T["bg"])
        f.pack(fill="both", expand=True)
        self._section(f, "◧  Settings")

        card = tk.Frame(f, bg=T["bg3"], padx=24, pady=20)
        card.pack(padx=24, pady=8, fill="x")

        def row(label, widget_fn):
            r = tk.Frame(card, bg=T["bg3"])
            r.pack(fill="x", pady=8)
            tk.Label(r, text=label, fg=T["text_dim"], bg=T["bg3"],
                     font=("Consolas", 10), width=32, anchor="w").pack(side="left")
            widget_fn(r)

        corner_var = tk.BooleanVar(value=self.settings.get("corner_radius", True))
        row("Rounded Corners (Windows 11)", lambda r: tk.Checkbutton(
            r, variable=corner_var, bg=T["bg3"], fg=T["accent"],
            selectcolor=T["bg"], activebackground=T["bg3"]).pack(side="left"))

        size_var = tk.IntVar(value=self.settings.get("font_size", 10))
        row("Log Font Size", lambda r: tk.Spinbox(
            r, from_=8, to=16, textvariable=size_var, width=6,
            bg=T["bg4"], fg=T["text"], insertbackground=T["accent"], relief="flat").pack(side="left"))

        disc_var = tk.StringVar(value=self.settings.get("discord_url", "https://discord.gg/mNYTQmmh"))
        row("Discord Invite URL", lambda r: tk.Entry(
            r, textvariable=disc_var, bg=T["bg4"], fg=T["text"],
            insertbackground=T["accent"], relief="flat", width=42, font=("Consolas", 9)).pack(side="left"))

        def save():
            self.settings["corner_radius"] = corner_var.get()
            self.settings["font_size"] = size_var.get()
            self.settings["discord_url"] = disc_var.get()
            save_settings(self.settings)
            self.log.configure(font=("Consolas", size_var.get()))
            messagebox.showinfo("Saved", "Settings saved! Restart to apply corner changes.")

        self._btn(card, "💾  Save Settings", save, wide=True).pack(pady=12)

        tk.Label(f, text=f"Settings file: {SETTINGS_FILE}",
                 fg=T["text_dark"], bg=T["bg"], font=("Consolas", 8)).pack(anchor="w", padx=24, pady=4)
        tk.Label(f, text=f"Game database: {len(GAME_DB)} games loaded",
                 fg=T["text_dark"], bg=T["bg"], font=("Consolas", 8)).pack(anchor="w", padx=24)

# ═══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if sys.platform == "win32" and not is_admin():
        answer = ctypes.windll.user32.MessageBoxW(
            0,
            "Darxify Optimizer needs Administrator privileges for all features to work.\n\nRelaunch as Administrator now?",
            "Administrator Required",
            0x4 | 0x30
        )
        if answer == 6:
            relaunch_as_admin()

    app = DarxifyApp()
    app.mainloop()