
@echo off
REM ===============================
REM Windows-friendly ADB Wi-Fi connection
REM ===============================

REM Set the IP address of your Android device
set DEVICE_IP=192.168.1.33

REM Set the port number for ADB
set ADB_PORT=5555

REM Set the path to ADB executable (full path if not in PATH)
set ADB_PATH=C:\all apps\platform-tools\adb.exe

echo Disconnecting old connections...
"%ADB_PATH%" disconnect

echo Restarting ADB server...
"%ADB_PATH%" kill-server
"%ADB_PATH%" start-server

echo Setting device to TCP mode on port %ADB_PORT%...
"%ADB_PATH%" tcpip %ADB_PORT%

echo Connecting to device %DEVICE_IP%:%ADB_PORT%...
"%ADB_PATH%" connect %DEVICE_IP%:%ADB_PORT%

echo Done.
pause
