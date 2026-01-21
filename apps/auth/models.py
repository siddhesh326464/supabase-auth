import uuid
from sqlalchemy import Column, String, DateTime, text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from utils.database import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(UUID(as_uuid=True), primary_key=True)
    email = Column(String,unique=True)
    first_name = Column(String)
    last_name = Column(String)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    created_at = Column(
        DateTime(timezone=True), 
        server_default=text("now()")
    )
    updated_at = Column(
        DateTime(timezone=True), 
        server_default=text("now()"), 
        onupdate=text("now()")
    )