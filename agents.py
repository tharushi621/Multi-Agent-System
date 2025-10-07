import random
from mesa import Agent

class BookAgent(Agent):
    def __init__(self, unique_id, model, book_individual, inventory_individual):
        super().__init__(unique_id, model)
        self.book = book_individual
        self.inventory = inventory_individual

    def step(self):
        pass  # Book agent is passive

class CustomerAgent(Agent):
    def __init__(self, unique_id, model, ontology_individual):
        super().__init__(unique_id, model)
        self.individual = ontology_individual
        self.history = []

    def step(self):
        if not self.model.book_agents:
            return
        book_agent = random.choice(self.model.book_agents)
        qty = 1
        if random.random() < self.model.customer_purchase_prob:
            msg = {
                "type": "purchase_request",
                "customer": self,
                "book_agent": book_agent,
                "quantity": qty
            }
            self.model.bus.publish("purchase", msg)

    def receive_notification(self, msg):
        if msg.get("type") == "purchase_success" and msg.get("customer") == self:
            book = msg.get("book_agent").book
            qty = msg.get("quantity")
            self.history.append((book.label[0] if book.label else book.name, qty))
            print(f"{self.unique_id} purchased {qty} of {book.label[0] if book.label else book.name}")

class EmployeeAgent(Agent):
    def __init__(self, unique_id, model, ontology_individual):
        super().__init__(unique_id, model)
        self.individual = ontology_individual

    def step(self):
        for ba in self.model.book_agents:
            try:
                qty = ba.inventory.availableQuantity
            except Exception:
                continue
            if qty < self.model.restock_threshold:
                msg = {"type": "restock_request", "employee": self, "book_agent": ba}
                self.model.bus.publish("restock", msg)

    def handle_restock(self, msg):
        ba = msg.get("book_agent")
        if not ba:
            return
        added = self.model.restock_amount
        try:
            current = ba.inventory.availableQuantity
        except Exception:
            current = 0
        ba.inventory.availableQuantity = current + added
        print(f"{self.unique_id} restocked {ba.book.label[0] if ba.book.label else ba.book.name} by {added}, new qty: {current + added}")
        self.model.bus.publish("restock_done", {"type": "restock_done", "book_agent": ba, "new_qty": current + added})
