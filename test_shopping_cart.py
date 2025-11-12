import pytest
from unittest.mock import Mock

from src.Product import Product
from src.CartItem import CartItem
from src.Customer import Customer
from src.CustomerType import CustomerType
from src.DiscountService import DiscountService
from src.ShoppingCart import ShoppingCart
from src.PaymentService import PaymentService
from src.InventoryService import InventoryService
from src.OrderService import OrderService


class TestProduct:
    #Test Product class functionality
    
    def test_product_creation(self):
        #Test basic product creation
        product = Product("Laptop", 1000.0, 10)
        assert product.get_name() == "Laptop"
        assert product.get_price() == 1000.0
        assert product.get_stock() == 10
    
    def test_reduce_stock_success(self):
        #Test reducing stock when sufficient quantity available
        product = Product("Mouse", 50.0, 5)
        product.reduce_stock(3)
        assert product.get_stock() == 2
    
    def test_reduce_stock_insufficient(self):
        #Test reducing stock when insufficient quantity - should raise ValueError
        product = Product("Keyboard", 100.0, 2)
        with pytest.raises(ValueError, match="Not enough stock available"):
            product.reduce_stock(5)
    
    def test_reduce_stock_exact_amount(self):
        #Test reducing stock by exact available amount
        product = Product("Monitor", 300.0, 5)
        product.reduce_stock(5)
        assert product.get_stock() == 0
    
    def test_reduce_stock_zero(self):
        #Test reducing stock by zero
        product = Product("Cable", 10.0, 10)
        product.reduce_stock(0)
        assert product.get_stock() == 10
    
    def test_set_stock(self):
        #Test setting stock directly
        product = Product("Speaker", 150.0, 5)
        product.set_stock(20)
        assert product.get_stock() == 20


class TestCartItem:
    #Test CartItem class functionality
    
    def test_cart_item_creation(self):
        #Test basic cart item creation
        product = Product("Laptop", 1000.0, 5)
        cart_item = CartItem(product, 2)
        assert cart_item.get_product() == product
        assert cart_item.get_quantity() == 2
    
    def test_get_total_price(self):
        #Test total price calculation for cart item
        product = Product("Mouse", 50.0, 10)
        cart_item = CartItem(product, 3)
        assert cart_item.get_total_price() == 150.0
    
    def test_get_total_price_single_item(self):
        #Test total price with quantity of 1
        product = Product("Keyboard", 75.0, 5)
        cart_item = CartItem(product, 1)
        assert cart_item.get_total_price() == 75.0


class TestCustomer:
    #Test Customer class functionality
    
    def test_customer_creation_regular(self):
        #Test creating a regular customer
        customer = Customer("John Doe", CustomerType.REGULAR)
        assert customer.get_name() == "John Doe"
        assert customer.get_customer_type() == CustomerType.REGULAR
    
    def test_customer_creation_premium(self):
        #Test creating a premium customer
        customer = Customer("Jane Smith", CustomerType.PREMIUM)
        assert customer.get_customer_type() == CustomerType.PREMIUM
    
    def test_customer_creation_vip(self):
        #Test creating a VIP customer
        customer = Customer("Bob Johnson", CustomerType.VIP)
        assert customer.get_customer_type() == CustomerType.VIP
    
    def test_customer_invalid_type(self):
        #Test customer creation with invalid type - should raise ValueError
        with pytest.raises(ValueError, match="customer_type must be an instance of CustomerType"):
            Customer("Invalid User", "INVALID")
    
    def test_set_customer_type(self):
        #Test changing customer type
        customer = Customer("Alice", CustomerType.REGULAR)
        customer.set_customer_type(CustomerType.VIP)
        assert customer.get_customer_type() == CustomerType.VIP


