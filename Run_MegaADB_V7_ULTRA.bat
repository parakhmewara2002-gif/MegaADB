@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion
title MegaADB V7 ULTRA PRO - UGGAMER [K3 AI Edition]
color 0A
cls

echo.
echo  +===================================================================+
echo  ^|  ** MEGA ADB EXPLORER  V7.0  ULTRA PRO  --  K3 AI EDITION  **   ^|
echo  ^|  UGGAMER  ^|  Cyberpunk UI  ^|  K3 AI  ^|  Phone Repair  ^|  EXE   ^|
echo  +===================================================================+
echo.

:: --- PYTHON CHECK --------------------------------------------------------
python --version >nul 2>&1
if errorlevel 1 (
    echo  [!] Python not found!
    echo      Download: https://www.python.org/downloads/
    echo      IMPORTANT: Check "Add Python to PATH" during install!
    start https://www.python.org/downloads/
    pause & exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_FULL=%%v
for /f "tokens=1 delims=." %%m in ("%PY_FULL%") do set PY_MAJOR=%%m
for /f "tokens=2 delims=." %%n in ("%PY_FULL%") do set PY_MINOR=%%n
if %PY_MAJOR% LSS 3 (
    echo  [!] Python 3.9+ required! Current: %PY_FULL%
    pause & exit /b 1
)
if %PY_MAJOR% EQU 3 if %PY_MINOR% LSS 9 (
    echo  [!] Python 3.9+ required! Current: %PY_FULL%
    pause & exit /b 1
)
echo  [OK] Python %PY_FULL%

:: --- TKINTER CHECK -------------------------------------------------------
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo  [!] tkinter not found! Reinstall Python with tcl/tk enabled.
    pause & exit /b 1
)
echo  [OK] tkinter

:: --- SCRIPT DETECTION ----------------------------------------------------
set SCRIPT=
if exist "%~dp0MegaADB_V7_ULTRA_PRO.py" (
    set SCRIPT=MegaADB_V7_ULTRA_PRO.py
    echo  [OK] MegaADB_V7_ULTRA_PRO.py found
) else if exist "%~dp0MegaADB_V6_UGGAMER.py" (
    set SCRIPT=MegaADB_V6_UGGAMER.py
    echo  [OK] MegaADB_V6_UGGAMER.py ^(V7 not found, using V6^)
) else (
    echo  [!] No MegaADB script found in: %~dp0
    pause & exit /b 1
)

:: --- ADB CHECK -----------------------------------------------------------
set ADB_FOUND=0
if exist "%~dp0platform-tools\adb.exe"   set ADB_FOUND=1
if exist "%~dp0adb_tools\adb.exe"        set ADB_FOUND=1
where adb >nul 2>&1 && set ADB_FOUND=1
if "%ADB_FOUND%"=="1" (
    echo  [OK] ADB found
) else (
    echo  [i]  ADB not found - will auto-download on first run
)

echo.
echo  +===================================================================+
echo  ^|  [1] Run directly            ^(Recommended - Fast^)               ^|
echo  ^|  [2] Build EXE               ^(PyInstaller - 3-5 min^)            ^|
echo  ^|  [3] Build + Sign EXE        ^(OpenSSL self-cert^)                ^|
echo  ^|  [4] Build SIGNED EXE        ^(signtool - Windows SDK^)           ^|
echo  ^|  [5] Check / Install deps                                        ^|
echo  ^|  [6] Open app folder                                             ^|
echo  ^|  [7] Install optional packages ^(requests, Pillow, psutil^)       ^|
echo  ^|  [8] Exit                                                        ^|
echo  +===================================================================+
echo.
set /p c="  Choice (1-8): "

if "%c%"=="1" goto RUN
if "%c%"=="2" goto EXE
if "%c%"=="3" goto SIGNED_OPENSSL
if "%c%"=="4" goto SIGNED_SDK
if "%c%"=="5" goto DEPS
if "%c%"=="6" explorer "%~dp0" & goto :eof
if "%c%"=="7" goto INSTALL_OPT
if "%c%"=="8" exit /b 0
goto RUN

