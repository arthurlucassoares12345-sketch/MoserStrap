# MoserStrap

Aplicativo desktop em Python/Tkinter para editar o arquivo `ClientAppSettings.json` do Roblox.

## Executar

Requer Python 3.8+ com Tkinter instalado. Não há dependências de terceiros.

```bash
python3 moserstrap.py
```

No Windows:

```powershell
py moserstrap.py
```

## Gerar o aplicativo Windows

No Windows, execute no PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\build_windows.ps1
```

O resultado será `dist\MoserStrap.exe`.

O aplicativo tenta localizar o arquivo automaticamente. Se não encontrar, use **Escolher arquivo…** para selecionar um arquivo existente ou indicar onde criar `ClientAppSettings.json`. Backups ficam em `~/.moserstrap/backups`.

FastFlags podem deixar de ser suportadas ou ser ignoradas pelo Roblox. Use os presets por sua conta e mantenha backups antes de alterar as configurações.

## Testes

```bash
python3 -m unittest discover -s tests
```
