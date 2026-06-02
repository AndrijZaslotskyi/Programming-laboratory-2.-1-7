from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import time


# 1. ПЕРЕЛІЧУВАНИЙ ТИП (Enum)
# Забезпечує сувору типізацію статусів, унеможливлюючи помилки в тексті.
class InteractionType(Enum):
    CALL = "Телефонний дзвінок"
    EMAIL = "Електронний лист"
    MEETING = "Особиста зустріч"


# 2. СТРУКТУРА ДАНИХ (ManagerProfile)
# Використовує dataclass для простого зберігання даних автора завдання.
@dataclass
class ManagerProfile:
    username: str
    role: str
    department: str


# СПЕЦИФІКА: КОНТЕКСТНИЙ МЕНЕДЖЕР
# Автоматично фіксує час початку і кінця розмови з клієнтом.
class InteractionSession:
    def __init__(self, client_name: str, interaction_type: InteractionType):
        self.client_name = client_name
        self.interaction_type = interaction_type
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        print(f"\n[СЕСІЯ ВІДКРИТА] Початок взаємодії з '{self.client_name}' ({self.interaction_type.value})")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()
        print(f"[СЕСІЯ ЗАКРИТА] Завершено. Тривалість: {duration:.2f} сек.")
        return False


# 3. БАЗОВИЙ КЛАС (Client)
# Містить спільні атрибути та реалізує інкапсуляцію через захищені атрибути.
class Client:
    def __init__(self, name: str, phone: str, email: str):
        self.name = name
        self.phone = phone  # Виклик сетера для валідації
        self.email = email  # Виклик сетера для валідації

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        # АРХІТЕКТУРНИЙ КРАШ-ТЕСТ: Валідація логічних меж пріоритету/даних телефону.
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
        # АРХІТЕКТУРНИЙ КРАШ-ТЕСТ: Валідація логічних меж email.
        cleaned = value.strip()
        if "@" not in cleaned:
            raise ValueError("Email повинен містити символ '@'!")
        parts = cleaned.split("@")
        if len(parts) < 2 or "." not in parts[-1]:
            raise ValueError("Email повинен містити крапку в доменній частині!")
        if len(cleaned) < 5:
            raise ValueError("Довжина email має бути не менше 5 символів!")
        self._email = cleaned

    # Метод для поліморфного перевизначення
    def get_detailed_info(self) -> str:
        return f"Клієнт: {self.name} | Тел: {self.phone} | Email: {self.email}"


# 4. НАСЛІДУВАННЯ ТА ПОЛІМОРФІЗМ
# Класи-нащадки реалізують відношення "Є" (IS-A).
class VIPClient(Client):
    def __init__(self, name: str, phone: str, email: str, discount: float):
        # Використання super().__init__ для розширення базового класу.
        super().__init__(name, phone, email)
        if not (0 <= discount <= 100):
            raise ValueError("Знижка має бути в межах від 0 до 100%!")
        self.discount = discount

    # ПОЛІМОРФІЗМ: Специфічна логіка виводу для VIP клієнтів.
    def get_detailed_info(self) -> str:
        base_info = super().get_detailed_info()
        return f"[VIP] {base_info} | Знижка: {self.discount}%"


class CorporateClient(Client):
    def __init__(self, name: str, phone: str, email: str, company_name: str):
        # Використання super().__init__ для розширення базового класу.
        super().__init__(name, phone, email)
        if len(company_name.strip()) < 2:
            raise ValueError("Назва компанії має містити хоча б 2 символи!")
        self.company_name = company_name

    # ПОЛІМОРФІЗМ: Специфічна логіка виводу для нових функцій (Корпоративних).
    def get_detailed_info(self) -> str:
        base_info = super().get_detailed_info()
        return f"[CORPORATE] {base_info} | Компанія: {self.company_name}"


