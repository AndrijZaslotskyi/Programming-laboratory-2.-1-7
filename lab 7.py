from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import time
import json
import pickle
import csv
import os


# Enum
class InteractionType(Enum):
    CALL = "Телефонний дзвінок"
    EMAIL = "Електронний лист"
    MEETING = "Особиста зустріч"


# Структура даних
@dataclass
class ManagerProfile:
    username: str
    role: str
    department: str


# ЗАВДАННЯ 2 (Попереднє): Функтор із збереженням стану
class BusinessAuditor:
    def __init__(self, currency_rate: float = 40.0):
        self.currency_rate = currency_rate
        self.call_count = 0
        self.history = []

    def __call__(self, client_name: str, revenue: float) -> float:
        self.call_count += 1
        converted = round(revenue / self.currency_rate, 2)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history.append(f"[{timestamp}] Виклик #{self.call_count}: Клієнт '{client_name}' -> ${converted}")
        return converted


# ЗАВДАННЯ 3 (Попереднє): Кастомний ітератор для фільтрації даних
class ClientFilterIterator:
    def __init__(self, clients_list, min_revenue: float):
        self._clients = clients_list
        self._min_revenue = min_revenue
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self._index < len(self._clients):
            client = self._clients[self._index]
            self._index += 1
            if client.revenue >= self._min_revenue:
                return client
        raise StopIteration


# Контекстний менеджер
class InteractionSession:
    def __init__(self, client_name: str, interaction_type: InteractionType, timeout: float = 1.5):
        self.client_name = client_name
        self.interaction_type = interaction_type
        self.timeout = timeout
        self.start_time = None
        self.end_time = None
        self.status = "Active"

    def __enter__(self):
        self.start_time = datetime.now()
        print(f"\n[СЕСІЯ ВІДКРИТА] Початок взаємодії з '{self.client_name}' ({self.interaction_type.value})")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()

        if duration > self.timeout:
            self.status = "Expired"
            print(f"[ТАЙМ-АУТ] Сесія тривала {duration:.2f} сек. і перевищила ліміт {self.timeout} сек!")
        else:
            self.status = "Completed"
            print(f"[СЕСІЯ ЗАКРИТА] Завершено вчасно за {duration:.2f} сек. Статус: {self.status}")
        return False


# Базовий клас
class Client:
    def __init__(self, name: str, phone: str, email: str, revenue: float = 0.0):
        self.name = name
        self.phone = phone
        self.email = email
        self.revenue = revenue

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        cleaned = value.strip()
        if not cleaned.startswith("+") or not cleaned[1:].isdigit() or not (10 <= len(cleaned) <= 15):
            raise ValueError("Некоректний формат телефону! Має починатися з '+' та містити лише цифри (10-15 знаків).")
        self._phone = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        cleaned = value.strip()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1] or len(cleaned) < 5:
            raise ValueError("Некоректний формат email!")
        self._email = cleaned

    def __add__(self, other):
        if isinstance(other, (int, float)):
            self.revenue += other
            return self
        elif isinstance(other, Client):
            return self.revenue + other.revenue
        raise TypeError("Операція не підтримується")

    def get_detailed_info(self) -> str:
        return f"Клієнт: {self.name} | Тел: {self.phone} | Оборот: {self.revenue} грн | Email: {self.email}"


# Наслідування та поліморфізм
class VIPClient(Client):
    def __init__(self, name: str, phone: str, email: str, discount: float, revenue: float = 0.0):
        super().__init__(name, phone, email, revenue)
        if not (0 <= discount <= 100):
            raise ValueError("Знижка має бути в діапазоні від 0 до 100%")
        self.discount = discount

    def get_detailed_info(self) -> str:
        return f"[VIP] {super().get_detailed_info()} | Знижка: {self.discount}%"


class CorporateClient(Client):
    def __init__(self, name: str, phone: str, email: str, company_name: str, revenue: float = 0.0):
        super().__init__(name, phone, email, revenue)
        if len(company_name.strip()) < 2:
            raise ValueError("Назва компанії закоротка (мінімум 2 символи)")
        self.company_name = company_name

    def get_detailed_info(self) -> str:
        return f"[CORP] {super().get_detailed_info()} | Компанія: {self.company_name}"


