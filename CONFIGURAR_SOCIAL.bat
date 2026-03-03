@echo off
chcp 65001 > nul
title RoboTrends - Configurador Social
cd /d %~dp0

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║   CONFIGURADOR DE REDES SOCIAIS          ║
echo  ║   WhatsApp + Reddit - Sem API            ║
echo  ╚══════════════════════════════════════════╝
echo.

python configurar_social.py

echo.
echo  Pressione qualquer tecla para fechar...
pause > nul
