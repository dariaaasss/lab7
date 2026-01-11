import pytest
from application.use_cases import PayOrderUseCase
from infrastructure.repositories import InMemoryOrderRepository
from infrastructure.services import FakePaymentGateway
from domain.entities import Order, OrderLine
from domain.value_objects import Money


def test_successful_payment():
    # 1. Подготовка
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    use_case = PayOrderUseCase(repo, gateway)

    # 2. Создаём заказ
    order = Order(
        id="order-1",
        customer_id="customer-1",
        lines=[OrderLine("Laptop", 1, Money(1000))]
    )
    repo.save(order)

    # 3. Выполняем use-case
    result = use_case.execute("order-1")

    # 4. Проверяем
    assert result["success"] is True
    assert result["amount"] == 1000

    # Проверяем, что заказ сохранился с статусом PAID
    saved_order = repo.get_by_id("order-1")
    assert saved_order.status.value == "paid"


def test_payment_empty_order():
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    use_case = PayOrderUseCase(repo, gateway)

    # Создаём пустой заказ
    order = Order(id="order-2", customer_id="customer-1")
    repo.save(order)

    result = use_case.execute("order-2")

    assert result["success"] is False
    assert "empty" in result["message"].lower()


def test_double_payment():
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    use_case = PayOrderUseCase(repo, gateway)

    order = Order(
        id="order-3",
        customer_id="customer-1",
        lines=[OrderLine("Phone", 1, Money(500))]
    )
    repo.save(order)

    # Первая оплата
    result1 = use_case.execute("order-3")
    assert result1["success"] is True

    # Вторая оплата (должна быть ошибка)
    result2 = use_case.execute("order-3")
    assert result2["success"] is False
    assert "already" in result2["message"].lower()