# Клас-менеджер
class CRMManager:
    def __init__(self, manager_profile: ManagerProfile):
        self.profile = manager_profile
        self._clients_list = []

    def add_client(self, client_obj: Client):
        self._clients_list.append(client_obj)
        print(f"Система: Додано об'єкт типу {type(client_obj).__name__}")

    def __iter__(self):
        sorted_clients = sorted(self._clients_list, key=lambda c: c.revenue)
        return iter(sorted_clients)

    def paginate_clients(self, page_size: int = 2):
        for i in range(0, len(self._clients_list), page_size):
            yield self._clients_list[i:i + page_size]

    def show_dashboard(self, company_name: str = "Наша компанія"):
        print(f"\n--- CRM DASHBOARD | {company_name.upper()} ---")
        if not self._clients_list:
            print("[База даних порожня]")
            return
        for client in self:
            print(client.get_detailed_info())

    def save_system_backup(self, filename: str = "system_backup.pkl"):
        try:
            with open(filename, "wb") as f:
                pickle.dump(self._clients_list, f)
            print(
                f"[PICKLE SUCCESS] Усі об'єкти ({len(self._clients_list)} шт.) та їхній стан збережено у файл: '{filename}'")
        except Exception as e:
            print(f"[PICKLE ERROR] Не вдалося зберегти бекап: {e}")

    def load_system_backup(self, filename: str = "system_backup.pkl") -> bool:
        if os.path.exists(filename):
            try:
                with open(filename, "rb") as f:
                    self._clients_list = pickle.load(f)
                print(f"[PICKLE LOADED] Стан системи відновлено! Зчитано об'єктів: {len(self._clients_list)}")
                return True
            except Exception as e:
                print(f"[PICKLE ERROR] Помилка зчитування файлу бекапу: {e}")
        return False

    def export_to_csv(self, filename: str = "crm_report.csv"):
        if not self._clients_list:
            print("[CSV WARNING] Немає даних для експорту. База порожня.")
            return
        try:
            with open(filename, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["Тип клієнта", "Ім'я", "Телефон", "Email", "Оборот (грн)", "Специфічні атрибути"])

                for client in self._clients_list:
                    client_type = type(client).__name__
                    extra_info = "-"
                    if isinstance(client, VIPClient):
                        extra_info = f"Знижка {client.discount}%"
                    elif isinstance(client, CorporateClient):
                        extra_info = f"Компанія: {client.company_name}"

                    writer.writerow([client_type, client.name, client.phone, client.email, client.revenue, extra_info])
            print(f"[CSV SUCCESS] Дані успішно експортовано у CSV-файл: '{filename}'.")
        except Exception as e:
            print(f"[CSV ERROR] Помилка експорту у CSV: {e}")


def load_external_config(filename: str = "config.json") -> dict:
    default_config = {
        "company_name": "Andrii Tech CRM",
        "csv_export_path": "crm_report.csv",
        "backup_file_path": "system_backup.pkl"
    }
    if not os.path.exists(filename):
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(default_config, f, indent=4, ensure_ascii=False)
            return default_config
        except Exception:
            return default_config
    else:
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_config