# 5. КЛАС-МЕНЕДЖЕР (Композиція)
# Реалізує відношення "МАЄ" (HAS-A): менеджер володіє списком завдань/клієнтів.
class CRMManager:
    def __init__(self, manager_profile: ManagerProfile):
        self.profile = manager_profile
        # Контейнер для зберігання об'єктів базового класу.
        self._clients_list = []

    def add_client(self, client_obj: Client):
        self._clients_list.append(client_obj)
        print(f"Система: Додано об'єкт типу {type(client_obj).__name__}")

    def show_dashboard(self):
        print("\n--- CRM DASHBOARD ---")
        for client in self._clients_list:
            # Демонстрація поліморфізму: викликається метод відповідного нащадка.
            print(client.get_detailed_info())

    def create_session(self, client_obj: Client, interaction_type: InteractionType) -> InteractionSession:
        return InteractionSession(client_obj.name, interaction_type)


# 6. БЛОК ДЕМОНСТРАЦІЇ
if __name__ == "__main__":
    import time  # Переконайтеся, що модуль time імпортовано

    print("--- CRM CLI: Система управління клієнтами ---")

    # Створюємо менеджера та систему ОДИН раз ПОЗА циклом, щоб база даних не очищувалася
    manager = ManagerProfile(username="Andrii_Sales", role="Manager", department="Sales")
    crm_system = CRMManager(manager)

    while True:
        print("\n================ ГОЛОВНЕ МЕНЮ CRM ================")
        print("1. Додати нового клієнта та зафіксувати сесію")
        print("2. Переглянути список усіх введених клієнтів (Dashboard)")
        print("3. Вийти з програми")
        print("==================================================")

        choice = input("Оберіть дію (1-3): ").strip()

        if choice == "3":
            print("\nРоботу програми завершено. Дані збережено в межах сесії. Гарного дня!")
            break

        elif choice == "2":
            # Нова функція: перегляд уже накопиченої бази даних
            print("\n--- АКТУАЛЬНИЙ СПИСОК УСІХ КЛІЄНТІВ У БАЗІ ДАНИХ ---")
            crm_system.show_dashboard()

        elif choice == "1":
            # Повністю збережена ваша початкова логіка додавання та перевірок
            try:
                print(f"\nПоточний користувач: {crm_system.profile.username}")

                # Введення даних користувачем
                client_type = input("Оберіть тип (1 - Базовий, 2 - VIP, 3 - Корпоративний): ").strip()
                c_name = input("Введіть ім'я клієнта: ")
                c_phone = input("Введіть телефон: ")
                c_email = input("Введіть email: ")

                # Створення об'єкта
                if client_type == "1":
                    new_client = Client(name=c_name, phone=c_phone, email=c_email)
                elif client_type == "2":
                    c_discount = float(input("Введіть знижку (%): "))
                    new_client = VIPClient(name=c_name, phone=c_phone, email=c_email, discount=c_discount)
                elif client_type == "3":
                    c_company = input("Введіть назву компанії: ")
                    new_client = CorporateClient(name=c_name, phone=c_phone, email=c_email, company_name=c_company)
                else:
                    raise ValueError("Некоректний тип клієнта!")

                crm_system.add_client(new_client)

                # Фіксація сесії взаємодії (Контекст-менеджер)
                with crm_system.create_session(new_client, InteractionType.CALL):
                    print(">> Розмова з клієнтом триває...")
                    time.sleep(1)

                # Демонстрація поліморфізму для щойно доданого клієнта
                crm_system.show_dashboard()

            except ValueError as e:
                # Результат краш-тесту (Перехоплення помилок логічних меж валідації)
                print(f"Результат краш-тесту: {e}")
            except Exception as e:
                # Перехоплення інших помилок
                print(f"\n[ПОМИЛКА] Виникла непередбачувана ситуація: {e}")

        else:
            print("\n[Увага] Некоректний вибір меню! Будь ласка, введіть цифру від 1 до 3.")

