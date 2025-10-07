from owlready2 import *
import uuid

# Load ontology
onto = get_ontology("http://example.org/bookstore_ontology.owl")

with onto:
    class Book(Thing): pass
    class Customer(Thing): pass
    class Employee(Thing): pass
    class Order(Thing): pass
    class Inventory(Thing): pass

    # Data properties
    class hasAuthor(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [str]

    class hasGenre(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [str]

    class hasPrice(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [float]

    class availableQuantity(DataProperty, FunctionalProperty):
        domain = [Inventory]
        range = [int]

    class orderQuantity(DataProperty, FunctionalProperty):
        domain = [Order]
        range = [int]

    # Object properties
    class purchases(ObjectProperty):
        domain = [Customer]
        range = [Book]

    class worksAt(ObjectProperty):
        domain = [Employee]
        range = [Inventory]

    class customerHasPurchased(ObjectProperty):
        domain = [Customer]
        range = [Order]

# Helper functions
def sanitize_name(name):
    return "".join(c if c.isalnum() else "_" for c in name)

def create_book(title, author, genre, price, init_stock, ontology=onto):
    with ontology:
        b = Book(f"Book_{sanitize_name(title)}_{uuid.uuid4().hex[:6]}")
        b.label = [title]
        b.hasAuthor = author
        b.hasGenre = genre
        b.hasPrice = float(price)

        inv = Inventory(f"Inv_{sanitize_name(title)}_{uuid.uuid4().hex[:6]}")
        inv.availableQuantity = int(init_stock)
        inv.comment = [f"inventory_for:{b.name}"]
    return b, inv

def create_customer(name, ontology=onto):
    with ontology:
        c = Customer(f"Customer_{sanitize_name(name)}_{uuid.uuid4().hex[:6]}")
        c.label = [name]
    return c

def create_employee(name, inventory, ontology=onto):
    with ontology:
        e = Employee(f"Employee_{sanitize_name(name)}_{uuid.uuid4().hex[:6]}")
        e.label = [name]
        e.worksAt = [inventory]
    return e

# Simulate SWRL Rule 1: Customer purchases book -> reduce stock
def purchase_book(customer, book, inventory):
    print(f"{customer.label[0]} is purchasing {book.label[0]}")
    if inventory.availableQuantity > 0:
        inventory.availableQuantity -= 1
        customer.purchases.append(book)
        print(f"Stock reduced. New stock: {inventory.availableQuantity}")
        # Create an order for the purchase
        with onto:
            order = Order(f"Order_{uuid.uuid4().hex[:6]}")
            order.orderQuantity = 1
            customer.customerHasPurchased.append(order)
    else:
        print("Book out of stock!")

# Simulate SWRL Rule 2: Restock inventory if quantity < threshold
def restock_inventory(employee, inventory, threshold=5, restock_amount=10):
    if inventory.availableQuantity < threshold:
        print(f"{employee.label[0]} is restocking {inventory.comment[0]}")
        inventory.availableQuantity += restock_amount
        print(f"Stock after restock: {inventory.availableQuantity}")
    else:
        print(f"{inventory.comment[0]} has enough stock.")

# Example usage
book1, inv1 = create_book("Python Basics", "John Doe", "Programming", 25.0, 3)
customer1 = create_customer("Alice")
employee1 = create_employee("Bob", inv1)

# Customer purchases book
purchase_book(customer1, book1, inv1)

# Employee checks inventory and restocks if needed
restock_inventory(employee1, inv1)

# Save ontology
onto.save(file="bookstore_ontology.owl", format="rdfxml")
