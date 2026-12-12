@echo off
rem Lanzador Windows para 🤖 Job Hunter — Automatizador de Candidaturas y Mercado Oculto (delega en el .ps1 de esta carpeta)
setlocal
powershell -ExecutionPolicy Bypass -File "%~dp0sc-trab-1.ps1" %*
exit /b %ERRORLEVEL%
