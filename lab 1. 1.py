class SimpleInterest:

    def __init__(self, principal: float, rate: float):
        self.principal = principal
        self.rate = rate

    @property
    def principal(self) -> float:
        return self.__principal

    @principal.setter
    def principal(self, value: float):
        if value <= 0:
            raise ValueError("Початкова сума повинна бути більшою за нуль!")
        self.__principal = value

    @property
    def rate(self) -> float:
        return self.__rate

    @rate.setter
    def rate(self, value: float):
        if value <= 0:
            raise ValueError("Річна ставка повинна бути більшою за нуль!")
        self.__rate = value

    def calculate_interest(self) -> float:
        return self.__principal * (self.__rate / 100)

    def __str__(self) -> str:
        return f"SimpleInterest(початкова сума={self.principal}, річна ставка={self.rate}%)"


if __name__ == "__main__":
    print("--- Програма розрахунку відсотків по депозиту ---")
    try:
        user_principal = float(input("Введіть початкову суму: "))
        user_rate = float(input("Введіть річну ставку у %: "))

        deposit = SimpleInterest(user_principal, user_rate)
        print(f"Об'єкт створено: {deposit}")

        print(f"Прибуток за один рік: {deposit.calculate_interest():.2f}")
        print("\nСпроба змінити ставку на некоректне значення (-5)...")
        deposit.rate = -5

    except ValueError as e:
        print(f"Помилка: {e}")
    except Exception as e:
        print(f"Виникла непередбачувана помилка: {e}")