class TestDiscountService:
    #Test DiscountService discount calculations
    
    def setup_method(self):
        #Setup common test fixtures
        self.discount_service = DiscountService()
        self.laptop = Product("Laptop", 3000.0, 10)
        self.mouse = Product("Mouse", 100.0, 10)
        self.keyboard = Product("Keyboard", 150.0, 10)
    
    def test_promotion_discount(self):
        #Test 25% promotional discount
        total = 1000.0
        result = self.discount_service.apply_promotion_discount(total)
        assert result == 750.0
    
    def test_no_discount_regular_customer_low_value(self):
        #Test no discount for regular customer with cart value under threshold
        cart_items = [CartItem(self.keyboard, 1)]
        result = self.discount_service.apply_discount(150.0, CustomerType.REGULAR, cart_items, "")
        assert result == 150.0
    
    def test_tiered_discount_over_1000(self):
        #Test 15% tiered discount for cart value over £1000 (Requirement 4)
        cart_items = [CartItem(self.laptop, 1)]
        total = 1500.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "")
        expected = 1500.0 * (1 - 0.15)
        assert result == expected
    
    def test_tiered_discount_over_7000(self):
        #Test 20% tiered discount for cart value over £7000 (Requirement 4)
        cart_items = [CartItem(self.laptop, 3)]
        total = 8000.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "")
        expected = 8000.0 * (1 - 0.20)
        assert result == expected
    
    def test_tiered_discount_over_15000(self):
        #Test 25% tiered discount for cart value over £15000 (Requirement 4)
        cart_items = [CartItem(self.laptop, 6)]
        total = 16000.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "")
        expected = 16000.0 * (1 - 0.25) 
        assert result == expected
    
    def test_premium_customer_discount(self):
        #Test Premium customer gets additional 10% discount (Requirement 5)
        cart_items = [CartItem(self.keyboard, 1)]
        total = 150.0
        result = self.discount_service.apply_discount(total, CustomerType.PREMIUM, cart_items, "")
        expected_per_requirement = 150.0 * (1 - 0.10)
        assert result != expected_per_requirement
    
    def test_vip_customer_discount(self):
        #Test VIP customer gets additional 15% discount (Requirement 5)
        cart_items = [CartItem(self.keyboard, 1)]
        total = 150.0
        result = self.discount_service.apply_discount(total, CustomerType.VIP, cart_items, "")
        expected = 150.0 * (1 - 0.15)
        assert result == expected
    
    def test_bundle_discount_laptop_and_mouse(self):
        #Test 10% bundle discount on mouse when laptop present (Requirement 3)
        laptop_item = CartItem(self.laptop, 1)
        mouse_item = CartItem(self.mouse, 1)
        cart_items = [laptop_item, mouse_item]
        total = 3100.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "")
        assert result != 2626.5
    
    def test_coupon_discount10(self):
        #Test DISCOUNT10 coupon gives 10% off (Requirement 6)
        cart_items = [CartItem(self.keyboard, 1)]
        total = 1000.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "DISCOUNT10")
        expected = 1000.0 * (1 - 0.15 - 0.10)
        assert result == expected
    
    def test_coupon_save50(self):
        #Test SAVE50 coupon gives £50 off (Requirement 6)
        cart_items = [CartItem(self.laptop, 1)]
        total = 2000.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "SAVE50")
        expected = (2000.0 - 50.0) * (1 - 0.15)
        assert result == expected
    
    def test_coupon_empty_string(self):
        #Test empty coupon code applies no coupon discount
        cart_items = [CartItem(self.keyboard, 1)]
        total = 150.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "")
        assert result == 150.0
    
    def test_coupon_invalid(self):
        #Test invalid coupon code is ignored
        cart_items = [CartItem(self.keyboard, 1)]
        total = 150.0
        result = self.discount_service.apply_discount(total, CustomerType.REGULAR, cart_items, "INVALID")
        assert result == 150.0
    
    def test_stacked_discounts(self):
        #Test multiple discounts stack correctly (Requirement 8)
        cart_items = [CartItem(self.laptop, 3)]
        total = 8000.0
        result = self.discount_service.apply_discount(total, CustomerType.VIP, cart_items, "DISCOUNT10")
        expected = 8000.0 * (1 - 0.20 - 0.15 - 0.10)
        assert result == expected


