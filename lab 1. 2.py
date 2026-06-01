class SmartBulb:

    def __init__(self, wattage: float, hours_per_day: float):
        self.wattage = wattage
        self.hours_per_day = hours_per_day

    @property
    def wattage(self) -> float:
        return self.__wattage

    @wattage.setter
    def wattage(self, value: float):
        if value <= 0:
            raise ValueError("Потужність повинна бути більшою за нуль!")
        self.__wattage = value

    @property
    def hours_per_day(self) -> float:
        return self.__hours_per_day

    @hours_per_day.setter
    def hours_per_day(self, value: float):
        if value <= 0:
            raise ValueError("Кількість годин роботи повинна бути більшою за нуль!")
        if value > 24:
            raise ValueError("Кількість годин роботи не може перевищувати 24 години на добу!")
        self.__hours_per_day = value

    def calculate_monthly_consumption(self) -> float:
        return (self.__wattage * self.__hours_per_day * 30) / 1000

    def __str__(self) -> str:
        return f"SmartBulb(потужність={self.wattage} Вт, години/добу={self.hours_per_day})"


if __name__ == "__main__":
    print("--- Програма розрахунку енергоспоживання лампи ---")

    try:
        user_wattage = float(input("Введіть потужність лампи (у Ватах): "))
        user_hours = float(input("Введіть години роботи на добу: "))

        bulb = SmartBulb(user_wattage, user_hours)

        print(f"Об'єкт створено: {bulb}")
        print(f"Енергоспоживання за місяць: {bulb.calculate_monthly_consumption():.2f} кВт-год")

        print("\nСпроба змінити години роботи на 25...")
        bulb.hours_per_day = 25

    except ValueError as e:
        print(f"Помилка: {e}")
    except Exception as e:
        print(f"Виникла непередбачувана помилка: {e}")