:: --- OPTION 1: RUN -------------------------------------------------------
:RUN
echo.
echo  [>>] Starting MegaADB V7 ULTRA PRO [K3 AI Edition]...
echo  [i]  First run: auto-downloads ADB tools if needed
echo  [i]  AI keys   : stored in .megaadb_key_* ^(encrypted^)
echo  [i]  K3 Backups: stored in .k3_backups\ folder
echo  [i]  Errors    : megaadb_errors.log ^(AI auto-fix enabled^)
echo  [i]  Repair Log: K3 AI tab ^> Backup ^& Restore for safety
echo.
python "%~dp0%SCRIPT%"
set ERR=%errorlevel%
if %ERR% neq 0 (
    echo.
    echo  +---------------------------------------------------------+
    echo  ^|  [!] Crash detected! Exit code: %ERR%
    echo  +---------------------------------------------------------+
    echo  ^|  Quick fixes:
    echo  ^|   1. Run as Administrator ^(right-click this .bat^)
    echo  ^|   2. Check megaadb_errors.log for details
    echo  ^|   3. Whitelist in Antivirus
    echo  ^|   4. Ensure Python 3.9+ is installed
    echo  ^|   5. Try: python MegaADB_V7_ULTRA_PRO.py
    echo  ^|   6. Restore backup: .k3_backups\ folder
    echo  +---------------------------------------------------------+
)
pause & exit /b %ERR%

:: --- OPTION 2: EXE BUILD (unsigned) --------------------------------------
:EXE
echo.
echo  [>>] Installing/updating PyInstaller...
pip install pyinstaller --quiet --upgrade
if errorlevel 1 ( echo  [!] PyInstaller install failed! & pause & exit /b 1 )
echo  [OK] PyInstaller ready
echo.
echo  [>>] Building EXE (3-5 minutes)...
call :DO_BUILD "MegaADB_V7_K3AI_UGGAMER"
if exist "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe" (
    echo.
    echo  [OK] Built: dist\MegaADB_V7_K3AI_UGGAMER.exe
    set /p go="  Launch now? (y/n): "
    if /i "%go%"=="y" start "" "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe"
    explorer "%~dp0dist"
) else (
    echo  [!] Build failed - check build_temp\ for logs
    echo  [i]  Falling back to Python run...
    python "%~dp0%SCRIPT%"
)
pause & exit /b 0

:: --- OPTION 3: SIGNED EXE (OpenSSL self-cert) ----------------------------
:SIGNED_OPENSSL
echo.
echo  [>>] Build + Sign EXE with OpenSSL self-signed certificate...
echo  [i]  Requires: OpenSSL in PATH
echo  [i]  Download: https://slproweb.com/products/Win32OpenSSL.html
echo.
where openssl >nul 2>&1
if errorlevel 1 (
    echo  [!] OpenSSL not found!
    set /p fb="  Build unsigned EXE instead? (y/n): "
    if /i "!fb!"=="y" goto EXE
    pause & exit /b 1
)
echo  [OK] OpenSSL found
call :DO_BUILD "MegaADB_V7_K3AI_UGGAMER"
if not exist "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe" (
    echo  [!] EXE build failed! & pause & exit /b 1
)
mkdir "%~dp0cert" 2>nul
echo  [>>] Generating self-signed certificate...
openssl req -x509 -newkey rsa:2048 -keyout "%~dp0cert\key.pem" -out "%~dp0cert\cert.pem" -days 3650 -nodes -subj "/CN=MegaADB K3AI UGGAMER/O=UGGAMER/C=US" 2>nul
openssl pkcs12 -export -out "%~dp0cert\megaadb.pfx" -inkey "%~dp0cert\key.pem" -in "%~dp0cert\cert.pem" -passout pass:uggamer2025 2>nul
echo  [OK] Certificate created
echo  [>>] Signing EXE...
where osslsigncode >nul 2>&1
if %errorlevel% equ 0 (
    osslsigncode sign -pkcs12 "%~dp0cert\megaadb.pfx" -pass uggamer2025 -n "MegaADB K3 AI Explorer" -in "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe" -out "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe" 2>nul
    echo  [OK] Signed: dist\MegaADB_V7_K3AI_SIGNED.exe
) else (
    echo  [i]  osslsigncode not found - EXE unsigned but works fine
)
echo.
echo  NOTE: Self-signed = "Unknown Publisher" warning ^(NOT malware^)
set /p go="  Launch EXE now? (y/n): "
if /i "%go%"=="y" (
    if exist "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe" (
        start "" "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe"
    ) else (
        start "" "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe"
    )
)
explorer "%~dp0dist"
pause & exit /b 0

:: --- OPTION 4: SIGNED EXE (signtool, auto-fallback to OpenSSL/unsigned) --
:SIGNED_SDK
echo.
echo  [>>] Build + Sign EXE (Best available method)...
echo.

