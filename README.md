# Учёт компьютерной техники организации

Консольная программа для учёта компьютеров, ноутбуков, мониторов, принтеров, серверов и сетевых устройств.

## Запуск

```
python3 src/uchet.py add --inventory-no INV-001 --eq-type ноутбук --model "ThinkPad E14" --serial-no SN-1001 --location "кабинет 214" --owner "Иванова А.С." --status "в эксплуатации"
python3 src/uchet.py list
python3 src/uchet.py find --inventory-no INV-001
python3 src/uchet.py status --inventory-no INV-001 --status "в ремонте"
python3 src/uchet.py report
```

## Проверка

```
python3 -m unittest tests/test_uchet.py
```

База данных создаётся в файле `data/equipment.db` и в репозиторий не входит.

Публичный репозиторий: https://github.com/mbbvdd/uchet-tehniki

## Ветки

- `main` содержит текущую версию проекта.
- `lc-initiation` соответствует этапу инициации.
- `lc-requirements` соответствует этапу анализа требований.
- `lc-design` соответствует этапу проектирования.
- `lc-implementation` соответствует этапу реализации.
- `lc-testing` соответствует этапу тестирования.
- `lc-deployment` соответствует этапу внедрения.
- `lc-maintenance` соответствует этапу сопровождения.

Репозиторий опубликован на GitHub.
Проверка команд git fetch и git pull.
