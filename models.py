
from sqlalchemy import String,Integer
from sqlalchemy.orm import Mapped,mapped_column

from database import Base

class Generation(Base):
    __tablename__ = "generation"
    
    id:Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    prompt : Mapped[str] = mapped_column(String(500))

    voice : Mapped[str] = mapped_column(String(50))
 
    status : Mapped[str] = mapped_column(String(30))






