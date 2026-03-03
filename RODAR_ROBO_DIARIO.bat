@echo off
title William John Global • Painel de Controle Jornalistico 2026
chcp 65001 > nul

:: ======================================================
:: CONFIGURACAO DE AMBIENTE
:: ======================================================
set NOME_ROBO=WILLIAM JOHN GLOBAL • PORTAL DE ELITE
set PYTHON_PROC=python.exe

:menu
cls
color 0f
echo ======================================================
echo           %NOME_ROBO%
echo ======================================================
echo  [1] Rodar CICLO TRENDS (Busca automatica)
echo  [2] Iniciar SERVICO 24H (Automacao continua)
echo  [3] PROCESSAR PAUTAS (Carregar CSV)
echo  [4] Resetar Credenciais (Trocar e-mail/Blog)
echo  [5] Limpar Historico (Resetar limites diarios)
echo  [6] Sair
echo ======================================================
echo.
echo NOVIDADE: Opcao [3] para disparar posts em lote via CSV
echo.

set /p opt="O que deseja executar hoje? "

if "%opt%"=="1" goto rodar_agora
if "%opt%"=="2" goto rodar_servico
if "%opt%"=="3" goto processar_csv
if "%opt%"=="4" goto reset_api
if "%opt%"=="5" goto limpar_hist
if "%opt%"=="6" goto sair

:rodar_agora
cls
echo [STATUS] Iniciando busca automatica de tendencias...
if exist venv\Scripts\activate (call venv\Scripts\activate)
python main.py
pause
goto menu

:rodar_servico
cls
echo [STATUS] Ativando automacao continua (Intervalo 2h)...
if exist venv\Scripts\activate (call venv\Scripts\activate)
python servico_automacao.py
pause
goto menu

:processar_csv
cls
echo ======================================================
echo           PROCESSAMENTO DE PAUTAS (CSV)
echo ======================================================
echo Informe o nome do arquivo CSV (ex: pautas.csv) 
echo O arquivo deve estar na pasta: %cd%
echo.
set /p arquivo="Nome do arquivo: "

if not exist "%arquivo%" (
    echo [ERRO] Arquivo "%arquivo%" nao encontrado na pasta atual.
    pause
    goto menu
)

echo [STATUS] Processando pautas de "%arquivo%"...
if exist venv\Scripts\activate (call venv\Scripts\activate)
python gerador_por_csv.py "%arquivo%"
echo.
echo [OK] Processamento finalizado!
pause
goto menu

:reset_api
cls
if exist token.pickle (
    del token.pickle
    echo [OK] Token removido. Faca novo login no proximo ciclo.
) else (
    echo [INFO] Token ja removido ou inexistente.
)
pause
goto menu

:limpar_hist
cls
if exist historico.json (
    del historico.json
    echo [OK] Historico zerado.
)
pause
goto menu

:sair
exit
