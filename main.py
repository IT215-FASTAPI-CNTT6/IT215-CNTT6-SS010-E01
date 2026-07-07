"""  
STT | Hành vi lỗi trong code hiện tại   | Hậu quả đối với Database MySQL                | Cách khắc phục bằng SQLAlchemy 
---------------------------------------------------------------------------------------------------------------------------------------
1   | Thiếu lệnh xác thực lưu dữ liệu   | Dữ liệu chỉ nằm trong bộ nhớ tạm của Session, | Gọi db.commit() sau khi db.add() 
    |                                   | không được ghi xuống Database vĩnh viễn.      | để xác nhận giao dịch.
---------------------------------------------------------------------------------------------------------------------------------------
2   | Không giải phóng/đóng Session     | Kết nối bị treo (leak connection),            | Gọi db.close() (tốt nhất là dùng finally block) 
    |                                   | nhanh chóng làm đầy Connection Pool, gây treo | để trả kết nối về Pool.
    |                                   | hệ thống khi có nhiều request.                |
"""


from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

@app.post("/products")
def create_product(product: ProductCreate):
    db = SessionLocal() # Mở kết nối MySQL
    try:
        new_product = ProductModel(
            sku=product.sku,
            name=product.name,
            price=product.price
        )
        db.add(new_product) # Thêm vào session
        db.commit() # xác thực lưu dữ liệu
        db.refresh(new_product) # giải phóng
        
        return {
            "message": "Product prepared successfully", 
            "data": {"sku": product.sku, "name": product.name}
        }
    except Exception as e:
        db.rollback()        # Rollback nếu có lỗi xảy ra
        raise e
    finally:
        db.close()