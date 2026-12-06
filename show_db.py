import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
e = create_engine(os.environ["DATABASE_URL"])
with e.connect() as c:
    print(c.execute(text("SELECT email, password_hash FROM users")).fetchall())
    print(c.execute(text("SELECT id, name, phone_enc FROM records")).fetchall())
