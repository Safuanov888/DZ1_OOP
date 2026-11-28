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
        if type(self.amount) != Decimal:
            raise ValueError('Некорректный тип у переменной amount')
        if len(self.currency) != 3 or not self.currency.isalpha() or not self.currency.isupper():
            raise ValueError("Некорректный код валюты")

    def __add__(self, other: object) -> Money:
        # TODO: сложить две суммы одной валюты; для неподдерживаемого типа вернуть NotImplemented.
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError('Нельзя складывать деньги в разных валютах')
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, multiplier: object) -> Money:
        # TODO: умножить на целое неотрицательное число дней.
        if type(multiplier) != int:
            return NotImplemented
        if multiplier < 0:
            raise ValueError('Умножение на некорректное число')
        return Money(self.amount * multiplier, self.currency)

    __rmul__ = __mul__

    def __str__(self) -> str:
        # TODO: вернуть, например, "25.00 EUR".
        return f'{self.amount:.2f} {self.currency}'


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
        
        self._equipment_id = equipment_id
        self._name = name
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
        return f'Название оборудования: {self.name}'

    def mark_rented(self) -> None:
        if not self._is_available:
            raise ValueError('Оборудование уже выдано')
        self._is_available = False

    def mark_returned(self) -> None:
        self._is_available = True


class WarrantyMixin:
    def __init__(self, *, warranty_months: int, **kwargs: Any) -> None:
        # TODO: сохранить гарантию и передать оставшиеся аргументы через super().
        raise NotImplementedError

    def details(self) -> str:
        # TODO: расширить результат super().details().
        raise NotImplementedError


class InventoryTagMixin:
    def __init__(self, *, inventory_tag: str, **kwargs: Any) -> None:
        # TODO: сохранить инвентарный номер и передать оставшиеся аргументы через super().
        raise NotImplementedError

    def details(self) -> str:
        # TODO: расширить результат super().details().
        raise NotImplementedError


E = TypeVar("E", bound=type[Equipment])


def register_equipment(kind: str) -> Callable[[E], E]:
    # TODO: реализовать декоратор класса, который сохраняет класс в EQUIPMENT_TYPES.
    raise NotImplementedError


@register_equipment("camera")
class Camera(WarrantyMixin, InventoryTagMixin, Equipment):
    def __init__(self, *, sensor: str, **kwargs: Any) -> None:
        # TODO: сохранить sensor и вызвать super().__init__(**kwargs).
        raise NotImplementedError

    def specifications(self) -> str:
        raise NotImplementedError


@register_equipment("laptop")
class Laptop(InventoryTagMixin, Equipment):
    def __init__(self, *, model: str, **kwargs: Any) -> None:
        raise NotImplementedError

    def specifications(self) -> str:
        raise NotImplementedError


def create_equipment(kind: str, **kwargs: Any) -> Equipment:
    # TODO: найти класс в реестре и создать экземпляр; неизвестный kind -> ValueError.
    raise NotImplementedError


F = TypeVar("F", bound=Callable[..., Any])


def log_operation(func: F) -> F:
    # TODO: написать декоратор метода; используй @wraps(func), записывай имя операции
    # в self._operation_log и возвращай результат исходной функции.
    raise NotImplementedError


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    email: str

    def __post_init__(self) -> None:
        # TODO: обязательные поля не должны быть пустыми.
        pass


class Rental:
    def __init__(self, rental_id: str, customer: Customer, equipment: Equipment,
                 start_date: date, planned_return_date: date) -> None:
        # TODO: проверить даты; сохранить данные и состояние возврата.
        raise NotImplementedError

    @property
    def rental_id(self) -> str:
        raise NotImplementedError

    @property
    def customer(self) -> Customer:
        raise NotImplementedError

    @property
    def equipment(self) -> Equipment:
        raise NotImplementedError

    @property
    def is_closed(self) -> bool:
        raise NotImplementedError

    @property
    def rental_days(self) -> int:
        raise NotImplementedError

    @property
    def total_cost(self) -> Money:
        raise NotImplementedError

    def close(self, returned_on: date) -> None:
        raise NotImplementedError


class RentalService:
    def __init__(self) -> None:
        # TODO: создать словари клиентов, оборудования, прокатов и журнал операций.
        raise NotImplementedError

    @property
    def operation_log(self) -> tuple[str, ...]:
        raise NotImplementedError

    def register_customer(self, customer: Customer) -> None:
        raise NotImplementedError

    def add_equipment(self, equipment: Equipment) -> None:
        raise NotImplementedError

    @log_operation
    def create_rental(self, rental_id: str, customer_id: str, equipment_id: str,
                      start_date: date, planned_return_date: date) -> Rental:
        raise NotImplementedError

    @log_operation
    def return_rental(self, rental_id: str, returned_on: date) -> Rental:
        raise NotImplementedError

    def get_rental(self, rental_id: str) -> Rental:
        raise NotImplementedError

    def customer_rentals(self, customer_id: str) -> tuple[Rental, ...]:
        raise NotImplementedError


if __name__ == "__main__":
    service = RentalService()
    customer = Customer("C-001", "Alex Smith", "alex@example.org")
    camera = create_equipment(
        "camera", equipment_id="EQ-001", name="Mirrorless camera",
        daily_rate=Money(Decimal("25.00")), sensor="APS-C",
        warranty_months=24, inventory_tag="INV-001",
    )
    service.register_customer(customer)
    service.add_equipment(camera)
    rental = service.create_rental(
        "R-001", "C-001", "EQ-001", date(2026, 11, 20), date(2026, 11, 23)
    )
    print(camera.details(), rental.total_cost)
