import os, sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
e = create_engine(os.environ["DATABASE_URL"])
with e.begin() as c:
    c.execute(text("UPDATE users SET role='admin' WHERE email=:em"), {"em": sys.argv[1]})
print("admin set for", sys.argv[1])
