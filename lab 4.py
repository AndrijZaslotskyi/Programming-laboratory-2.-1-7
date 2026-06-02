from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import time


# 1. ПЕРЕЛІЧУВАНИЙ ТИП (Enum)
class InteractionType(Enum):
    CALL = "Телефонний дзвінок"
    EMAIL = "Електронний лист"
    MEETING = "Особиста зустріч"


# 2. СТРУКТУРА ДАНИХ (ManagerProfile)
@dataclass
class ManagerProfile:
    username: str
    role: str
    department: str


# =====================================================================
# [ЗАВДАННЯ 3]: КОНТЕКСТНИЙ МЕНЕДЖЕР ІЗ СЦЕНАРІЄМ "TIME-OUT"
# =====================================================================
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
            print(f"[СТАТУС ОБ'ЄКТА СЕСІЇ] -> {self.status}")
        else:
            self.status = "Completed"
            print(f"[СЕСІЯ ЗАКРИТА] Завершено вчасно за {duration:.2f} сек. Статус: {self.status}")
        return False


# 3. БАЗОВИЙ КЛАС (Client)
class Client:
    def __init__(self, name: str, phone: str, email: str, revenue: float = 0.0):
        self.name = name
        self.phone = phone  # Виклик сетера для валідації
        self.email = email  # Виклик сетера для валідації
        self.revenue = revenue  # Фінансовий показник для Математики бізнесу

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            raise ValueError("Номер телефону повинен починатися з '+'!")
        if not cleaned[1:].isdigit():
            raise ValueError("Номер телефону має містити лише цифри після '+'!")
        if not (10 <= len(cleaned) <= 15):
            raise ValueError("Довжина номера телефону має бути від 10 до 15 символів!")
        self._phone = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        cleaned = value.strip()
        if "@" not in cleaned:
            raise ValueError("Email повинен містити символ '@'!")
        parts = cleaned.split("@")
        if len(parts) < 2 or "." not in parts[-1]:
            raise ValueError("Email повинен містити крапку в доменній частині!")
        if len(cleaned) < 5:
            raise ValueError("Довжина email має бути не менше 5 символів!")
        self._email = cleaned

    # --- [ЗАВДАННЯ 1]: МАГІЧНИЙ МЕТОД "МАТЕМАТИКА БІЗНЕСУ" ---
    def __add__(self, other):
        if isinstance(other, (int, float)):
            self.revenue += other
            return self
        elif isinstance(other, Client):
            return self.revenue + other.revenue
        raise TypeError("Операція додавання не підтримується для цього типу.")

    def get_detailed_info(self) -> str:
        return f"Клієнт: {self.name} | Тел: {self.phone} | Оборот: {self.revenue} грн | Email: {self.email}"


# 4. НАСЛІДУВАННЯ ТА ПОЛІМОРФІЗМ
class VIPClient(Client):
    def __init__(self, name: str, phone: str, email: str, discount: float, revenue: float = 0.0):
        super().__init__(name, phone, email, revenue)
        if not (0 <= discount <= 100):
            raise ValueError("Знижка має бути в межах від 0 до 100%!")
        self.discount = discount

    def get_detailed_info(self) -> str:
        base_info = super().get_detailed_info()
        return f"[VIP] {base_info} | Знижка: {self.discount}%"


class CorporateClient(Client):
    def __init__(self, name: str, phone: str, email: str, company_name: str, revenue: float = 0.0):
        super().__init__(name, phone, email, revenue)
        if len(company_name.strip()) < 2:
            raise ValueError("Назва компанії має містити хоча б 2 символи!")
        self.company_name = company_name

    def get_detailed_info(self) -> str:
        base_info = super().get_detailed_info()
        return f"[CORPORATE] {base_info} | Компанія: {self.company_name}"


# 5. КЛАС-МЕНЕДЖЕР (Композиція)
class CRMManager:
    def __init__(self, manager_profile: ManagerProfile):
        self.profile = manager_profile
        self._clients_list = []

    def add_client(self, client_obj: Client):
        self._clients_list.append(client_obj)
        print(f"Система: Додано об'єкт типу {type(client_obj).__name__}")

    # --- [ЗАВДАННЯ 2]: КЛАС-МЕНЕДЖЕР З ОБМЕЖЕННЯМ ІТЕРАЦІЇ ---
    def __iter__(self):
        # Автоматичне сортування: від найнижчого доходу до найвищого
        sorted_clients = sorted(self._clients_list, key=lambda c: c.revenue)
        return iter(sorted_clients)

    def get_clients_count_by_type(self) -> dict:
        stats = {"Client": 0, "VIPClient": 0, "CorporateClient": 0}
        for client in self._clients_list:
            stats[type(client).__name__] += 1
        return stats

    def show_dashboard(self):
        print("\n--- CRM DASHBOARD (ВІДФІЛЬТРОВАНО ЗА ОБОРОТОМ) ---")
        print(f"Відповідальний менеджер: {self.profile.username} ({self.profile.department})")
        print("-" * 75)

        if not self._clients_list:
            print("[База даних порожня]")
            return

        # ВИКОРИСТАННЯ ЗАВДАННЯ 2: обходимо через self (викликає кастомний __iter__)
        for client in self:
            print(client.get_detailed_info())

        stats = self.get_clients_count_by_type()
        print("-" * 75)
        print(
            f"Статистика бази: Базові: {stats['Client']} | VIP: {stats['VIPClient']} | Корпоративні: {stats['CorporateClient']}")

    def create_session(self, client_obj: Client, interaction_type: InteractionType,
                       timeout: float = 1.5) -> InteractionSession:
        return InteractionSession(client_obj.name, interaction_type, timeout)


