#!/usr/bin/env python3
"""Учёт компьютерной техники организации."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "equipment.db"

STATUSES = ("в эксплуатации", "на складе", "в ремонте", "списана")
TYPES = ("ПК", "ноутбук", "монитор", "принтер", "сервер", "сетевое устройство")


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inventory_no TEXT NOT NULL UNIQUE,
            eq_type TEXT NOT NULL,
            model TEXT NOT NULL,
            serial_no TEXT NOT NULL,
            location TEXT NOT NULL,
            owner TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def add_item(args: argparse.Namespace) -> None:
    if args.eq_type not in TYPES:
        raise SystemExit(f"Тип должен быть одним из: {', '.join(TYPES)}")
    if args.status not in STATUSES:
        raise SystemExit(f"Статус должен быть одним из: {', '.join(STATUSES)}")
    conn = connect()
    try:
        conn.execute(
            """
            INSERT INTO equipment
            (inventory_no, eq_type, model, serial_no, location, owner, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                args.inventory_no,
                args.eq_type,
                args.model,
                args.serial_no,
                args.location,
                args.owner,
                args.status,
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise SystemExit(f"Инвентарный номер {args.inventory_no} уже есть в базе")
    print(f"Добавлена единица техники {args.inventory_no}")


def list_items(_: argparse.Namespace) -> None:
    conn = connect()
    rows = conn.execute(
        "SELECT inventory_no, eq_type, model, location, owner, status FROM equipment ORDER BY inventory_no"
    ).fetchall()
    if not rows:
        print("Записей нет")
        return
    for row in rows:
        print(
            f"{row['inventory_no']}: {row['eq_type']} {row['model']}; "
            f"{row['location']}; {row['owner']}; {row['status']}"
        )


def find_item(args: argparse.Namespace) -> None:
    conn = connect()
    row = conn.execute(
        "SELECT * FROM equipment WHERE inventory_no = ?",
        (args.inventory_no,),
    ).fetchone()
    if row is None:
        raise SystemExit(f"Инвентарный номер {args.inventory_no} не найден")
    print(f"Инвентарный номер: {row['inventory_no']}")
    print(f"Тип: {row['eq_type']}")
    print(f"Модель: {row['model']}")
    print(f"Серийный номер: {row['serial_no']}")
    print(f"Место: {row['location']}")
    print(f"Ответственный: {row['owner']}")
    print(f"Статус: {row['status']}")


def set_status(args: argparse.Namespace) -> None:
    if args.status not in STATUSES:
        raise SystemExit(f"Статус должен быть одним из: {', '.join(STATUSES)}")
    conn = connect()
    cur = conn.execute(
        "UPDATE equipment SET status = ? WHERE inventory_no = ?",
        (args.status, args.inventory_no),
    )
    conn.commit()
    if cur.rowcount == 0:
        raise SystemExit(f"Инвентарный номер {args.inventory_no} не найден")
    print(f"Статус {args.inventory_no} изменён на «{args.status}»")


def report(_: argparse.Namespace) -> None:
    conn = connect()
    total = conn.execute("SELECT COUNT(*) AS n FROM equipment").fetchone()["n"]
    print(f"Всего единиц техники: {total}")
    for status in STATUSES:
        n = conn.execute(
            "SELECT COUNT(*) AS n FROM equipment WHERE status = ?",
            (status,),
        ).fetchone()["n"]
        print(f"{status}: {n}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Учёт компьютерной техники организации")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Добавить единицу техники")
    add.add_argument("--inventory-no", required=True)
    add.add_argument("--eq-type", required=True)
    add.add_argument("--model", required=True)
    add.add_argument("--serial-no", required=True)
    add.add_argument("--location", required=True)
    add.add_argument("--owner", required=True)
    add.add_argument("--status", default="на складе")
    add.set_defaults(func=add_item)

    lst = sub.add_parser("list", help="Показать список техники")
    lst.set_defaults(func=list_items)

    find = sub.add_parser("find", help="Найти единицу техники")
    find.add_argument("--inventory-no", required=True)
    find.set_defaults(func=find_item)

    status = sub.add_parser("status", help="Изменить статус")
    status.add_argument("--inventory-no", required=True)
    status.add_argument("--status", required=True)
    status.set_defaults(func=set_status)

    rep = sub.add_parser("report", help="Сводка по статусам")
    rep.set_defaults(func=report)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
