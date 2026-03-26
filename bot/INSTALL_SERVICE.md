# Установка бота как службы Windows (работает всегда)

## 1. Скачайте NSSM
https://nssm.cc/download

## 2. Распакуйте в папку (например C:\nssm)

## 3. Откройте PowerShell от имени администратора:
```powershell
cd C:\nssm
.\nssm.exe install TGBot "c:\Python\python.exe" "c:\Users\besti\Desktop\tg bot\bot\main.py"
```

## 4. Настройте службу:
```powershell
.\nssm.exe set TGBot DisplayName "Telegram Game Bot"
.\nssm.exe set TGBot Start SERVICE_AUTO_START
.\nssm.exe set TGBot AppDirectory "c:\Users\besti\Desktop\tg bot\bot"
```

## 5. Запустите:
```powershell
.\nssm.exe start TGBot
```

## Готово!
Бот работает как служба Windows — запускается автоматически при включении ПК.

## Управление:
- Остановить: `.\nssm.exe stop TGBot`
- Удалить: `.\nssm.exe remove TGBot confirm`
- Логи: `.\nssm.exe status TGBot`
