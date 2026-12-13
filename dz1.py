"""Стартовый код ДЗ1. Заполняйте TODO, сохраняя публичные интерфейсы.
Подсказка: сначала реализуйте Money и Equipment, затем наследников и сервис.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import wraps
from typing import Any, Callable, TypeVar


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "EUR"

    def __post_init__(self) -> None:
        # TODO: проверить тип amount и код валюты.
        if not isinstance(self.currency, str):
            raise ValueError("Валюта должна быть строкой")
        if type(self.amount) != Decimal:
            raise ValueError("Некорректный тип у переменной amount")
        if (
            len(self.currency) != 3
            or not self.currency.isalpha()
            or not self.currency.isupper()
        ):
            raise ValueError("Некорректный код валюты")

    def __add__(self, other: object) -> Money:
        # TODO: сложить две суммы одной валюты; для неподдерживаемого типа вернуть NotImplemented.
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Нельзя складывать деньги в разных валютах")
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, multiplier: object) -> Money:
        # TODO: умножить на целое неотрицательное число дней.
        if type(multiplier) != int:
            return NotImplemented
        if multiplier < 0:
            raise ValueError("Умножение на некорректное число")
        return Money(self.amount * multiplier, self.currency)

    __rmul__ = __mul__

    def __str__(self) -> str:
        # TODO: вернуть, например, "25.00 EUR".
        return f"{self.amount:.2f} {self.currency}"


EQUIPMENT_TYPES: dict[str, type[Equipment]] = {}


class Equipment(ABC):
    def __init__(self, *, equipment_id: str, name: str, daily_rate: Money) -> None:
        # TODO: проверить поля, сохранить их в приватные атрибуты и установить доступность.
        if not isinstance(equipment_id, str) or not equipment_id.strip():
            raise ValueError("equipment_id должен быть непустой строкой")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name должен быть непустой строкой")
        if not isinstance(daily_rate, Money):
            raise ValueError("daily_rate должен иметь тип Money")
        if daily_rate.amount <= 0:
            raise ValueError("daily_rate должен быть положительным")

        self._equipment_id = equipment_id.strip()
        self._name = name.strip()
        self._daily_rate = daily_rate

        self._is_available = True

    @property
    def equipment_id(self) -> str:
        return self._equipment_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def daily_rate(self) -> Money:
        return self._daily_rate

    @property
    def is_available(self) -> bool:
        return self._is_available

    @abstractmethod
    def specifications(self) -> str:
        """Возвращает тех. характеристики оборудования"""
        pass

    def details(self) -> str:
        # TODO: общее описание; метод может быть расширен миксинами через super().
        return (
            f"ID: {self.equipment_id}, "
            f"Название: {self.name}, "
            f"Цена за день: {self.daily_rate}, "
            f"Характеристики: {self.specifications()}\n"
        )

    def mark_rented(self) -> None:
        if not self.is_available:
            raise ValueError("Оборудование уже выдано")
        self._is_available = False

    def mark_returned(self) -> None:
        if self.is_available:
            raise ValueError("Оборужование и так свободно")
        self._is_available = True


class WarrantyMixin:
    def __init__(self, *, warranty_months: int, **kwargs: Any) -> None:
        # TODO: сохранить гарантию и передать оставшиеся аргументы через super().
        if warranty_months < 0:
            raise ValueError("Число гарантийных месяцев должно быть положительным")
        super().__init__(**kwargs)
        self.warranty_months = warranty_months

    def details(self) -> str:
        # TODO: расширить результат super().details().
        res = super().details()
        return res + f"Месяцев гарантии: {self.warranty_months}\n"


class InventoryTagMixin:
    def __init__(self, *, inventory_tag: str, **kwargs: Any) -> None:
        # TODO: сохранить инвентарный номер и передать оставшиеся аргументы через super().
        if inventory_tag.strip() == "":
            raise ValueError("Инвентарный номер не должен быть пустой строкой")
        self.inventory_tag = inventory_tag
        super().__init__(**kwargs)

    def details(self) -> str:
        # TODO: расширить результат super().details().
        res = super().details()
        return res + f"Инвентарный номер: {self.inventory_tag}\n"


E = TypeVar("E", bound=type[Equipment])


def register_equipment(kind: str) -> Callable[[E], E]:
    # TODO: реализовать декоратор класса, который сохраняет класс в EQUIPMENT_TYPES.
    def wrapper(cls: E) -> E:
        if kind in EQUIPMENT_TYPES:
            raise ValueError("Оборудование уже зарегистрировано")
        EQUIPMENT_TYPES[kind] = cls
        return cls

    return wrapper


@register_equipment("camera")
class Camera(WarrantyMixin, InventoryTagMixin, Equipment):
    def __init__(self, *, sensor: str, **kwargs: Any) -> None:
        # TODO: сохранить sensor и вызвать super().__init__(**kwargs).
        if sensor.strip() == "":
            raise ValueError("sensor не должен быть пустой строкой")
        self.sensor = sensor
        super().__init__(**kwargs)

    def specifications(self) -> str:
        return f"У камеры есть {self.sensor}"


@register_equipment("laptop")
class Laptop(InventoryTagMixin, Equipment):
    def __init__(self, *, model: str, **kwargs: Any) -> None:
        if model.strip() == "":
            raise ValueError("model не должен быть пустой строкой")
        self.model = model
        super().__init__(**kwargs)

    def specifications(self) -> str:
        return f"Модель ноутбука: {self.model}"


def create_equipment(kind: str, **kwargs: Any) -> Equipment:
    # TODO: найти класс в реестре и создать экземпляр; неизвестный kind -> ValueError.
    if kind not in EQUIPMENT_TYPES:
        raise ValueError("Такого оборудования нет")
    cls = EQUIPMENT_TYPES[kind]
    cls_obj = cls(**kwargs)
    return cls_obj


F = TypeVar("F", bound=Callable[..., Any])


def log_operation(func: F) -> F:
    # TODO: написать декоратор метода; используй @wraps(func), записывай имя операции
    # в self._operation_log и возвращай результат исходной функции.
    @wraps(func)
    def wrapper(self, *args: Any, **kwargs: Any) -> Any:
        self._operation_log.append(func.__name__)
        return func(self, *args, **kwargs)

    return wrapper


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    email: str

    def __post_init__(self) -> None:
        # TODO: обязательные поля не должны быть пустыми.
        if (
            not isinstance(self.customer_id, str)
            or not isinstance(self.name, str)
            or not isinstance(self.email, str)
        ):
            raise ValueError("Не соответствует типу строк")

        object.__setattr__(self, "customer_id", self.customer_id.strip())
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(self, "email", self.email.strip())
        
        if (
            not self.customer_id.strip()
            or not self.name.strip()
            or not self.email.strip()
        ):
            raise ValueError("Строки не должны быть пустыми!")
        pass


class Rental:
    def __init__(
        self,
        rental_id: str,
        customer: Customer,
        equipment: Equipment,
        start_date: date,
        planned_return_date: date,
    ) -> None:
        # TODO: проверить даты; сохранить данные и состояние возврата.
        if not isinstance(start_date, date) or not isinstance(
            planned_return_date, date
        ):
            raise ValueError("Даты не соответствуют своему типу")
        if not isinstance(customer, Customer) or not isinstance(equipment, Equipment):
            raise ValueError("Объект не относится к своему классу")
        if planned_return_date < start_date:
            raise ValueError(
                "Плановая или фактическая дата не может быть раньше даты начала"
            )
        if rental_id.strip() == "":
            raise ValueError("Строка не должна быть пустой")

        self._rental_id = rental_id
        self._customer = customer
        self._equipment = equipment
        self._start_date = start_date
        self._planned_return_date = planned_return_date

        self._is_closed = False
        self._returned_on: date | None = None

    @property
    def returned_on(self) -> date | None:
        return self._returned_on

    @property
    def rental_id(self) -> str:
        return self._rental_id

    @property
    def customer(self) -> Customer:
        return self._customer

    @property
    def equipment(self) -> Equipment:
        return self._equipment

    @property
    def is_closed(self) -> bool:
        return self._is_closed

    @property
    def rental_days(self) -> int:
        end_date = self._returned_on or self._planned_return_date
        return max(1, (end_date - self._start_date).days)

    @property
    def total_cost(self) -> Money:
        return self.equipment.daily_rate * self.rental_days

    def close(self, returned_on: date) -> None:
        if self._is_closed:
            raise ValueError("Прокат уже закрыт")
        if returned_on < self._start_date:
            raise ValueError("Дата возврата раньше даты начала")
        self._is_closed = True
        self._returned_on = returned_on


class RentalService:
    def __init__(self) -> None:
        # TODO: создать словари клиентов, оборудования, прокатов и журнал операций.
        self.clients_dict: dict[str, Customer] = {}
        self.equipment_dict: dict[str, Equipment] = {}
        self.rental_dict: dict[str, Rental] = {}
        self._operation_log: list[str] = []

    @property
    def operation_log(self) -> tuple[str, ...]:
        return tuple(self._operation_log)

    def register_customer(self, customer: Customer) -> None:
        if customer.customer_id in self.clients_dict:
            raise ValueError("Клиент уже зарегистрирован")
        self.clients_dict[customer.customer_id] = customer

    def add_equipment(self, equipment: Equipment) -> None:
        if equipment.equipment_id in self.equipment_dict:
            raise ValueError("Оборудование уже зарегистрировано")
        self.equipment_dict[equipment.equipment_id] = equipment

    @log_operation
    def create_rental(
        self,
        rental_id: str,
        customer_id: str,
        equipment_id: str,
        start_date: date,
        planned_return_date: date,
    ) -> Rental:
        if rental_id in self.rental_dict:
            raise ValueError("Прокат уже зарегистрирован")
        if customer_id not in self.clients_dict:
            raise ValueError("Клиент не зарегистрирован")
        if equipment_id not in self.equipment_dict:
            raise ValueError("Оборудование не зарегистрировано")
        if not self.equipment_dict[equipment_id].is_available:
            raise ValueError("Оборудование недоступно")

        rental_obj = Rental(
            rental_id,
            self.clients_dict[customer_id],
            self.equipment_dict[equipment_id],
            start_date,
            planned_return_date,
        )
        self.rental_dict[rental_id] = rental_obj
        self.equipment_dict[equipment_id].mark_rented()
        return rental_obj

    @log_operation
    def return_rental(self, rental_id: str, returned_on: date) -> Rental:
        rental = self.get_rental(rental_id)
        rental.close(returned_on)
        rental.equipment.mark_returned()
        return rental

    def get_rental(self, rental_id: str) -> Rental:
        return self.rental_dict[rental_id]

    def customer_rentals(self, customer_id: str) -> tuple[Rental, ...]:
        rentals = []
        for i in self.rental_dict:
            if self.rental_dict[i].customer.customer_id == customer_id:
                rentals.append(self.rental_dict[i])
        return tuple(rentals)


if __name__ == "__main__":
    service = RentalService()
    customer = Customer("C-001", "Alex Smith", "alex@example.org")
    camera = create_equipment(
        "camera",
        equipment_id="EQ-001",
        name="Mirrorless camera",
        daily_rate=Money(Decimal("25.00")),
        sensor="APS-C",
        warranty_months=24,
        inventory_tag="INV-001",
    )
    service.register_customer(customer)
    service.add_equipment(camera)
    rental = service.create_rental(
        "R-001", "C-001", "EQ-001", date(2026, 11, 20), date(2026, 11, 23)
    )
    print(camera.details(), rental.total_cost)
    print(Camera.__mro__)
