# model.py
import random
from owlready2 import *
import uuid

# Ontology setup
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

def create_book(title, author, genre, price, init_stock):
    with onto:
        b = Book(f"Book_{sanitize_name(title)}_{uuid.uuid4().hex[:6]}")
        b.label = [title]
        b.hasAuthor = author
        b.hasGenre = genre
        b.hasPrice = float(price)

        inv = Inventory(f"Inv_{sanitize_name(title)}_{uuid.uuid4().hex[:6]}")
        inv.availableQuantity = int(init_stock)
        inv.comment = [f"inventory_for:{b.name}"]
    return b, inv

def save_ontology(path="outputs/bookstore_ontology.owl"):
    onto.save(file=path, format="rdfxml")
    print(f"Ontology saved to {path}")


# Agents
class BookAgent:
    def __init__(self, title, author, genre, price, stock):
        self.book, self.inventory = create_book(title, author, genre, price, stock)


class CustomerAgent:
    def __init__(self, name, model):
        self.name = name
        self.model = model
        self.history = []  # Track purchases

    def step(self):
        if not self.model.book_agents:
            return
        book_agent = random.choice(self.model.book_agents)
        qty = 1

        # Purchase with 70% probability if available
        if book_agent.inventory.availableQuantity > 0 and random.random() < 0.7:
            book_agent.inventory.availableQuantity -= qty
            self.history.append(book_agent.book)
            # Add to ontology
            order = Order(f"Order_{self.name}_{book_agent.book.name}_{len(self.history)}")
            order.orderQuantity = qty
            self.model.customer_individuals[self].customerHasPurchased.append(order)
            self.model.customer_individuals[self].purchases.append(book_agent.book)
            self.model.total_purchases += qty


class EmployeeAgent:
    def __init__(self, name, model):
        self.name = name
        self.model = model

    def step(self):
        # Restock low inventory books
        for ba in self.model.book_agents:
            if ba.inventory.availableQuantity < 5:
                ba.inventory.availableQuantity += 5
                print(f"{self.name} restocked {ba.book.label[0]} by 5, new qty: {ba.inventory.availableQuantity}")


# Main model
class BookstoreModel:
    def __init__(self, num_customers=5, num_employees=1):
        self.book_agents = [
            BookAgent("The Hobbit", "J.R.R. Tolkien", "Fantasy", 10.0, 5),
            BookAgent("Data Science 101", "A. Smith", "Education", 27.5, 5),
            BookAgent("Cooking Simple", "C. Chef", "Cooking", 15.0, 5)
        ]
        self.customer_agents = [CustomerAgent(f"CustomerAgent_{i}", self) for i in range(num_customers)]
        self.employee_agents = [EmployeeAgent(f"EmployeeAgent_{i}", self) for i in range(num_employees)]

        # Mapping ontology Customer individuals
        with onto:
            self.customer_individuals = {}
            for c in self.customer_agents:
                ind = Customer(f"Customer_{c.name.split('_')[-1]}")
                self.customer_individuals[c] = ind

        self.total_purchases = 0
        self.datacollector = []

    def run_model(self, n_steps=20):
        for step in range(n_steps):
            for c in self.customer_agents:
                c.step()
            for e in self.employee_agents:
                e.step()

            self.datacollector.append({"Step": step, "TotalPurchases": self.total_purchases})
            print(f"Step {step} completed, total purchases: {self.total_purchases}")

    def save(self):
        save_ontology()
