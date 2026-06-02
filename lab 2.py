from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import time


class InteractionType(Enum):
    CALL = "Телефонний дзвінок"
    EMAIL = "Електронний лист"
    MEETING = "Особиста зустріч"


@dataclass
class ManagerProfile:
    username: str
    role: str
    department: str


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


class Client:
    def __init__(self, name: str, phone: str, email: str):
        self.name = name
        self.phone = phone
        self.email = email

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        # Валідація номера телефону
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
        # Валідація email
        cleaned = value.strip()
        if "@" not in cleaned:
            raise ValueError("Email повинен містити символ '@'!")
        parts = cleaned.split("@")
        if len(parts) < 2 or "." not in parts[-1]:
            raise ValueError("Email повинен містити крапку в доменній частині!")
        if len(cleaned) < 5:
            raise ValueError("Довжина email має бути не менше 5 символів!")
        self._email = cleaned


class VIPClient(Client):
    def __init__(self, name: str, phone: str, email: str, discount: float):
        super().__init__(name, phone, email)
        if not (0 <= discount <= 100):
            raise ValueError("Знижка має бути в межах від 0 до 100%!")
        self.discount = discount


class CorporateClient(Client):
    def __init__(self, name: str, phone: str, email: str, company_name: str):
        super().__init__(name, phone, email)
        if len(company_name.strip()) < 2:
            raise ValueError("Назва компанії має містити хоча б 2 символи!")
        self.company_name = company_name


class CRMManager:
    def __init__(self, manager_profile: ManagerProfile):
        self.profile = manager_profile
        self._clients_list = []

    def add_client(self, client_obj: Client):
        self._clients_list.append(client_obj)
        print(f"[CRM] Клієнта '{client_obj.name}' додано менеджером {self.profile.username}.")

    def create_session(self, client_obj: Client, interaction_type: InteractionType) -> InteractionSession:
        return InteractionSession(client_obj.name, interaction_type)


if __name__ == "__main__":
    print("--- CRM CLI: Система управління клієнтами ---")

    # Створюємо менеджера
    manager = ManagerProfile(username="Andrii_Sales", role="Manager", department="Sales")
    crm_system = CRMManager(manager)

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

        # Фіксація сесії взаємодії
        with crm_system.create_session(new_client, InteractionType.CALL):
            print(">> Розмова з клієнтом триває...")
            time.sleep(1)

        # Вивід
        print("\n[УСПІХ] Клієнта успішно створено:")
        print(f"ID об'єкта в пам'яті: {id(new_client)}")
        print(f"Тип: {type(new_client).__name__}")

        # Інспекція стану об'єкта
        print("\n--- Інспекція внутрішнього стану (vars) ---")
        print(vars(new_client))

    except ValueError as e:
        # Перехоплення помилок валідації
        print(f"\n[ПОМИЛКА ВАЛІДАЦІЇ] {e}")
    except Exception as e:
        # Перехоплення інших помилок
        print(f"\n[ПОМИЛКА] Виникла непередбачувана ситуація: {e}")

