@REM 2012-12-15

@echo OFF
color 0a
title CALCULATOR
echo Calculator Version 1.0.0
echo Created by Marek
pause
echo ------------------------------------------- --------
echo + = ADDIEREN
echo - = SUBTRAHIEREN
echo * = MULTIPLIZIEREN
echo / = DIVIDIEREN
echo ------------------------------------------- --------
pause
echo.
echo ------------------------------------------- --------
echo Gebe nun die Aufgabe ein:

:loop
set /p solution=
set /a solution=%solution%
echo =
echo %solution%
echo.
echo.
echo ------------------------------------------- --------
echo Gebe nun die naechste Aufgabe ein:
goto loop