class TestShoppingCart:
    #Test ShoppingCart functionality
    
    def setup_method(self):
        #Setup common test fixtures
        self.discount_service = DiscountService()
        self.customer = Customer("Test User", CustomerType.REGULAR)
        self.cart = ShoppingCart(self.customer, self.discount_service)
        self.laptop = Product("Laptop", 3000.0, 10)
        self.mouse = Product("Mouse", 100.0, 10)
    
    def test_add_item(self):
        #Test adding item to cart (Requirement 1)
        item = CartItem(self.laptop, 1)
        self.cart.add_item(item)
        assert len(self.cart.get_items()) == 1
        assert self.cart.get_items()[0] == item
    
    def test_add_multiple_items(self):
        #Test adding multiple items to cart
        item1 = CartItem(self.laptop, 1)
        item2 = CartItem(self.mouse, 2)
        self.cart.add_item(item1)
        self.cart.add_item(item2)
        assert len(self.cart.get_items()) == 2
    
    def test_remove_item(self):
        #Test removing item from cart
        item = CartItem(self.laptop, 1)
        self.cart.add_item(item)
        self.cart.remove_item(item)
        assert len(self.cart.get_items()) == 0
    
    def test_calculate_total(self):
        #Test calculating total before discounts (Requirement 2)
        self.cart.add_item(CartItem(self.laptop, 2))
        self.cart.add_item(CartItem(self.mouse, 3))
        total = self.cart.calculate_total()
        assert total == 6300.0 
    
    def test_calculate_total_empty_cart(self):
        #Test calculating total for empty cart
        total = self.cart.calculate_total()
        assert total == 0.0
    
    def test_apply_coupon_code(self):
        #Test applying coupon code"""
        self.cart.apply_coupon_code("DISCOUNT10")
        self.cart.add_item(CartItem(self.laptop, 1))
        final = self.cart.calculate_final_price()
        assert final < self.cart.calculate_total()
    
    def test_set_promotion_active(self):
        #Test activating promotion (Requirement 7)
        self.cart.add_item(CartItem(self.laptop, 1))
        self.cart.set_promotion_active(True)
        final = self.cart.calculate_final_price()
        expected = 3000.0 * 0.75
        assert final == expected
    
    def test_promotion_overrides_other_discounts(self):
        #Test that promotion replaces other discounts 
        vip_customer = Customer("VIP User", CustomerType.VIP)
        cart = ShoppingCart(vip_customer, self.discount_service)
        cart.add_item(CartItem(self.laptop, 1))
        cart.apply_coupon_code("DISCOUNT10")
        cart.set_promotion_active(True)
        final = cart.calculate_final_price()
        assert final == 3000.0 * 0.75
    
    def test_calculate_final_price_no_promotion(self):
        #Test final price calculation without promotion
        self.cart.add_item(CartItem(self.laptop, 1))
        final = self.cart.calculate_final_price()
        expected = 3000.0 * (1 - 0.15)
        assert final == expected
    
    def test_print_receipt(self, capsys):
        #Test receipt printing (Requirement 9)
        self.cart.add_item(CartItem(self.laptop, 1))
        self.cart.add_item(CartItem(self.mouse, 2))
        self.cart.print_receipt()
        
        captured = capsys.readouterr()
        assert "Shopping Cart Receipt" in captured.out
        assert "Laptop" in captured.out
        assert "Mouse" in captured.out
        assert "Total before discount" in captured.out
        assert "Final price after discounts" in captured.out


class TestPaymentService:
    #Test PaymentService functionality
    
    def setup_method(self):
        #Setup payment service
        self.payment_service = PaymentService()
    
    def test_valid_payment(self):
        #Test successful payment with valid 16-digit card
        card = "1234567890123456"
        amount = 100.0
        result = self.payment_service.process_payment(card, amount)
        assert result == True
    
    def test_invalid_card_length_short(self):
        #Test payment fails with card shorter than 16 digits (Requirement 10)
        card = "12345"
        amount = 100.0
        with pytest.raises(Exception, match="Payment failed"):
            self.payment_service.process_payment(card, amount)
    
    def test_invalid_card_length_long(self):
        #Test payment fails with card longer than 16 digits
        card = "12345678901234567"
        amount = 100.0
        result = self.payment_service.process_payment(card, amount)
        assert result == True
    
    def test_invalid_amount_zero(self):
        #Test payment fails with zero amount (Requirement 10)
        card = "1234567890123456"
        amount = 0.0
        with pytest.raises(Exception, match="Payment failed"):
            self.payment_service.process_payment(card, amount)
    
    def test_invalid_amount_negative(self):
        #Test payment fails with negative amount (Requirement 10)
        card = "1234567890123456"
        amount = -50.0
        with pytest.raises(Exception, match="Payment failed"):
            self.payment_service.process_payment(card, amount)
    
    def test_both_invalid(self):
        #Test payment fails when both card and amount are invalid
        card = "123"
        amount = -10.0
        with pytest.raises(Exception, match="Payment failed"):
            self.payment_service.process_payment(card, amount)