:: --- Step 1: Build EXE first ---
call :DO_BUILD "MegaADB_V7_K3AI_UGGAMER"
if not exist "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe" (
    echo  [!] EXE build failed! Check build_temp\ for logs.
    pause & exit /b 1
)
echo  [OK] EXE built: dist\MegaADB_V7_K3AI_UGGAMER.exe

:: --- Step 2: Generate cert if missing (needs OpenSSL) ---
if not exist "%~dp0cert\megaadb.pfx" (
    where openssl >nul 2>&1
    if %errorlevel% equ 0 (
        echo  [>>] Generating self-signed certificate...
        mkdir "%~dp0cert" 2>nul
        openssl req -x509 -newkey rsa:2048 -keyout "%~dp0cert\key.pem" -out "%~dp0cert\cert.pem" -days 3650 -nodes -subj "/CN=MegaADB K3AI/O=UGGAMER/C=US" 2>nul
        openssl pkcs12 -export -out "%~dp0cert\megaadb.pfx" -inkey "%~dp0cert\key.pem" -in "%~dp0cert\cert.pem" -passout pass:uggamer2025 2>nul
        echo  [OK] Certificate created: cert\megaadb.pfx
    ) else (
        echo  [i]  OpenSSL not found - skipping certificate generation
    )
)

:: --- Step 3: Try signtool first ---
set SIGNED=0
where signtool >nul 2>&1
if %errorlevel% equ 0 (
    if exist "%~dp0cert\megaadb.pfx" (
        echo  [>>] Signing with signtool ^(Windows SDK^)...
        signtool sign /f "%~dp0cert\megaadb.pfx" /p uggamer2025 /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /d "MegaADB K3 AI by UGGAMER" "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe"
        if %errorlevel% equ 0 (
            echo  [OK] Signed with signtool!
            set SIGNED=1
        ) else (
            echo  [i]  signtool signing failed, trying next method...
        )
    ) else (
        echo  [i]  signtool found but no cert - skipping
    )
) else (
    echo  [i]  signtool not found ^(Windows SDK not installed^)
)

:: --- Step 4: Try osslsigncode if signtool failed ---
if "!SIGNED!"=="0" (
    where osslsigncode >nul 2>&1
    if %errorlevel% equ 0 (
        if exist "%~dp0cert\megaadb.pfx" (
            echo  [>>] Signing with osslsigncode...
            osslsigncode sign -pkcs12 "%~dp0cert\megaadb.pfx" -pass uggamer2025 -n "MegaADB K3 AI" -in "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe" -out "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe"
            if %errorlevel% equ 0 (
                echo  [OK] Signed with osslsigncode: dist\MegaADB_V7_K3AI_SIGNED.exe
                set SIGNED=1
            )
        )
    )
)

:: --- Result summary ---
echo.
if "!SIGNED!"=="1" (
    echo  [OK] EXE is SIGNED - ready to distribute!
    echo  [i]  Note: Self-signed = "Unknown Publisher" warning is normal
) else (
    echo  [i]  EXE built UNSIGNED - works fine, no signing tools found
    echo  [i]  To sign later: install OpenSSL + run Option 3
)
echo.

set /p go="  Launch EXE now? (y/n): "
if /i "%go%"=="y" (
    if exist "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe" (
        start "" "%~dp0dist\MegaADB_V7_K3AI_SIGNED.exe"
    ) else (
        start "" "%~dp0dist\MegaADB_V7_K3AI_UGGAMER.exe"
    )
)
explorer "%~dp0dist"
pause & exit /b 0

:: --- SHARED BUILD SUBROUTINE ---------------------------------------------
:DO_BUILD
:: Uses build_helper.py to generate a proper .spec with Tcl/Tk data bundled
:: This fixes "Can't find a usable init.tcl" when running the EXE
echo  [>>] Running build_helper.py to generate spec with Tcl/Tk data...
python "%~dp0build_helper.py" %~1
goto :eof

