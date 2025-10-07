from model import BookstoreModel
from utils import summarize_model
import os

# ensure outputs folder exists
os.makedirs("outputs", exist_ok=True)

# create model
model = BookstoreModel(num_customers=5, num_employees=1)

# run simulation
model.run_model(n_steps=20)

# summarize
summary = summarize_model(model)

# save ontology
model.save()

print("Simulation completed. Ontology, log, and graph saved in outputs folder.")