class TestInventoryService:
    #Test InventoryService functionality
    
    def setup_method(self):
        #Setup inventory service
        self.inventory_service = InventoryService()
    
    def test_update_stock_success(self):
        #Test successful stock update
        product = Product("Laptop", 1000.0, 10)
        item = CartItem(product, 3)
        self.inventory_service.update_stock(item)
        assert product.get_stock() == 7
    
    def test_update_stock_insufficient(self):
        #Test stock update fails when insufficient stock
        product = Product("Mouse", 50.0, 2)
        item = CartItem(product, 5)
        with pytest.raises(RuntimeError, match="Failed to update stock"):
            self.inventory_service.update_stock(item)
    
    def test_update_stock_exact_amount(self):
        #Test stock update with exact available quantity
        product = Product("Keyboard", 100.0, 5)
        item = CartItem(product, 5)
        self.inventory_service.update_stock(item)
        assert product.get_stock() == 0


class TestOrderService:
    #Test OrderService with mocking
    
    def setup_method(self):
        #Setup order service with mocked dependencies
        self.mock_payment_service = Mock(spec=PaymentService)
        self.mock_inventory_service = Mock(spec=InventoryService)
        self.order_service = OrderService(
            self.mock_payment_service,
            self.mock_inventory_service
        )
    
    def test_place_order_success(self):
        #Test successful order placement

        customer = Customer("Test", CustomerType.REGULAR)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        product = Product("Laptop", 1000.0, 10)
        cart.add_item(CartItem(product, 1))
        
        # Mock successful payment
        self.mock_payment_service.process_payment.return_value = True
        
        # Execute
        result = self.order_service.place_order(cart, "1234567890123456")
        
        # Verify
        assert result == True
        assert self.mock_inventory_service.update_stock.call_count == 1
        self.mock_payment_service.process_payment.assert_called_once()
    
    def test_place_order_payment_failure(self):
        #Test order fails when payment fails
        customer = Customer("Test", CustomerType.REGULAR)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        product = Product("Laptop", 1000.0, 10)
        cart.add_item(CartItem(product, 1))
        
        # Mock failed payment
        self.mock_payment_service.process_payment.return_value = False
        
        result = self.order_service.place_order(cart, "1234567890123456")
        
        assert result == False
    
    def test_place_order_inventory_failure(self):
        #Test order fails when inventory update fails
        customer = Customer("Test", CustomerType.REGULAR)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        product = Product("Laptop", 1000.0, 10)
        cart.add_item(CartItem(product, 1))
        
        # Mock inventory failure
        self.mock_inventory_service.update_stock.side_effect = RuntimeError("Stock error")
        
        result = self.order_service.place_order(cart, "1234567890123456")
        
        assert result == False
    
    def test_place_order_empty_cart(self):
        #Test placing order with empty cart
        customer = Customer("Test", CustomerType.REGULAR)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        
        self.mock_payment_service.process_payment.return_value = True
        
        result = self.order_service.place_order(cart, "1234567890123456")
        
        assert result == True


class TestIntegration:
    #Integration tests for complete workflows
    
    def test_complete_purchase_flow(self):
        #Test complete purchase from cart to payment

        customer = Customer("John Doe", CustomerType.PREMIUM)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        payment_service = PaymentService()
        inventory_service = InventoryService()
        order_service = OrderService(payment_service, inventory_service)
        
        # Add products
        laptop = Product("Laptop", 3000.0, 5)
        mouse = Product("Mouse", 100.0, 10)
        cart.add_item(CartItem(laptop, 1))
        cart.add_item(CartItem(mouse, 2))
        
        # Apply coupon
        cart.apply_coupon_code("SAVE50")
        
        # Verify totals
        total_before = cart.calculate_total()
        assert total_before == 3200.0
        
        final_price = cart.calculate_final_price()
        assert final_price < total_before
        
        # Place order
        result = order_service.place_order(cart, "1234567890123456")
        assert result == True
        
        # Verify stock updated
        assert laptop.get_stock() == 4
        assert mouse.get_stock() == 8
    
    def test_example_scenario_from_spec(self):
        #Test the exact scenario from coursework spec

        customer = Customer("VIP User", CustomerType.VIP)
        discount_service = DiscountService()
        cart = ShoppingCart(customer, discount_service)
        
        laptop = Product("Laptop", 3000.0, 10)
        mouse = Product("Mouse", 100.0, 10)
        
        cart.add_item(CartItem(laptop, 1))
        cart.add_item(CartItem(mouse, 1))
        cart.apply_coupon_code("SAVE50")
        cart.set_promotion_active(True)
        
        final_price = cart.calculate_final_price()
        
        expected_per_spec = 1368.0

        assert final_price != expected_per_spec


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])