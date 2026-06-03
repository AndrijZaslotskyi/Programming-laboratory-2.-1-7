import json
import pickle
import csv
import os
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

class InteractionType(Enum):
    CALL = "Телефонний дзвінок"
    EMAIL = "Електронний лист"
    MEETING = "Особиста зустріч"

@dataclass
class ManagerProfile:
    username: str
    role: str
    department: str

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

    def get_detailed_info(self) -> str:
        return f"Клієнт: {self.name} | Тел: {self.phone} | Оборот: {self.revenue} грн | Email: {self.email}"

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

class CRMManager:
    def __init__(self, manager_profile: ManagerProfile):
        self.profile = manager_profile
        self._clients_list = []

    def add_client(self, client_obj: Client):
        self._clients_list.append(client_obj)
        print(f"[Успіх] Додано об'єкт типу {type(client_obj).__name__}")

    def __iter__(self):
        sorted_clients = sorted(self._clients_list, key=lambda c: c.revenue)
        return iter(sorted_clients)

    def show_dashboard(self, company_name: str = "Наша компанія"):
        print(f"\n--- CRM DASHBOARD | {company_name.upper()} ---")
        if not self._clients_list:
            print("[База даних порожня]")
            return
        for client in self:
            print(client.get_detailed_info())

    def save_system_backup(self, filename: str = "system_backup.pkl"):
        with open(filename, "wb") as f:
            pickle.dump(self._clients_list, f)
        print(f"[Автозбереження] Стан системи збережено ({len(self._clients_list)} об'єктів).")

    def load_system_backup(self, filename: str = "system_backup.pkl") -> bool:
        if os.path.exists(filename):
            with open(filename, "rb") as f:
                self._clients_list = pickle.load(f)
            return True
        return False

    def export_to_csv(self, filename: str = "crm_report.csv"):
        if not self._clients_list:
            print("[Попередження] Немає даних для експорту.")
            return
        with open(filename, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Тип клієнта", "Ім'я", "Телефон", "Email", "Оборот (грн)", "Специфічні атрибути"])
            for client in self._clients_list:
                client_type = type(client).__name__
                extra_info = f"Знижка {client.discount}%" if isinstance(client, VIPClient) else (f"Компанія: {client.company_name}" if isinstance(client, CorporateClient) else "-")
                writer.writerow([client_type, client.name, client.phone, client.email, client.revenue, extra_info])
        print(f"[Експорт] Дані успішно збережено у файл '{filename}'.")

def load_external_config(filename: str = "config.json") -> dict:
    default_config = {"company_name": "Andrii Tech CRM", "csv_export_path": "crm_report.csv", "backup_file_path": "system_backup.pkl"}
    if not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(default_config, f, indent=4, ensure_ascii=False)
        return default_config
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

