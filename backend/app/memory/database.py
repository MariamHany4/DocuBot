from sqlalchemy import create_engine #create_engine creates the connection interface between your application and the database
from sqlalchemy.orm import declarative_base, sessionmaker 
#declarative_base provides the base class for defining database tables as Python classes
#sessionmaker creates database sessions used to execute queries and transactions
import os
from backend.core.config import DATABASE_URL



engine=create_engine(DATABASE_URL,connect_args={"check_same_thread":False}) #the engine is the component that manages communication between your Python application and your database

SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base = declarative_base()

#create and manage a database session for a request
def get_db():
    db = SessionLocal()  # Creates a new DB session
    try:
        yield db          # Makes the session available to the route
    finally:
        db.close()        # Closes the session after the request