from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from db.database import get_db
from domain.dashboard import crud
from domain.dashboard.schemas import DashboardTotalSalesResponse

# API Router 지정 
router = APIRouter(
    prefix="/api/dashboard",
    tags=["dashboard"],
)

# 1. 분기별 추정매출액 조회 API
@router.get("/totalsales", response_model=DashboardTotalSalesResponse)
def read_dashboard_total_sales(
    districtName: str = Query(...),
    dongName: str | None = Query(None),
    quarter: int = Query(...),
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능

):
        total_sales = crud.get_dashboard_total_sales(
        db=db,
        district_name=districtName,
        dong_name=dongName,
        quarter=quarter,
        
    )
        return DashboardTotalSalesResponse(totalSales=total_sales)
  