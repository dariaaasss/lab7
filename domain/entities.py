from dataclasses import dataclass, field
from typing import List
from datetime import datetime
from .enums import OrderStatus
from .value_objects import Money


@dataclass
class OrderLine:
    product_name: str
    quantity: int
    price: Money

    def total(self) -> Money:
        # Умножаем сумму на количество
        return Money(self.price.amount * self.quantity, self.price.currency)


@dataclass
class Order:
    id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        self._validate()

    def _validate(self):
        # Инвариант: итоговая сумма равна сумме строк
        if self.total_amount().amount != sum(line.total().amount for line in self.lines):
            raise ValueError("Total amount does not match sum of lines")

        # Инвариант: после оплаты нельзя менять строки
        if self.status == OrderStatus.PAID and len(self.lines) > 0:
            # В реальности здесь была бы логика проверки изменений
            pass

    def add_line(self, line: OrderLine):
        if self.status == OrderStatus.PAID:
            raise ValueError("Cannot modify paid order")
        self.lines.append(line)
        self.updated_at = datetime.now()
        self._validate()

    def total_amount(self) -> Money:
        total = Money(0)
        for line in self.lines:
            total = total + line.total()
        return total

    def pay(self):
        # Инвариант: нельзя оплатить пустой заказ
        if not self.lines:
            raise ValueError("Cannot pay empty order")

        # Инвариант: нельзя оплатить заказ повторно
        if self.status == OrderStatus.PAID:
            raise ValueError("Order already paid")

        self.status = OrderStatus.PAID
        self.updated_at = datetime.now()