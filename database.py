

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-ee1b19522b1143e5ad68b5ebd190724b-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwNjU4ODUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhZmNjLWEwMDEtNzQxZS05ZmVmLWYzMTYzMTg5OGMyNSJdfSwicnciOnsibnMiOlsiMDE5ZWFmY2MtYTAwMS03NDFlLTlmZWYtZjMxNjMxODk4YzI1Il19fSwicmlkIjoiMTQ4NjcyZDYtZTAxMS00MmQ3LWI2MzctOWEwYTBmNzI4YTEzIn0.8JlyxqNyZqqULGlNA1EVVsH8dsGAkmtD32nz4MgxwcMqtr-C_8yXjmckdQXJd0TMw_n1uoxyPsgKzRoXJxG9Dg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

