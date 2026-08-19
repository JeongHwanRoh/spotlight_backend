from sqlalchemy import Column, Integer, String, BigInteger, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from db.database import Base


"""
주의: SQLAlchemy ORM은 테이블을 매핑할 때 “이 행을 식별할 컬럼”이 반드시 필요
FastAPI의 SQLAlchemy에서 중복되지 않고 null이 아닌 속성은 실제 PK가 아니어도 primary_key=True로 걸 수 있다.

"""
# 1. TB_DISTRICT 
class District(Base):
    __tablename__ = "TB_DISTRICT"

    district_code=Column(String(5), primary_key=True, index=True)
    district_name=Column(String(50), nullable=False)

# 2. TB_DONG
class Dong(Base):
    __tablename__ = "TB_DONG"

    dong_code=Column(String(8), primary_key=True, index=True)
    dong_name=Column(String(20), nullable=False)
    district_code=Column(String(5), nullable=False)

# 3. TB_SERVICE
class Service(Base):
    __tablename__ = "TB_SERVICE"

    service_code=Column(String(8), primary_key=True, index=True)
    Service_name=Column(String(50), nullable=False)   

# 4. TB_SALES_SUMMARY_BY_GU_ATTR
class SalesSummaryByGu(Base):
    __tablename__ = "TB_SALES_SUMMARY_BY_GU_ATTR"

    sales_id=Column(BigInteger, primary_key=True, index=True )
    quarter_code =Column(Integer, nullable=False)
    district_code=Column(String(5), nullable=False)
    service_code=Column(String(8), nullable=False)
    monthly_sales_amt=Column(BigInteger, nullable=True)
    monthly_sales_cnt=Column(Integer, nullable=True)
    mon_sales_amt=Column(BigInteger, nullable=True)
    tue_sales_amt=Column(BigInteger, nullable=True)
    wed_sales_amt=Column(BigInteger, nullable=True)
    thu_sales_amt=Column(BigInteger, nullable=True)
    fri_sales_amt=Column(BigInteger, nullable=True)
    sat_sales_amt=Column(BigInteger, nullable=True)
    sun_sales_amt=Column(BigInteger, nullable=True)
    mon_sales_cnt=Column(Integer, nullable=True)
    tue_sales_cnt=Column(Integer, nullable=True)
    wed_sales_cnt=Column(Integer, nullable=True)
    thu_sales_cnt=Column(Integer, nullable=True)
    fri_sales_cnt=Column(Integer, nullable=True)
    sat_sales_cnt=Column(Integer, nullable=True)
    sun_sales_cnt=Column(Integer, nullable=True)
    t0006_sales_amt=Column(BigInteger, nullable=True)
    t0611_sales_amt=Column(BigInteger, nullable=True)
    t1114_sales_amt=Column(BigInteger, nullable=True)
    t1417_sales_amt=Column(BigInteger, nullable=True)
    t1721_sales_amt=Column(BigInteger, nullable=True)
    t2124_sales_amt=Column(BigInteger, nullable=True)
    t0006_sales_cn=Column(Integer, nullable=True)
    t0611_sales_cnt=Column(Integer, nullable=True)
    t1114_sales_cnt=Column(Integer, nullable=True)
    t1417_sales_cnt=Column(Integer, nullable=True)
    t1721_sales_cnt=Column(Integer, nullable=True)
    t2124_sales_cnt=Column(Integer, nullable=True)
    male_sales_amt=Column(BigInteger, nullable=True)
    female_sales_amt=Column(BigInteger, nullable=True)
    male_sales_cnt=Column(Integer, nullable=True)
    female_sales_cnt=Column(Integer, nullable=True)
    age10_sales_amt=Column(BigInteger, nullable=True)
    age20_sales_amt=Column(BigInteger, nullable=True)
    age30_sales_amt=Column(BigInteger, nullable=True)
    age40_sales_amt=Column(BigInteger, nullable=True)
    age50_sales_amt=Column(BigInteger, nullable=True)
    age60p_sales_amt=Column(BigInteger, nullable=True)
    age10_sales_cnt=Column(Integer, nullable=True)
    age20_sales_cnt=Column(Integer, nullable=True)
    age30_sales_cnt=Column(Integer, nullable=True)
    age40_sales_cnt=Column(Integer, nullable=True)
    age50_sales_cnt=Column(Integer, nullable=True)
    age60p_sales_cnt=Column(Integer, nullable=True)
