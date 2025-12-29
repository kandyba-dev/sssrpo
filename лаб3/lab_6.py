from datetime import datetime, date
import uuid

# Базовый класс для всех товаров
class Product:
    def __init__(self, name: str, price: float, manufacturer: str, expiry_date: date):
        # Закрытые поля (инкапсуляция)
        self.__id = str(uuid.uuid4())[:8]  # Генерация короткого уникального ID
        self.__name = name
        self.__price = self._validate_price(price)
        self.__manufacturer = manufacturer
        self.__expiry_date = expiry_date

    # Свойства (properties) для доступа к закрытым полям
    @property
    def id(self):
        return self.__id

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value: str):
        if value.strip():
            self.__name = value
        else:
            raise ValueError("Название не может быть пустым.")

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value: float):
        self.__price = self._validate_price(value)

    @property
    def manufacturer(self):
        return self.__manufacturer

    @manufacturer.setter
    def manufacturer(self, value: str):
        self.__manufacturer = value

    @property
    def expiry_date(self):
        return self.__expiry_date

    @expiry_date.setter
    def expiry_date(self, value: date):
        self.__expiry_date = value

    # Валидация цены
    def _validate_price(self, value: float) -> float:
        if value <= 0:
            raise ValueError("Цена должна быть положительным числом.")
        return value

    # Метод для проверки просроченности
    def is_expired(self) -> bool:
        return date.today() > self.__expiry_date

    # Метод для отображения информации
    def get_info(self) -> str:
        expired_status = " (ПРОСРОЧЕН)" if self.is_expired() else ""
        return (f"[{self.__id}] {self.__name}. "
                f"Цена: {self.__price:.2f} руб. "
                f"Производитель: {self.__manufacturer}. "
                f"Годен до: {self.__expiry_date}.{expired_status}")


# Класс Продукт (наследуется от Товара)
class FoodProduct(Product):
    def __init__(self, name: str, price: float, manufacturer: str,
                 expiry_date: date, weight_volume: float, calories: float):
        # Вызов конструктора родительского класса
        super().__init__(name, price, manufacturer, expiry_date)
        # Закрытые поля класса-наследника
        self.__weight_volume = self._validate_positive(weight_volume, "Вес/объем")
        self.__calories = self._validate_positive(calories, "Калорийность")

    @property
    def weight_volume(self):
        return self.__weight_volume

    @property
    def calories(self):
        return self.__calories

    # Общий метод валидации положительных чисел
    def _validate_positive(self, value: float, field_name: str) -> float:
        if value <= 0:
            raise ValueError(f"{field_name} должен быть положительным числом.")
        return value

    # Переопределение метода получения информации
    def get_info(self) -> str:
        base_info = super().get_info()
        return (f"{base_info} "
                f"Вес/Объем: {self.__weight_volume} г/мл. "
                f"Калорийность: {self.__calories} ккал на 100г/мл.")


# Класс Молочный продукт (наследуется от Продукта)
class DairyProduct(FoodProduct):
    def __init__(self, name: str, price: float, manufacturer: str,
                 expiry_date: date, weight_volume: float, calories: float,
                 dairy_type: str, fat_percentage: float):
        # Вызов конструктора родительского класса
        super().__init__(name, price, manufacturer, expiry_date, weight_volume, calories)
        self.__dairy_type = dairy_type
        self.__fat_percentage = self._validate_percentage(fat_percentage)

    @property
    def dairy_type(self):
        return self.__dairy_type

    @property
    def fat_percentage(self):
        return self.__fat_percentage

    def _validate_percentage(self, value: float) -> float:
        if not (0 <= value <= 100):
            raise ValueError("Процент жирности должен быть от 0 до 100.")
        return value

    # Переопределение метода получения информации
    def get_info(self) -> str:
        base_info = super().get_info()
        # Убираем лишний вывод, чтобы не дублировать, и добавляем специфичные поля
        # Более аккуратный способ - собрать строку заново или модифицировать вывод родителя.
        # Для простоты сделаем так:
        return (f"[{self.id}] {self.name} ({self.__dairy_type}). "
                f"Цена: {self.price:.2f} руб. "
                f"Жирность: {self.__fat_percentage}%. "
                f"Годен до: {self.expiry_date}.")


# Класс Игрушка (наследуется от Товара)
class Toy(Product):
    def __init__(self, name: str, price: float, manufacturer: str,
                 expiry_date: date, age_category: str, material: str):
        # Срок годности для игрушки можно интерпретировать как гарантийный срок
        super().__init__(name, price, manufacturer, expiry_date)
        self.__age_category = age_category
        self.__material = material

    @property
    def age_category(self):
        return self.__age_category

    @property
    def material(self):
        return self.__material

    # Переопределение метода проверки срока годности (для игрушки это не так критично)
    def is_expired(self) -> bool:
        # Можно считать, что игручка "просрочена", если вышел гарантийный срок
        return super().is_expired()

    def get_info(self) -> str:
        base_info = super().get_info()
        return (f"{base_info} "
                f"Возрастная категория: {self.__age_category}. "
                f"Материал: {self.__material}.")


