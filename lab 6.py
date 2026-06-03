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
            raise ValueError("Некоректний формат телефону")
        self._phone = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        cleaned = value.strip()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1] or len(cleaned) < 5:
            raise ValueError("Некоректний формат email")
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
            raise ValueError("Знижка має бути від 0 до 100%")
        self.discount = discount

    def get_detailed_info(self) -> str:
        return f"[VIP] {super().get_detailed_info()} | Знижка: {self.discount}%"


class CorporateClient(Client):
    def __init__(self, name: str, phone: str, email: str, company_name: str, revenue: float = 0.0):
        super().__init__(name, phone, email, revenue)
        if len(company_name.strip()) < 2:
            raise ValueError("Назва компанії закоротка")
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

    # =========================================================================
    # НОВІ МЕТОДИ ДЛЯ ВИКОНАННЯ ЗАВДАНЬ ЗІ СКРІНШОТІВ
    # =========================================================================

    # ЗАВДАННЯ 2: Повний бекап системи (pickle)
    def save_system_backup(self, filename: str = "system_backup.pkl"):
        try:
            with open(filename, "wb") as f:
                pickle.dump(self._clients_list, f)
            print(
                f"[PICKLE SUCCESS] Усі об'єкти ({len(self._clients_list)} шт.) та їхній стан збережено у бінарний файл: '{filename}'")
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

    # ЗАВДАННЯ 3: Табличний звіт (csv)
    def export_to_csv(self, filename: str = "crm_report.csv"):
        if not self._clients_list:
            print("[CSV WARNING] Немає даних для експорту. База порожня.")
            return
        try:
            # utf-8-sig гарантує автоматичне розпізнавання кирилиці в Excel без кракозябр
            with open(filename, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                # Заголовки плоскої таблиці
                writer.writerow(["Тип клієнта", "Ім'я", "Телефон", "Email", "Оборот (грн)", "Специфічні атрибути"])

                for client in self._clients_list:
                    client_type = type(client).__name__
                    extra_info = "-"
                    if isinstance(client, VIPClient):
                        extra_info = f"Знижка {client.discount}%"
                    elif isinstance(client, CorporateClient):
                        extra_info = f"Компанія: {client.company_name}"

                    writer.writerow([client_type, client.name, client.phone, client.email, client.revenue, extra_info])
            print(f"[CSV SUCCESS] Дані успішно експортовано у пласку таблицю: '{filename}' (готово для Excel).")
        except Exception as e:
            print(f"[CSV ERROR] Помилка експорту у CSV: {e}")


# ЗАВДАННЯ 4: Зовнішні налаштування (json)
def load_external_config(filename: str = "config.json") -> dict:
    default_config = {
        "company_name": "Andrii Vadymovych Tech CRM",
        "csv_export_path": "crm_report.csv",
        "backup_file_path": "system_backup.pkl"
    }

    if not os.path.exists(filename):
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(default_config, f, indent=4, ensure_ascii=False)
            print(f"[JSON INIT] Створено новий конфігураційний файл за замовчуванням: '{filename}'")
            return default_config
        except Exception as e:
            print(f"[JSON ERROR] Не вдалося створити файл конфігурації: {e}")
            return default_config
    else:
        try:
            with open(filename, "r", encoding="utf-8") as f:
                config = json.load(f)
            print(f"[JSON LOADED] Налаштування успішно зчитано з '{filename}'.")
            return config
        except Exception as e:
            print(f"[JSON ERROR] Помилка парсингу JSON. Використовуються дефолтні налаштування. Опис: {e}")
            return default_config


# Блок демонстрації результатів
if __name__ == "__main__":
    # Етап 1: Завантаження зовнішніх JSON-налаштувань (Завдання 4)
    config = load_external_config("config.json")

    manager_profile = ManagerProfile(username="Andrii_Sales", role="Manager", department="Sales")
    crm_system = CRMManager(manager_profile)
    auditor = BusinessAuditor(currency_rate=40.0)

    # Етап 2: Автоматичне відновлення даних за допомогою Pickle (Завдання 2)
    backup_file = config.get("backup_file_path", "system_backup.pkl")
    data_restored = crm_system.load_system_backup(backup_file)

    if not data_restored:
        print("[CRM NOTICE] Файл бекапу відсутній або порожній. Заповнюємо тестовими даними...")
        crm_system.add_client(Client("Іван", "+380501111111", "ivan@gmail.com", 800.0))
        crm_system.add_client(VIPClient("Олег", "+380672222222", "oleg@gmail.com", 15.0, 4500.0))
        crm_system.add_client(CorporateClient("Анна", "+380933333333", "anna@corp.com", "ТОВ Вектор", 12000.0))
        crm_system.add_client(Client("Марія", "+380444444444", "maria@gmail.com", 2500.0))

    while True:
        print("\n================ ГОЛОВНЕ МЕНЮ CRM ================")
        print(f"Назва компанії (з JSON): {config.get('company_name')}")
        print("==================================================")
        print("1. Додати нового клієнта")
        print("2. Переглянути список клієнтів (Dashboard)")
        print("3. Протестувати стан Функтора (обчислення + історія)")
        print("4. Протестувати Кастомний Ітератор (фільтрація)")
        print("5. Протестувати Роботу Генератора (пагінація через yield)")
        print("6. [ЗАВДАННЯ 3] Експортувати звіт у CSV-файл")
        print("7. [ЗАВДАННЯ 2] Зберегти Повний бекап системи (Pickle)")
        print("8. Вийти з програми")
        print("==================================================")

        choice = input("Оберіть дію (1-8): ").strip()

        if choice == "8":
            print("Завершення роботи. Не забудьте зробити бекап (пункт 7) для тесту відновлення даних!")
            break

        elif choice == "1":
            try:
                c_name = input("Введіть ім'я клієнта: ")
                c_phone = input("Введіть телефон (+...): ")
                c_email = input("Введіть email: ")
                c_revenue = float(input("Введіть оборот (грн): ") or 0.0)
                new_client = Client(name=c_name, phone=c_phone, email=c_email, revenue=c_revenue)
                crm_system.add_client(new_client)
            except ValueError as e:
                print(f"\nПомилка введення: {e}")

        elif choice == "2":
            crm_system.show_dashboard(config.get("company_name"))

        elif choice == "3":
            print("\n--- ДЕМОНСТРАЦІЯ РОБОТИ ФУНКТОРА ---")
            if not crm_system._clients_list:
                print("Додайте клієнтів спочатку")
                continue
            for client in crm_system._clients_list:
                usd_revenue = auditor(client.name, client.revenue)
                print(f"Обчислено для {client.name}: {client.revenue} грн -> ${usd_revenue}")
            print(f"\n[СТАН ФУНКТОРА] Всього викликів: {auditor.call_count}")
            print("[ІСТОРІЯ ЗМІН СТАНУ]:")
            for record in auditor.history:
                print(record)

        elif choice == "4":
            print("\n--- ДЕМОНСТРАЦІЯ КАСТОМНОГО ІТЕРАТОРА (Фільтрація) ---")
            try:
                limit = float(input("Введіть мінімальний оборот для фільтрації: ") or 2000.0)
                filtered_iterator = ClientFilterIterator(crm_system._clients_list, limit)
                count = 0
                for client in filtered_iterator:
                    print(f" Знайдено -> {client.get_detailed_info()}")
                    count += 1
                if count == 0:
                    print("Жодного клієнта не знайдено.")
            except ValueError as e:
                print(f"Помилка: {e}")

        elif choice == "5":
            print("\n--- ДЕМОНСТРАЦІЯ ГЕНЕРАТОРА (Пагінація) ---")
            size = int(input("Скільки об'єктів виводити за один крок (page size): ") or 2)
            pages_generator = crm_system.paginate_clients(page_size=size)
            step = 1
            for page in pages_generator:
                print(f"\n[Крок генератора {step}] Порція даних:")
                for client in page:
                    print(f"  * {client.name} (Оборот: {client.revenue} грн)")
                step += 1
                input("Натисніть Enter для наступної порції...")
            print("\nГенератор закінчив роботу.")

        elif choice == "6":
            csv_path = config.get("csv_export_path", "crm_report.csv")
            crm_system.export_to_csv(csv_path)

        elif choice == "7":
            crm_system.save_system_backup(backup_file)

