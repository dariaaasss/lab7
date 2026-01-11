from domain.interfaces import PaymentGateway
from domain.value_objects import Money


class FakePaymentGateway(PaymentGateway):
    def charge(self, order_id: str, amount: Money) -> bool:
        # Фейковый платёжный шлюз - всегда возвращает успех
        print(f"Charging {amount} for order {order_id}")
        return True