:: --- OPTION 5: CHECK DEPS ------------------------------------------------
:DEPS
echo.
echo  [>>] Checking all dependencies...
echo.
python --version
echo.
echo  --- Required (built-in) ---
python -c "import tkinter;         print('  [OK] tkinter           - GUI framework')"
python -c "import subprocess;      print('  [OK] subprocess        - Run ADB commands')"
python -c "import threading;       print('  [OK] threading         - Background tasks')"
python -c "import urllib.request;  print('  [OK] urllib.request    - HTTP/API calls')"
python -c "import urllib.parse;    print('  [OK] urllib.parse      - URL handling')"
python -c "import json;            print('  [OK] json              - AI API parsing')"
python -c "import zipfile;         print('  [OK] zipfile           - ADB download')"
python -c "import webbrowser;      print('  [OK] webbrowser        - Open links')"
python -c "import http.server;     print('  [OK] http.server       - Web remote')"
python -c "import csv;             print('  [OK] csv               - SMS export')"
python -c "import socket;          print('  [OK] socket            - WiFi scan')"
python -c "import importlib;       print('  [OK] importlib         - K3 auto-fix')"
python -c "import difflib;         print('  [OK] difflib           - K3 backup diff')"
python -c "import shutil;          print('  [OK] shutil            - K3 backup copy')"
python -c "import hashlib;         print('  [OK] hashlib           - Encryption')"
python -c "import pathlib;         print('  [OK] pathlib           - File paths')"
python -c "import datetime;        print('  [OK] datetime          - K3 timestamps')"
python -c "import os,sys,re,time;  print('  [OK] os/sys/re/time    - Core')"
echo.
echo  --- Optional ---
python -c "import requests;  print('  [OK] requests          - HTTP (optional)')" 2>nul || echo   [i]  requests    - not found (auto-installs)
python -c "import PIL;       print('  [OK] Pillow            - Images (optional)')" 2>nul || echo   [i]  Pillow      - not found (auto-installs)
python -c "import psutil;    print('  [OK] psutil            - System info (optional)')" 2>nul || echo   [i]  psutil      - not found (auto-installs)
python -c "import qrcode;    print('  [OK] qrcode            - QR code (optional)')" 2>nul || echo   [i]  qrcode      - not found (auto-installs)
echo.
echo  --- Tools ---
where adb          >nul 2>&1 && echo   [OK] adb              - in PATH              || echo   [i]  adb         - not in PATH (auto-downloads)
where openssl      >nul 2>&1 && echo   [OK] OpenSSL          - signing ready        || echo   [i]  OpenSSL     - not found (optional for signing)
where signtool     >nul 2>&1 && echo   [OK] signtool         - Windows SDK ready    || echo   [i]  signtool    - not found (optional)
where osslsigncode >nul 2>&1 && echo   [OK] osslsigncode     - cross-sign ready     || echo   [i]  osslsigncode- not found (optional)
where pyinstaller  >nul 2>&1 && echo   [OK] pyinstaller      - EXE build ready      || echo   [i]  pyinstaller - not found (pip install pyinstaller)
echo.
echo  --- ADB location ---
if exist "%~dp0platform-tools\adb.exe" ( echo   [OK] platform-tools\adb.exe
) else if exist "%~dp0adb_tools\adb.exe" ( echo   [OK] adb_tools\adb.exe
) else ( echo   [i]  ADB: Will auto-download on first run )
echo.
echo  --- K3 AI Backups ---
if exist "%~dp0.k3_backups\" (
    for /f %%c in ('dir /b "%~dp0.k3_backups\*.py" 2^>nul ^| find /c ".py"') do echo   [OK] .k3_backups\ -- %%c backup^(s^) found
) else (
    echo   [i]  .k3_backups\ -- no backups yet
)
echo.
echo  ==================================================================
echo   All required deps are Python stdlib -- NO pip install needed!
echo   Optional packages auto-install on first run if missing.
echo   Use Option 7 to pre-install optional packages.
echo  ==================================================================
echo.
pause & goto :eof

:: --- OPTION 7: INSTALL OPTIONAL PACKAGES ---------------------------------
:INSTALL_OPT
echo.
echo  [>>] Installing optional packages...
echo.
pip install requests    --quiet --upgrade && echo  [OK] requests installed    || echo  [!] requests failed
pip install Pillow      --quiet --upgrade && echo  [OK] Pillow installed      || echo  [!] Pillow failed
pip install psutil      --quiet --upgrade && echo  [OK] psutil installed      || echo  [!] psutil failed
pip install qrcode      --quiet --upgrade && echo  [OK] qrcode installed      || echo  [!] qrcode failed
pip install pyinstaller --quiet --upgrade && echo  [OK] pyinstaller installed || echo  [!] pyinstaller failed
echo.
echo  [OK] Done! You can now run MegaADB with full features.
echo.
pause & goto :eof
