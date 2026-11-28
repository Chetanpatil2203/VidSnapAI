from database import engine,Base
from models import Generation


Base.metadata.create_all(bind=engine)

print("table successfully created")