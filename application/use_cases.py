from typing import Optional
from domain.entities import Order
from domain.interfaces import OrderRepository, PaymentGateway
from domain.value_objects import Money


class PayOrderUseCase:
    def __init__(self, order_repo: OrderRepository, payment_gateway: PaymentGateway):
        self.order_repo = order_repo
        self.payment_gateway = payment_gateway

    def execute(self, order_id: str) -> dict:
        # 1. Загружаем заказ
        order = self.order_repo.get_by_id(order_id)
        if not order:
            return {"success": False, "message": "Order not found"}

        try:
            # 2. Выполняем доменную операцию оплаты
            order.pay()

            # 3. Вызываем платёж через PaymentGateway
            payment_success = self.payment_gateway.charge(order_id, order.total_amount())

            if payment_success:
                # 4. Сохраняем заказ
                self.order_repo.save(order)
                return {
                    "success": True,
                    "message": "Payment successful",
                    "order_id": order_id,
                    "amount": order.total_amount().amount
                }
            else:
                return {"success": False, "message": "Payment gateway error"}

        except ValueError as e:
            return {"success": False, "message": str(e)}