# 5. TB_STORE_SUMMARY_BY_GU_STORE
class StoreSummaryByGu(Base):
    __tablename__ = "TB_STORE_SUMMARY_BY_GU_SERVICE"

    service_id=Column(BigInteger, primary_key=True, index=True )
    quarter_code=Column(Integer, nullable=True)
    district_code=Column(String(5), nullable=True)
    service_code=Column(String(8), nullable=True)
    total_store_cnt=Column(Integer, nullable=True)
    open_rate=Column(Numeric(5,2), nullable=True)
    close_rate=Column(Numeric(5,2), nullable=True)

# 6. TB_SALES_SUMMARY_BY_DONG_ATTR
class SalesSummaryByDong(Base):
    __tablename__ = "TB_SALES_SUMMARY_BY_DONG_ATTR"

    sales_id_dong=Column(BigInteger, primary_key=True, index=True )
    quarter_code =Column(Integer, nullable=False)
    dong_code=Column(String(8), nullable=False)
    service_code=Column(String(8), nullable=False)
    monthly_sales_amt=Column(BigInteger, nullable=True)
    monthly_sales_cnt=Column(Integer, nullable=True)
    mon_sales_amt=Column(BigInteger, nullable=True)
    tue_sales_amt=Column(BigInteger, nullable=True)
    wed_sales_amt=Column(BigInteger, nullable=True)
    thu_sales_amt=Column(BigInteger, nullable=True)
    fri_sales_amt=Column(BigInteger, nullable=True)
    sat_sales_amt=Column(BigInteger, nullable=True)
    sun_sales_amt=Column(BigInteger, nullable=True)
    mon_sales_cnt=Column(Integer, nullable=True)
    tue_sales_cnt=Column(Integer, nullable=True)
    wed_sales_cnt=Column(Integer, nullable=True)
    thu_sales_cnt=Column(Integer, nullable=True)
    fri_sales_cnt=Column(Integer, nullable=True)
    sat_sales_cnt=Column(Integer, nullable=True)
    sun_sales_cnt=Column(Integer, nullable=True)
    t0006_sales_amt=Column(BigInteger, nullable=True)
    t0611_sales_amt=Column(BigInteger, nullable=True)
    t1114_sales_amt=Column(BigInteger, nullable=True)
    t1417_sales_amt=Column(BigInteger, nullable=True)
    t1721_sales_amt=Column(BigInteger, nullable=True)
    t2124_sales_amt=Column(BigInteger, nullable=True)
    t0006_sales_cn=Column(Integer, nullable=True)
    t0611_sales_cnt=Column(Integer, nullable=True)
    t1114_sales_cnt=Column(Integer, nullable=True)
    t1417_sales_cnt=Column(Integer, nullable=True)
    t1721_sales_cnt=Column(Integer, nullable=True)
    t2124_sales_cnt=Column(Integer, nullable=True)
    male_sales_amt=Column(BigInteger, nullable=True)
    female_sales_amt=Column(BigInteger, nullable=True)
    male_sales_cnt=Column(Integer, nullable=True)
    female_sales_cnt=Column(Integer, nullable=True)
    age10_sales_amt=Column(BigInteger, nullable=True)
    age20_sales_amt=Column(BigInteger, nullable=True)
    age30_sales_amt=Column(BigInteger, nullable=True)
    age40_sales_amt=Column(BigInteger, nullable=True)
    age50_sales_amt=Column(BigInteger, nullable=True)
    age60p_sales_amt=Column(BigInteger, nullable=True)
    age10_sales_cnt=Column(Integer, nullable=True)
    age20_sales_cnt=Column(Integer, nullable=True)
    age30_sales_cnt=Column(Integer, nullable=True)
    age40_sales_cnt=Column(Integer, nullable=True)
    age50_sales_cnt=Column(Integer, nullable=True)
    age60p_sales_cnt=Column(Integer, nullable=True)

# 7. TB_STORE_SUMMARY_BY_DONG_SERVICE
class StoreSummaryByDong(Base):
    __tablename__ = "TB_STORE_SUMMARY_BY_DONG_SERVICE"

    store_dong_id=Column(BigInteger, primary_key=True, index=True )
    quarter_code=Column(Integer, nullable=False)
    dong_code=Column(String(8), nullable=False)
    service_code=Column(String(8), nullable=False)
    total_store_cnt=Column(Integer, nullable=False)
    general_store_cnt=Column(Integer, nullable=True)
    franchise_store_cnt=Column(Integer, nullable=True)
    open_rate=Column(Numeric(5,2), nullable=True)
    open_store_cnt=Column(Integer, nullable=True)
    close_rate=Column(Numeric(5,2), nullable=True)
    open_store_cnt=Column(Integer, nullable=True)