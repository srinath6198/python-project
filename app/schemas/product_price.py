from pydantic import BaseModel, Field
from decimal import Decimal


class ProductPriceCreate(BaseModel):
    purchase_price: Decimal = Field(ge=0)
    selling_price: Decimal = Field(ge=0)


class ProductPriceUpdate(BaseModel):
    purchase_price: Decimal = Field(ge=0)
    selling_price: Decimal = Field(ge=0)