# 6. БЛОК ДЕМОНСТРАЦІЇ
if __name__ == "__main__":
    print("--- CRM CLI: Система управління клієнтами ---")

    manager = ManagerProfile(username="Andrii_Sales", role="Manager", department="Sales")
    crm_system = CRMManager(manager)

    while True:
        print("\n================ ГОЛОВНЕ МЕНЮ CRM ================")
        print("1. Додати нового клієнта та зафіксувати сесію")
        print("2. Переглянути список усіх введених клієнтів (Dashboard + Статистика)")
        print("3. Вийти з програми")
        print("==================================================")

        choice = input("Оберіть дію (1-3): ").strip()

        if choice == "3":
            print("\nРоботу програми завершено. Дані збережено в межах сесії. Гарного дня!")
            break

        elif choice == "2":
            crm_system.show_dashboard()

        elif choice == "1":
            try:
                print(f"\nПоточний користувач: {crm_system.profile.username}")

                client_type = input("Оберіть тип клієнта (1 - Базовий, 2 - VIP, 3 - Корпоративний): ").strip()
                c_name = input("Введіть ім'я клієнта: ")
                c_phone = input("Введіть телефон: ")
                c_email = input("Введіть email: ")
                c_revenue = float(input("Введіть поточний оборот/дохід клієнта (грн): ") or 0.0)

                # Створення об'єкта
                if client_type == "1":
                    new_client = Client(name=c_name, phone=c_phone, email=c_email, revenue=c_revenue)
                elif client_type == "2":
                    c_discount = float(input("Введіть знижку (%): "))
                    new_client = VIPClient(name=c_name, phone=c_phone, email=c_email, discount=c_discount,
                                           revenue=c_revenue)
                elif client_type == "3":
                    c_company = input("Введіть назву компанії: ")
                    new_client = CorporateClient(name=c_name, phone=c_phone, email=c_email, company_name=c_company,
                                                 revenue=c_revenue)
                else:
                    raise ValueError("Некоректний тип клієнта!")

                print("\nОберіть тип взаємодії для сесії:")
                print("1 - Телефонний дзвінок")
                print("2 - Електронний лист")
                print("3 - Особиста зустріч")
                int_choice = input("Ваш вибір (1-3): ").strip()

                if int_choice == "1":
                    chosen_interaction = InteractionType.CALL
                elif int_choice == "2":
                    chosen_interaction = InteractionType.EMAIL
                elif int_choice == "3":
                    chosen_interaction = InteractionType.MEETING
                else:
                    print("[Увага] Некоректний вибір. Автоматично обрано: Телефонний дзвінок")
                    chosen_interaction = InteractionType.CALL

                crm_system.add_client(new_client)

                # Демонстрація Завдання 3: Ставимо жорсткий тайм-аут 0.5 сек, щоб спровокувати "Expired"
                print("\n[Запуск тестування тайм-ауту сесії (ліміт 0.5 сек)]")
                with crm_system.create_session(new_client, chosen_interaction, timeout=0.5):
                    print(f">> Процес обробки контакту [Користувач: {crm_system.profile.username}]...")
                    time.sleep(0.7)

                # Демонстрація Завдання 1: Математика бізнесу (Автоматично додамо бонусні 250 грн до обороту)
                new_client + 250.0
                print(f"Система: До обороту клієнта через __add__ автоматично додано бонусні 250 грн.")

                print("\n[Успішно] Клієнта додано. Оберіть пункт 2 в меню для перегляду оновленого Dashboard.")

            except ValueError as e:
                print(f"\nРезультат краш-тесту: {e}")
            except Exception as e:
                print(f"\n[ПОМИЛКА] Виникла непередбачувана ситуація: {e}")

        else:
            print("\n[Увага] Некоректний вибір меню! Будь ласка, введіть цифру від 1 до 3.")