# Класс Покупка (агрегирует Товар)
class Purchase:
    def __init__(self, product: Product, quantity: int, purchase_date: date = None):
        if quantity <= 0:
            raise ValueError("Количество должно быть положительным.")
        self.__product = product
        self.__quantity = quantity
        # Если дата не указана, используется текущая
        self.__purchase_date = purchase_date if purchase_date else date.today()

    @property
    def product(self):
        return self.__product

    @property
    def quantity(self):
        return self.__quantity

    @property
    def purchase_date(self):
        return self.__purchase_date

    # Метод для расчета общей стоимости покупки
    def total_cost(self) -> float:
        return self.__product.price * self.__quantity

    def get_info(self) -> str:
        return (f"Покупка от {self.__purchase_date}: "
                f"{self.__quantity} x {self.__product.name} = {self.total_cost():.2f} руб.")

def create_product_from_input():
    """Функция для интерактивного создания товара."""
    print("\n--- Создание нового товара ---")
    print("Выберите тип товара:")
    print("1. Продукт питания")
    print("2. Молочный продукт")
    print("3. Игрушка")
    product_type = input("Введите номер (1-3): ").strip()

    # Общие данные для всех товаров
    name = input("Название товара: ").strip()
    price = float(input("Цена (руб): "))
    manufacturer = input("Производитель: ").strip()
    year = int(input("Год срока годности (например, 2024): "))
    month = int(input("Месяц срока годности (1-12): "))
    day = int(input("День срока годности (1-31): "))
    expiry_date = date(year, month, day)

    if product_type == "1":
        # Продукт питания
        weight = float(input("Вес/объем (г/мл): "))
        calories = float(input("Калорийность на 100г/мл: "))
        return FoodProduct(name, price, manufacturer, expiry_date, weight, calories)

    elif product_type == "2":
        # Молочный продукт
        weight = float(input("Вес/объем (г/мл): "))
        calories = float(input("Калорийность на 100г/мл: "))
        dairy_type = input("Тип продукта (молоко, йогурт, сыр и т.д.): ").strip()
        fat = float(input("Процент жирности (0-100): "))
        return DairyProduct(name, price, manufacturer, expiry_date, weight, calories, dairy_type, fat)

    elif product_type == "3":
        # Игрушка
        age_cat = input("Возрастная категория (например, '3+', '6-12'): ").strip()
        material = input("Материал: ").strip()
        return Toy(name, price, manufacturer, expiry_date, age_cat, material)
    else:
        print("Неверный тип товара. Будет создан базовый товар.")
        return Product(name, price, manufacturer, expiry_date)


def main():
    """Основная функция программы."""
    print("Добро пожаловать в систему учета товаров магазина!")
    products = []  # Каталог товаров
    purchases = []  # История покупок

    while True:
        print("\n=== МЕНЮ ===")
        print("1. Добавить новый товар в каталог")
        print("2. Показать все товары в каталоге")
        print("3. Создать покупку (добавить товар в корзину)")
        print("4. Показать историю покупок (чек)")
        print("5. Выход")

        choice = input("Выберите действие (1-5): ").strip()

        if choice == "1":
            # Добавление товара
            try:
                new_product = create_product_from_input()
                products.append(new_product)
                print(f"Товар '{new_product.name}' успешно добавлен в каталог!")
            except ValueError as e:
                print(f"Ошибка ввода данных: {e}")
            except Exception as e:
                print(f"Неизвестная ошибка: {e}")

        elif choice == "2":
            # Просмотр каталога
            if not products:
                print("Каталог товаров пуст.")
            else:
                print("\n--- КАТАЛОГ ТОВАРОВ ---")
                for i, product in enumerate(products, 1):
                    print(f"{i}. {product.get_info()}")

        elif choice == "3":
            # Создание покупки
            if not products:
                print("Сначала добавьте товары в каталог.")
                continue

            print("\n--- Доступные товары ---")
            for i, product in enumerate(products, 1):
                print(f"{i}. {product.name} - {product.price:.2f} руб.")

            try:
                prod_index = int(input("Введите номер товара для покупки: ")) - 1
                if 0 <= prod_index < len(products):
                    selected_product = products[prod_index]
                    quantity = int(input(f"Введите количество '{selected_product.name}': "))
                    new_purchase = Purchase(selected_product, quantity)
                    purchases.append(new_purchase)
                    print(f"Покупка добавлена: {new_purchase.get_info()}")
                else:
                    print("Неверный номер товара.")
            except (ValueError, IndexError) as e:
                print(f"Ошибка ввода: {e}")

        elif choice == "4":
            # Просмотр истории покупок и итогов
            if not purchases:
                print("История покупок пуста.")
            else:
                total_sum = 0.0
                print("\n=== ЧЕК ПОКУПОК ===")
                for purchase in purchases:
                    print(purchase.get_info())
                    total_sum += purchase.total_cost()
                print(f"ИТОГО К ОПЛАТЕ: {total_sum:.2f} руб.")

        elif choice == "5":
            print("Выход из программы. До свидания!")
            break

        else:
            print("Неверный выбор. Пожалуйста, введите число от 1 до 5.")


# Точка входа в программу
if __name__ == "__main__":
    main()