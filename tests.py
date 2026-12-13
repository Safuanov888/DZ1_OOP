import unittest
from decimal import Decimal
from datetime import date, timedelta

from dz1 import (
    Money,
    Equipment,
    Customer,
    Rental,
    RentalService,
    WarrantyMixin,
    Camera,
    create_equipment,
    EQUIPMENT_TYPES,
    InventoryTagMixin,
)


class TestMoney(unittest.TestCase):
    def test_money_string(self):
        money = Money(Decimal("25.00"))
        self.assertEqual(str(money), "25.00 EUR")

    def test_sum_money(self):
        first = Money(Decimal("10.50"))
        second = Money(Decimal("5.25"))
        res = first + second
        self.assertEqual(res, Money(Decimal("15.75")))

    def test_sum_different_currencies(self):
        first = Money(Decimal("10.50"), "EUR")
        second = Money(Decimal("10.50"), "USD")
        with self.assertRaises(ValueError):
            first + second

    def test_mul(self):
        money = Money(Decimal("12.50"), "EUR")
        money *= 3
        self.assertEqual(money, Money(Decimal("37.50"), "EUR"))

    def test_mul_negative(self):
        money = Money(Decimal("12.50"), "EUR")
        with self.assertRaises(ValueError):
            money *= -3


class TestEquipment(unittest.TestCase):
    def test_equipment_is_abstract(self):
        with self.assertRaises(TypeError):
            Equipment(
                equipment_id="EQ-001",
                name="Test",
                daily_rate=Money(Decimal("10.00"))
            )

    def test_camera_initially_available(self):
        camera = Camera(
            equipment_id="CAM-001",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-001",
            sensor="ABC-0",
        )
        self.assertTrue(camera.is_available)

    def test_camera_details_contains_mixin_data(self):
        camera = Camera(
            equipment_id="CAM-001",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-001",
            sensor="ABC-0",
        )
        details = camera.details()

        self.assertIn("12", details)
        self.assertIn("INV-001", details)

    def test_camera_mro(self):
        mro = Camera.__mro__

        self.assertIn(WarrantyMixin, mro)
        self.assertIn(InventoryTagMixin, mro)
        self.assertIn(Equipment, mro)


class TestCustomer(unittest.TestCase):
    def test_customer_creation(self):
        customer = Customer(
            customer_id="CUST-001", name="Ivan", email="ivan@example.com"
        )

        self.assertEqual(customer.customer_id, "CUST-001")
        self.assertEqual(customer.name, "Ivan")

    def test_customer_is_frozen(self):
        customer = Customer(
            customer_id="CUST-001", name="Ivan", email="ivan@example.com"
        )

        with self.assertRaises(AttributeError):
            customer.name = "Peter"


class TestRental(unittest.TestCase):
    def setUp(self):
        self.customer = Customer(
            customer_id="CUST-001", name="Ivan", email="ivan@example.com"
        )

        self.camera = Camera(
            equipment_id="CAM-001",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-001",
            sensor="ABC-0",
        )

        self.rental = Rental(
            rental_id="RENT-001",
            customer=self.customer,
            equipment=self.camera,
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

    def test_rental_days(self):
        self.assertEqual(self.rental.rental_days, 3)

    def test_total_cost(self):
        self.assertEqual(self.rental.total_cost, Money(Decimal("60.00")))

    def test_close_rental(self):
        self.rental.close(date(2026, 1, 3))

        self.assertTrue(self.rental.is_closed)
        self.assertEqual(self.rental.returned_on, date(2026, 1, 3))

    def test_close_rental_twice(self):
        self.rental.close(date(2026, 1, 3))

        with self.assertRaises(ValueError):
            self.rental.close(date(2026, 1, 4))


class TestRentalService(unittest.TestCase):
    def setUp(self):
        self.service = RentalService()

        self.customer = Customer(
            customer_id="CUST-001", name="Ivan", email="ivan@example.com"
        )

        self.camera = Camera(
            equipment_id="CAM-001",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-001",
            sensor="ABC-0",
        )

        self.service.register_customer(self.customer)
        self.service.add_equipment(self.camera)

    def test_create_rental_changes_availability(self):
        self.service.create_rental(
            rental_id="RENT-001",
            customer_id="CUST-001",
            equipment_id="CAM-001",
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

        self.assertFalse(self.camera.is_available)

    def test_return_rental_changes_availability(self):
        self.service.create_rental(
            rental_id="RENT-001",
            customer_id="CUST-001",
            equipment_id="CAM-001",
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

        self.service.return_rental("RENT-001", date(2026, 1, 3))

        self.assertTrue(self.camera.is_available)

    def test_cannot_rent_equipment_twice(self):
        self.service.create_rental(
            rental_id="RENT-001",
            customer_id="CUST-001",
            equipment_id="CAM-001",
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

        with self.assertRaises(ValueError):
            self.service.create_rental(
                rental_id="RENT-002",
                customer_id="CUST-001",
                equipment_id="CAM-001",
                start_date=date(2026, 1, 1),
                planned_return_date=date(2026, 1, 4),
            )


class TestEquipmentFactory(unittest.TestCase):
    def test_camera_registered(self):
        self.assertIn("camera", EQUIPMENT_TYPES)

    def test_laptop_registered(self):
        self.assertIn("laptop", EQUIPMENT_TYPES)

    def test_create_camera(self):
        camera = create_equipment(
            "camera",
            equipment_id="CAM-002",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-002",
            sensor="ABC-0",
        )

        self.assertIsInstance(camera, Camera)

    def test_unknown_equipment_type(self):
        with self.assertRaises(ValueError):
            create_equipment("printer")


class TestDecorators(unittest.TestCase):
    def setUp(self):
        self.service = RentalService()

        self.customer = Customer(
            customer_id="CUST-001", name="Иван", email="ivan@example.com"
        )

        self.camera = Camera(
            equipment_id="CAM-001",
            name="Canon",
            daily_rate=Money(Decimal("20.00")),
            warranty_months=12,
            inventory_tag="INV-001",
            sensor="ABC-0",
        )

        self.service.register_customer(self.customer)
        self.service.add_equipment(self.camera)

    def test_create_rental_is_logged(self):
        self.service.create_rental(
            rental_id="RENT-001",
            customer_id="CUST-001",
            equipment_id="CAM-001",
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

        self.assertTrue(self.service.operation_log)

    def test_return_rental_is_logged(self):
        self.service.create_rental(
            rental_id="RENT-001",
            customer_id="CUST-001",
            equipment_id="CAM-001",
            start_date=date(2026, 1, 1),
            planned_return_date=date(2026, 1, 4),
        )

        self.service.return_rental("RENT-001", date(2026, 1, 4))

        self.assertGreaterEqual(len(self.service.operation_log), 2)


if __name__ == "__main__":
    unittest.main()
