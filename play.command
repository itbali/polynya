#!/bin/bash
# двойной щелчок: локальный сервер + браузер
cd "$(dirname "$0")"; exec python3 serve.py 8060 --open
