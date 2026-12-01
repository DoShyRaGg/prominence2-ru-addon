@echo off
rem Prominence II addon: opens prominence-addon.jar (the installer window) with a Java found on this computer,
rem for when a double click on the jar does nothing (no Java registered for .jar files).
rem Put this file next to prominence-addon.jar and double-click it. It installs nothing itself and changes nothing.
rem Java is looked for in this order (Java 17 or newer): what Prism downloaded or was set to use, JAVA_HOME, PATH.
setlocal EnableDelayedExpansion
chcp 65001 >nul
set "JAR=%~dp0prominence-addon.jar"
if not exist "%JAR%" (
  echo prominence-addon.jar не найден рядом с этим файлом / not found next to this file: %~dp0
  pause
  exit /b 1
)
set "JW="
for %%P in ("%APPDATA%\PrismLauncher" "%LOCALAPPDATA%\Programs\PrismLauncher" "%USERPROFILE%\scoop\persist\prismlauncher") do call :prism "%%~P"
for %%D in (C D E F G H I J K L M N O P Q R S T U V W X Y Z) do (
  call :prism "%%D:\PrismLauncher"
  call :prism "%%D:\Games\PrismLauncher"
)
if not defined JW if defined JAVA_HOME call :try "%JAVA_HOME%\bin\javaw.exe"
if not defined JW for /f "delims=" %%J in ('where javaw 2^>nul') do call :try "%%J"
if not defined JW (
  echo Не найдена Java 17 или новее. Откройте Prism: Настройки - Java - Скачать Java, затем запустите этот файл снова.
  echo No Java 17 or newer found. In Prism: Settings - Java - Download Java, then run this file again.
  echo Или установите аддон вручную: README, раздел "Installation". / Or install by hand: README, "Installation".
  pause
  exit /b 1
)
echo Java: !JW!
if defined PROMINENCE_DRY exit /b 0
start "" "!JW!" -jar "%JAR%"
exit /b 0

rem a Prism data folder: its Java setting, then the runtimes it downloaded (newest Mojang runtimes first)
:prism
if defined JW exit /b
if not exist "%~1\prismlauncher.cfg" exit /b
for /f "tokens=1,* delims==" %%A in ('findstr /b /c:"JavaPath=" "%~1\prismlauncher.cfg"') do call :try "%%~B"
for %%R in (java-runtime-delta java-runtime-gamma java-runtime-beta) do call :try "%~1\java\%%R\bin\javaw.exe"
for /d %%R in ("%~1\java\*") do call :try "%%~R\bin\javaw.exe"
exit /b

rem takes javaw.exe if the java.exe next to it reports version 17 or newer
:try
if defined JW exit /b
if "%~1"=="" exit /b
if not exist "%~1" exit /b
set "JX=%~dp1java.exe"
if not exist "!JX!" exit /b
"!JX!" -version 2>&1 | findstr /r /c:"version \"1[7-9]" /c:"version \"[2-9][0-9]" >nul && set "JW=%~1"
exit /b
