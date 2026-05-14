# iPhone Mirroring Automation

Локальный проект для автоматизации действий на iPhone через окно **iPhone Mirroring / Видеоповтор iPhone** на Mac.

Идея простая: Mac видит iPhone как окно. Скрипт находит это окно, делает скриншоты его области и выполняет действия мышью/клавиатурой через macOS Accessibility.

## Возможности

- найти окно iPhone Mirroring;
- проверить готовность macOS к автоматизации;
- сделать скриншот области телефона;
- активировать окно телефона перед запуском;
- разблокировать телефон отдельной командой;
- выполнить сценарий из JSON;
- кликать по относительным координатам окна;
- листать экран через `scroll` и `swipe`;
- вводить код доступа через переменную окружения;
- автоматически ждать 1.5 секунды между действиями;
- вводить текст;
- нажимать клавиши;
- ждать между действиями.

## Требования

- macOS с приложением iPhone Mirroring;
- Python 3.10+;
- выданные разрешения macOS:
  - **System Settings -> Privacy & Security -> Accessibility** для Terminal/iTerm/Codex;
  - **Screen Recording** для Terminal/iTerm/Codex, если скриншоты черные или пустые.

## Быстрый старт

```bash
cd iphone-mirroring-automation
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
phone-auto doctor
phone-auto locate
phone-auto unlock
phone-auto screenshot screenshots/current.png
phone-auto run examples/open-search.json
```

Если при запуске нужен код доступа, не храните его в сценарии. Перед запуском задайте переменную окружения:

```bash
export PHONE_PASSCODE="2009"
```

Если приложение называется иначе, передайте имя явно:

```bash
phone-auto locate --app "Видеоповтор iPhone"
phone-auto doctor --app "Видеоповтор iPhone"
phone-auto run examples/open-search.json --app "Видеоповтор iPhone"
```

Быстрая разблокировка без полного сценария:

```bash
phone-auto unlock
phone-auto unlock --screenshot screenshots/unlocked.png
```

По умолчанию команда читает код из `PHONE_PASSCODE`. Для разового ручного запуска можно передать `--code`, но для обычной работы лучше использовать переменную окружения, чтобы код не попадал в историю shell.

## Формат сценария

```json
{
  "name": "Example",
  "step_delay_seconds": 1.5,
  "steps": [
    { "action": "tap", "x": 0.5, "y": 0.9 },
    { "action": "scroll", "direction": "down", "amount": 0.55 },
    { "action": "type", "text": "hello" },
    { "action": "key", "key": "return" },
    { "action": "wait", "seconds": 1 },
    { "action": "screenshot", "path": "screenshots/after.png" }
  ]
}
```

Координаты `x` и `y` у `tap` относительные: `0.0` это левый/верхний край окна, `1.0` это правый/нижний край. Так сценарии переживают перенос и изменение размера окна.

Для кода доступа используйте:

```json
{ "action": "passcode", "env": "PHONE_PASSCODE", "delay": 0.15 }
```

Черновик алгоритма для ленты лежит в `workflows/social-engagement.json`.

По умолчанию runner ждет `1.5` секунды после каждого действия. Для конкретного запуска можно переопределить:

```bash
phone-auto run examples/open-search.json --step-delay 2
```

## Команды

```bash
phone-auto doctor
phone-auto locate
phone-auto unlock
phone-auto screenshot screenshots/current.png
phone-auto run examples/open-search.json
```

## Ограничения

Это UI-автоматизация через экран, поэтому она чувствительна к:

- блокировке телефона;
- всплывающим системным диалогам;
- изменению языка/раскладки;
- изменению положения элементов в приложении;
- отсутствию разрешений Accessibility и Screen Recording.

Для стабильных бизнес-сценариев лучше постепенно добавить распознавание изображения/OCR и проверки состояния экрана перед каждым действием.
