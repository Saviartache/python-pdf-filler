# -*- coding: utf-8 -*-
"""
Excel template generator for form 34002.
Creates empty or sample-filled ``.xlsx`` files.
"""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd
from faker import Faker

from src.config.constants import ALL_COLUMNS_34002, DEFAULT_TEMPLATE_RECORDS_COUNT


class TemplateGenerator:
    """Generates Excel template files for form 34002."""

    def __init__(self) -> None:
        self._columns = list(ALL_COLUMNS_34002)

    # -- public API -----------------------------------------------------------

    def create_empty(self, output_path: Path) -> None:
        """Write an empty ``.xlsx`` with all required column headers."""
        df = pd.DataFrame(columns=self._columns)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(output_path, index=False, engine="openpyxl")
        print(f"Пустой шаблон для формы 34002 создан: {output_path}")

    def create_filled(
        self,
        output_path: Path,
        count: int = DEFAULT_TEMPLATE_RECORDS_COUNT,
    ) -> None:
        """Write a ``.xlsx`` populated with *count* fake records."""
        fake = Faker("ru_RU")
        records = [self._generate_record(fake) for _ in range(count)]
        df = pd.DataFrame(records, columns=self._columns)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(output_path, index=False, engine="openpyxl")
        print(f"Заполненный тестовый шаблон для формы 34002 создан: {output_path}")
        print(f"   Создано тестовых записей: {count}")

    # -- internals ------------------------------------------------------------

    @staticmethod
    def _generate_record(fake: Faker) -> dict[str, str]:
        """Build one random record dict keyed by column name."""

        # --- helpers ---------------------------------------------------------
        def _digits(n: int) -> str:
            return "".join(str(random.randint(0, 9)) for _ in range(n))

        def _pick_one(*options: str) -> tuple[str, ...]:
            chosen = random.choice(range(len(options)))
            return tuple("1" if i == chosen else "" for i in range(len(options)))

        def _name(is_male: bool) -> tuple[str, str, str]:
            if is_male:
                return (
                    fake.last_name_male(),
                    fake.first_name_male(),
                    fake.middle_name_male(),
                )
            return (
                fake.last_name_female(),
                fake.first_name_female(),
                fake.middle_name_female(),
            )

        # --- data generation -------------------------------------------------
        причина = _pick_one("addr", "founder", "person")
        вид_участия = _pick_one("founder", "person")
        способ = _pick_one("email", "post")

        male = random.choice((True, False))
        фамилия, имя, отчество = _name(male)

        male2 = random.choice((True, False))
        фам_з, имя_з, отч_з = _name(male2)

        org_forms = [
            "Общество с ограниченной ответственностью",
            "Акционерное общество",
            "Публичное акционерное общество",
        ]
        org_name = (
            fake.company()
            .replace("ООО ", "")
            .replace("АО ", "")
            .replace("ПАО ", "")
        )
        полное_наименование = f"{random.choice(org_forms)} '{org_name}'"

        серия = _digits(4)
        номер = _digits(6)
        код1, код2 = _digits(3), _digits(3)

        обстоятельства_list = [
            "Обнаружена недостоверность сведений об адресе юридического лица в ЕГРЮЛ.",
            "В реестре указаны недостоверные сведения об учредителе организации.",
            "Выявлены несоответствия в данных о лице, имеющем право действовать от имени юридического лица.",
        ]

        return {
            "ОГРН": _digits(13),
            "ИНН_юрлица": _digits(10),
            "причина_адрес": причина[0],
            "причина_учредитель": причина[1],
            "причина_лицо": причина[2],
            "фамилия": фамилия,
            "имя": имя,
            "отчество": отчество,
            "ИНН_физлица": _digits(12),
            "вид_участия_учредитель": вид_участия[0],
            "вид_участия_лицо": вид_участия[1],
            "обстоятельства": random.choice(обстоятельства_list),
            "тип_заявителя": str(random.choice((1, 2, 3))),
            "ОГРН_заинтересованного": _digits(13),
            "ИНН_заинтересованного": _digits(10),
            "полное_наименование": полное_наименование,
            "фамилия_заявителя": фам_з,
            "имя_заявителя": имя_з,
            "отчество_заявителя": отч_з,
            "ИНН_заявителя": _digits(12),
            "дата_рождения_заявителя": fake.date_of_birth(
                minimum_age=18, maximum_age=80
            ).strftime("%d.%m.%Y"),
            "место_рождения_заявителя": f"г. {fake.city()}",
            "вид_документа": "Паспорт гражданина РФ",
            "код_документа": "21",
            "серия_номер_документа": f"{серия} {номер}",
            "дата_выдачи": fake.date_between(
                start_date="-20y", end_date="-1y"
            ).strftime("%d.%m.%Y"),
            "кем_выдан": f"ОУФМС России по {fake.administrative_unit()}",
            "код_подразделения": f"{код1}-{код2}",
            "телефон": f"+7 ({random.randint(900, 999)}) "
            f"{random.randint(100, 999)}-{random.randint(10, 99)}-{random.randint(10, 99)}",
            "email": fake.email(),
            "способ_email": способ[0],
            "способ_почта": способ[1],
        }
