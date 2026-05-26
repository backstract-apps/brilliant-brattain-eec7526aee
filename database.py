

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-594f138c26a04ef086caeb88861e8f07-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzk3OTQyNDYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU2NDAwLWYyMDEtNzE3MS05Njg3LTQxMzMxM2Y4MzY1MSJdfSwicnciOnsibnMiOlsiMDE5ZTY0MDAtZjIwMS03MTcxLTk2ODctNDEzMzEzZjgzNjUxIl19fSwicmlkIjoiMmNjNDc1NjEtMmY1MC00ZDM3LWEwYTAtMzJmMjI3ODNhOTlkIn0.nM4cwb_jGqAqUeYS2wHSX6pu40V4VDF1_K9NiMWGVN4mJldT0luAVagCJI0rPGC_nHFNBlbl-8MXNKwK_jHkAw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

