from domain.entities import Order, OrderLine
from domain.value_objects import Money
from infrastructure.repositories import InMemoryOrderRepository
from infrastructure.services import FakePaymentGateway
from application.use_cases import PayOrderUseCase


def main():
    # 1. Создаём репозиторий и шлюз
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()

    # 2. Создаём заказ
    order = Order(
        id="test-order-1",
        customer_id="customer-123",
        lines=[
            OrderLine("Python Book", 2, Money(1500)),
            OrderLine("Notebook", 5, Money(300))
        ]
    )

    print(f"Order created: {order.id}")
    print(f"Total amount: {order.total_amount()}")
    print(f"Status: {order.status.value}")

    # 3. Сохраняем заказ
    repo.save(order)

    # 4. Оплачиваем
    use_case = PayOrderUseCase(repo, gateway)
    result = use_case.execute("test-order-1")

    print("\nPayment result:")
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")
    if result['success']:
        print(f"Amount paid: {result['amount']}")

    # 5. Проверяем статус
    updated_order = repo.get_by_id("test-order-1")
    print(f"\nUpdated status: {updated_order.status.value}")


if __name__ == "__main__":
    main()