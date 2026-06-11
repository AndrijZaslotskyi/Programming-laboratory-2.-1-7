import sys
from crm_core import (
    CRMManager, ManagerProfile, Client, VIPClient, CorporateClient, load_external_config
)


def show_menu(company_name: str):
    print("\n" + "=" * 40)
    print(f" ГОЛОВНЕ МЕНЮ | {company_name}")
    print("=" * 40)
    print("1. Показати всіх клієнтів (Dashboard)")
    print("2. Додати нового клієнта")
    print("3. Зберегти стан системи (Pickle)")
    print("4. Експортувати звіт (CSV)")
    print("0. Вихід із програми")
    print("=" * 40)


def main():
    # Ініціалізація системи при старті
    config = load_external_config("config.json")
    manager_profile = ManagerProfile(username="Andrii_Manager", role="Admin", department="Sales")
    crm_system = CRMManager(manager_profile)
    backup_file = config.get("backup_file_path", "system_backup.pkl")

    if crm_system.load_system_backup(backup_file):
        print("[System] Попередній стан системи успішно відновлено.")
    else:
        print("[System] Запуск із порожньою базою даних.")

    # Головний життєвий цикл консольного інтерфейсу
    while True:
        show_menu(config.get("company_name", "CRM"))

        # Обгортаємо логіку в блок try...except для забезпечення Fault Tolerance
        try:
            choice = input("Оберіть дію: ").strip()

            # Диспетчеризація команд за допомогою match/case
            match choice:
                case "1":
                    crm_system.show_dashboard(config.get("company_name", "CRM"))

                case "2":
                    print("\n--- Створення нового клієнта ---")
                    c_type = input("Тип (1-Базовий, 2-VIP, 3-Корпоративний): ").strip()
                    c_name = input("Ім'я: ").strip()
                    if not c_name:
                        raise ValueError("Ім'я не може бути порожньою строкою!")

                    c_phone = input("Телефон (формат +380...): ").strip()
                    c_email = input("Email: ").strip()
                    c_revenue = float(input("Оборот (число, грн): ") or 0.0)

                    match c_type:
                        case "1":
                            new_client = Client(c_name, c_phone, c_email, c_revenue)
                        case "2":
                            c_discount = float(input("Знижка (число, %): ") or 0.0)
                            new_client = VIPClient(c_name, c_phone, c_email, c_discount, c_revenue)
                        case "3":
                            c_company = input("Назва компанії: ").strip()
                            new_client = CorporateClient(c_name, c_phone, c_email, c_company, c_revenue)
                        case _:
                            raise ValueError("Невідомий тип клієнта! Додавання скасовано.")

                    crm_system.add_client(new_client)

                case "3":
                    crm_system.save_system_backup(backup_file)

                case "4":
                    csv_path = config.get("csv_export_path", "crm_report.csv")
                    crm_system.export_to_csv(csv_path)

                case "0":
                    print("\nЗавершення роботи. Виконується фінальне збереження...")
                    crm_system.save_system_backup(backup_file)
                    print("Дякуємо за використання системи. Бувай!")
                    sys.exit(0)

                case _:
                    # Гілка за замовчуванням для невідомих команд
                    print("[Увага] Невідома команда! Будь ласка, оберіть пункт від 0 до 4.")

        except ValueError as e:
            # Перехоплення помилок конвертації типів (наприклад, літери замість float) або валідації
            print(f"\n[Помилка введення даних]: {e}")
            print("Система не впала! Повертаємось до головного меню...")
        except Exception as e:
            # Перехоплення будь-яких інших критичних збоїв
            print(f"\n[Критична помилка інтерфейсу]: {e}")
            print("Спробуйте виконати дію знову.")


if __name__ == "__main__":
    main()

