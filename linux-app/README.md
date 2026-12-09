# Zapret Control (Linux) — исходники

Приложение (Python 3 + Tkinter) для управления zapret на Linux на базе [Sergeydigl3/zapret-discord-youtube-linux](https://github.com/Sergeydigl3/zapret-discord-youtube-linux) и [tg-ws-proxy](https://github.com/Flowseal/tg-ws-proxy).

> Готовые бинарники в этом окружении не собирались. Это исходный код: запустите/соберите на Linux.

## Возможности

- Запуск/остановка, стратегия, установка/управление сервисом (через `service.sh` базы zapret-linux)
- Управление TgProxy: установить, запустить/остановить, порт, автообновление
- Проверки доступности сервисов
- Базовые настройки (gamefilter, IPSet), автозапуск приложения (desktop autostart)

## Зависимости

- Python 3.8+
- Tkinter: `python3-tk` (Debian/Ubuntu) / `tk` (Arch/Fedora)
- `git`, `curl`, `nftables` (для zapret), права sudo/polkit при управлении сервисом

## Запуск из исходников

```bash
cd linux-app
python3 zapret_control_linux.py
```

По кнопке «Установить» приложение клонирует базу zapret-linux в `~/.local/share/zapret-control-linux/base` (или `$XDG_DATA_HOME`), скачивает `nfqws` и стратегии, создаёт `conf.env` и устанавливает службу. Если папка базы уже существует, но повреждена, она сохраняется рядом как `base.broken-*`, а не удаляется.

TgProxy ставится в `~/.local/share/zapret-control-linux/tgproxy/tg-ws-proxy`, конфиг — в `$XDG_CONFIG_HOME/TgWsProxy/config.json` (по умолчанию `~/.config/TgWsProxy/config.json`). При запуске раз в сутки проверяется новая версия TgProxy; сам zapret автоматически не обновляется. Готовой ARM-сборки TgProxy у апстрима нет — на ARM приложение сообщит об этом.

Для управления службой нужен `pkexec` (PolicyKit) или настроенный `sudo`. Настройки Game Filter/IPSet пишутся в `conf.env` и список `zapret-latest/lists/ipset-all.txt`; после сохранения работающая служба перезапускается.

## Сборка в исполняемый файл (опционально)

На Linux с установленным PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name ZapretControl zapret_control_linux.py
```

Бинарник появится в `dist/ZapretControl`.