# =========================================================================
# ТОЧКА ВХОДУ ТА ДИСПЕТЧЕР КОМАНД (ЗАВДАННЯ 2, 3)
# =========================================================================
if __name__ == "__main__":
    config = load_external_config("config.json")
    manager_profile = ManagerProfile(username="Andrii_Manager", role="Admin", department="Sales")
    crm_system = CRMManager(manager_profile)
    auditor = BusinessAuditor(currency_rate=40.0)

    backup_file = config.get("backup_file_path", "system_backup.pkl")
    crm_system.load_system_backup(backup_file)

    while True:
        print("\n================ ГОЛОВНЕ МЕНЮ CRM ================")
        print(f"Компанія: {config.get('company_name')}")
        print("==================================================")
        print("1. Вивід усіх об'єктів системи")
        print("2. Додавання нового об'єкта (ручне введення)")
        print("3. Збереження стану у pickle")
        print("4. Експорт звіту у csv")
        print("5. [Демо] Перегляд додаткових компонентів (функтор/ітератор)")
        print("6. Безпечний вихід із програми")
        print("==================================================")

        choice = input("Оберіть дію (1-6): ").strip()

        # ЗАВДАННЯ 3: Вся логіка викликів методів та введення обгорнута в try...except всередині циклу
        try:
            # ЗАВДАННЯ 2: Реалізація обробки вибору через оператор match/case
            match choice:
                case "1":
                    crm_system.show_dashboard(config.get("company_name"))

                case "2":
                    print("\n--- Ручне додавання нового об'єкта ---")
                    print("Оберіть тип клієнта для створення:")
                    print("1. Звичайний Клієнт")
                    print("2. VIP Клієнт")
                    print("3. Корпоративний Клієнт")
                    type_choice = input("Ваш вибір: ").strip()

                    c_name = input("Введіть ім'я: ").strip()
                    c_phone = input("Введіть телефон (+...): ").strip()
                    c_email = input("Введіть email: ").strip()

                    # Потенційне місце для помилки ValueError (якщо замість числа ввести текст)
                    revenue_str = input("Введіть оборот (числове значення): ").strip()
                    c_revenue = float(revenue_str) if revenue_str else 0.0

                    match type_choice:
                        case "1" | "":
                            new_obj = Client(c_name, c_phone, c_email, c_revenue)
                        case "2":
                            discount_str = input("Введіть знижку (числове значення %): ").strip()
                            c_discount = float(discount_str) if discount_str else 0.0
                            new_obj = VIPClient(c_name, c_phone, c_email, c_discount, c_revenue)
                        case "3":
                            c_company = input("Введіть назву компанії: ").strip()
                            new_obj = CorporateClient(c_name, c_phone, c_email, c_company, c_revenue)
                        case _:
                            print("Невідомий тип. Створюється базовий об'єкт Client.")
                            new_obj = Client(c_name, c_phone, c_email, c_revenue)

                    crm_system.add_client(new_obj)

                case "3":
                    crm_system.save_system_backup(backup_file)

                case "4":
                    csv_path = config.get("csv_export_path", "crm_report.csv")
                    crm_system.export_to_csv(csv_path)

                case "5":
                    print("\n--- ДЕМОНСТРАЦІЯ ІНШИХ ФУНКЦІЙ ---")
                    if not crm_system._clients_list:
                        print("Система порожня. Додайте об'єкти для тестування.")
                        continue

                    # Краш-тест для кастомного ітератора (введення тексту замість ліміту обороту)
                    limit_str = input("Введіть мінімальний оборот для фільтрації ітератором: ").strip()
                    limit = float(limit_str) if limit_str else 0.0

                    print("[Тест кастомного ітератора]:")
                    filtered = ClientFilterIterator(crm_system._clients_list, limit)
                    for client in filtered:
                        print(f"  > {client.name} (Оборот: {client.revenue})")

                case "6":
                    # Критерій зі скріншоту 2: Безпечний вихід з автоматичним збереженням та сповіщенням
                    print("\n[ВИХІД] Ініційовано процес коректного завершення роботи.")
                    print("[АВТОЗБЕРЕЖЕННЯ] Запуск автоматичного збереження стану системи...")
                    crm_system.save_system_backup(backup_file)
                    print("[ПОВІДОМЛЕННЯ] Стан системи успішно автозбережено. Програма завершила роботу!")
                    break

                case _:
                    print("[ПОМИЛКА] Неправильний вибір пункту меню! Спробуйте ще раз.")

        except (ValueError, TypeError) as error:
            # Критерій зі скріншоту 2: Перехоплення помилок валідації/типів даних та повернення в меню
            print(f"\n[КРАШ-ТЕСТ ЗАХИСТ] Виявлено некоректні дані: {error}")
            print("Програма НЕ впала! Повертаємо користувача до головного меню...\n")

