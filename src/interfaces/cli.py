# -*- coding: utf-8 -*-
"""
Interactive CLI menu.
All concrete dependencies are assembled here (Composition Root)
and injected into services via constructor injection.
"""
from __future__ import annotations

import sys
from pathlib import Path

from src.config.settings import Settings
from src.infrastructure.excel.reader import ExcelReader
from src.infrastructure.pdf.writer import PdfFormWriter
from src.services.form_filling import FormFillingService
from src.services.mappers.form_34001 import Form34001Mapper
from src.services.mappers.form_34002 import Form34002Mapper
from src.services.template_generator import TemplateGenerator


class CLI:
    """Interactive command-line interface for the application."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or Settings()
        self._excel_reader = ExcelReader()
        self._pdf_writer = PdfFormWriter()
        self._template_gen = TemplateGenerator()

    # -- public ---------------------------------------------------------------

    def run(self) -> None:
        """Main loop: show menu, dispatch user choice."""
        try:
            while True:
                self._print_menu()
                choice = self._get_choice()

                if choice == "1":
                    self._fill_form_34001()
                    break
                elif choice == "2":
                    self._fill_form_34002()
                    break
                elif choice == "3":
                    self._fill_both_forms()
                    break
                elif choice == "4":
                    self._create_empty_template()
                    break
                elif choice == "5":
                    self._create_filled_template()
                    break
                elif choice == "6":
                    print("\nДо свидания!")
                    sys.exit(0)

        except KeyboardInterrupt:
            print("\n\nПрервано пользователем.")
            sys.exit(1)
        except Exception as e:
            print(f"\nНеожиданная ошибка: {e}")
            sys.exit(1)

    # -- menu helpers ---------------------------------------------------------

    @staticmethod
    def _print_menu() -> None:
        print("\n" + "=" * 80)
        print("Заполнение PDF-форм из Excel")
        print("=" * 80)
        print("Выберите действие:\n")
        print("  1. Форма 34001")
        print("  2. Форма 34002")
        print("  3. Обе формы (34001 и 34002)")
        print("  4. Создать пустой шаблон Excel для формы 34002")
        print("  5. Создать заполненный тестовый шаблон Excel для формы 34002")
        print("  6. Выход")
        print("\n" + "-" * 80)

    @staticmethod
    def _get_choice() -> str:
        while True:
            choice = input("Введите номер (1-6): ").strip()
            if choice in {"1", "2", "3", "4", "5", "6"}:
                return choice
            print("Неверный выбор. Введите число от 1 до 6.")

    # -- actions --------------------------------------------------------------

    def _fill_form_34001(self) -> None:
        self._print_header("Заполнение формы 34001")
        service = FormFillingService(
            self._excel_reader, Form34001Mapper(), self._pdf_writer
        )
        s = self._settings
        try:
            count = service.process(
                s.excel_path, s.template_34001_path, s.output_path, s.output_prefix_34001
            )
            print(f"\nУспешно заполнено форм: {count}")
        except Exception as e:
            print(f"\nОшибка при заполнении формы 34001: {e}")
            sys.exit(1)

    def _fill_form_34002(self) -> None:
        self._print_header("Заполнение формы 34002")
        service = FormFillingService(
            self._excel_reader, Form34002Mapper(), self._pdf_writer
        )
        s = self._settings
        try:
            count = service.process(
                s.excel_path, s.template_34002_path, s.output_path, s.output_prefix_34002
            )
            print(f"\nУспешно заполнено форм: {count}")
        except Exception as e:
            print(f"\nОшибка при заполнении формы 34002: {e}")
            sys.exit(1)

    def _fill_both_forms(self) -> None:
        self._print_header("Заполнение обеих форм")
        total = 0

        print("\n" + "-" * 80)
        print("Форма 34001")
        print("-" * 80)
        service_1 = FormFillingService(
            self._excel_reader, Form34001Mapper(), self._pdf_writer
        )
        s = self._settings
        try:
            c1 = service_1.process(
                s.excel_path, s.template_34001_path, s.output_path, s.output_prefix_34001
            )
            total += c1
            print(f"Форма 34001: заполнено {c1} форм")
        except Exception as e:
            print(f"Ошибка при заполнении формы 34001: {e}")
            sys.exit(1)

        print("\n" + "-" * 80)
        print("Форма 34002")
        print("-" * 80)
        service_2 = FormFillingService(
            self._excel_reader, Form34002Mapper(), self._pdf_writer
        )
        try:
            c2 = service_2.process(
                s.excel_path, s.template_34002_path, s.output_path, s.output_prefix_34002
            )
            total += c2
            print(f"Форма 34002: заполнено {c2} форм")
        except Exception as e:
            print(f"Ошибка при заполнении формы 34002: {e}")
            sys.exit(1)

        print("\n" + "=" * 80)
        print(f"Всего заполнено форм: {total}")
        print("=" * 80)

    def _create_empty_template(self) -> None:
        self._print_header("Создание пустого шаблона Excel для формы 34002")
        path = self._settings.base_dir / "шаблон.xlsx"

        if path.exists():
            ans = input(f"\nФайл {path} уже существует. Перезаписать? (д/н): ").strip().lower()
            if ans not in ("д", "да", "y", "yes"):
                print("Отменено.")
                return

        try:
            self._template_gen.create_empty(path)
            print("\nШаблон содержит все необходимые колонки для формы 34002.")
            print("   Заполните данные и запустите заполнение формы.")
        except Exception as e:
            print(f"\nОшибка при создании шаблона: {e}")
            sys.exit(1)

    def _create_filled_template(self) -> None:
        self._print_header("Создание заполненного тестового шаблона Excel для формы 34002")

        raw = input("\nВведите количество записей для генерации (по умолчанию 100): ").strip()
        try:
            count = int(raw) if raw else 100
            if count <= 0:
                print("Количество должно быть больше 0. Используется значение по умолчанию: 100")
                count = 100
        except ValueError:
            print("Неверный формат числа. Используется значение по умолчанию: 100")
            count = 100

        path = self._settings.base_dir / "шаблон.xlsx"
        if path.exists():
            ans = input(f"\nФайл {path} уже существует. Перезаписать? (д/н): ").strip().lower()
            if ans not in ("д", "да", "y", "yes"):
                print("Отменено.")
                return

        try:
            print(f"\nГенерация {count} записей...")
            self._template_gen.create_filled(path, count=count)
            print("\nТестовый шаблон содержит примерные данные для формы 34002.")
            print("   Вы можете использовать его для проверки заполнения формы.")
        except Exception as e:
            print(f"\nОшибка при создании тестового шаблона: {e}")
            sys.exit(1)

    # -- presentation ---------------------------------------------------------

    @staticmethod
    def _print_header(title: str) -> None:
        print("\n" + "=" * 80)
        print(title)
        print("=" * 80)
