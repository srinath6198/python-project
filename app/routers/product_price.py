from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.authorization import require_admin
from app.models.product import Product
from app.models.product_price import ProductPrice
from app.schemas.product_price import (
    ProductPriceCreate,
    ProductPriceUpdate
)

router = APIRouter(
    prefix="/products",
    tags=["Price Change"]
)


def price_data(price: ProductPrice):
    return {
        "price_id": price.price_id,
        "product_id": price.product_id,
        "company_id": price.company_id,
        "purchase_price": price.purchase_price,
        "selling_price": price.selling_price,
        "created_date": price.created_date
    }


@router.post("/{product_id}/prices",
             status_code=status.HTTP_201_CREATED)
def create_product_price(
    product_id: int,
    request: ProductPriceCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin())
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    price = ProductPrice(
        product_id=product_id,
        company_id=current_user.company_id,
        **request.model_dump()
    )

    db.add(price)

    # Update the product's current prices
    product.purchase_price = request.purchase_price
    product.selling_price = request.selling_price

    db.commit()
    db.refresh(price)

    return {
        "success": True,
        "message": "Product price created successfully",
        "data": price_data(price)
    }


@router.get("/{product_id}/prices")
def get_product_prices(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin())
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    prices = db.query(ProductPrice).filter(
        ProductPrice.product_id == product_id,
        ProductPrice.company_id == current_user.company_id
    ).order_by(ProductPrice.created_date.desc()).all()

    return {
        "success": True,
        "message": "Product prices fetched successfully",
        "data": [price_data(price) for price in prices]
    }


@router.get("/{product_id}/prices/current")
def get_current_product_price(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin())
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "success": True,
        "message": "Current product price fetched successfully",
        "data": {
            "product_id": product.product_id,
            "purchase_price": product.purchase_price,
            "selling_price": product.selling_price
        }
    }


@router.put("/{product_id}/prices/{price_id}")
def update_product_price(
    product_id: int,
    price_id: int,
    request: ProductPriceUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin())
):
    price = db.query(ProductPrice).filter(
        ProductPrice.price_id == price_id,
        ProductPrice.product_id == product_id,
        ProductPrice.company_id == current_user.company_id
    ).first()

    if not price:
        raise HTTPException(status_code=404, detail="Price record not found")

    price.purchase_price = request.purchase_price
    price.selling_price = request.selling_price

    db.commit()
    db.refresh(price)

    return {
        "success": True,
        "message": "Product price updated successfully",
        "data": price_data(price)
    }


@router.delete("/{product_id}/prices/{price_id}")
def delete_product_price(
    product_id: int,
    price_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin())
):
    price = db.query(ProductPrice).filter(
        ProductPrice.price_id == price_id,
        ProductPrice.product_id == product_id,
        ProductPrice.company_id == current_user.company_id
    ).first()

    if not price:
        raise HTTPException(status_code=404, detail="Price record not found")

    db.delete(price)
    db.commit()

    return {
        "success": True,
        "message": "Product price deleted successfully"
    }