import pytest
from domain.entities import Order, OrderLine
from domain.value_objects import Money
from domain.enums import OrderStatus


def test_create_order_with_lines():
    order = Order(
        id="1",
        customer_id="customer1",
        lines=[
            OrderLine("Book", 2, Money(500)),
            OrderLine("Pen", 3, Money(50))
        ]
    )

    assert order.total_amount().amount == 1150  # 2*500 + 3*50
    assert order.status == OrderStatus.PENDING


def test_cannot_pay_empty_order():
    order = Order(id="2", customer_id="customer1")

    with pytest.raises(ValueError, match="Cannot pay empty order"):
        order.pay()


def test_cannot_pay_paid_order():
    order = Order(
        id="3",
        customer_id="customer1",
        lines=[OrderLine("Item", 1, Money(100))]
    )

    order.pay()  # Первая оплата - OK

    with pytest.raises(ValueError, match="Order already paid"):
        order.pay()  # Вторая оплата - ошибка


def test_cannot_modify_paid_order():
    order = Order(
        id="4",
        customer_id="customer1",
        lines=[OrderLine("Item", 1, Money(100))]
    )

    order.pay()

    with pytest.raises(ValueError, match="Cannot modify paid order"):
        order.add_line(OrderLine("New Item", 1, Money(50)))