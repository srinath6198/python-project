from sqlalchemy import Column, Integer, Numeric, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class ProductPrice(Base):
    __tablename__ = "product_prices"

    price_id = Column(Integer, primary_key=True, index=True)

    product_id = Column(
        Integer,
        ForeignKey("products.product_id"),
        nullable=False
    )

    company_id = Column(Integer, nullable=False)

    purchase_price = Column(Numeric(10, 2), nullable=False)
    selling_price = Column(Numeric(10, 2), nullable=False)

    created_date = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )