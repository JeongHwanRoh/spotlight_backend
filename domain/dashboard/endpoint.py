from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from db.database import get_db
from domain.dashboard import crud
from domain.dashboard.schemas import DashboardServiceSalesRankResponse, DashboardTotalSalesResponse,DashboardWeekdaySalesResponse,DashboardTimeSalesResponse,DashboardAgeSalesResponse, SidebarServiceRankResponse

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

# 2. 총 추정매출액 TOP5 업종 조회 API
@router.get("/topFiveServiceBySales", response_model=DashboardServiceSalesRankResponse)
def read_dashboard_service_sales_rank(
    districtName: str = Query(...),
    dongName: str | None = Query(None),
    quarter: int = Query(...),
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능
):
        service_sales_ranks = crud.get_dashboard_service_sales_rank(
        db=db,
        district_name=districtName,
        dong_name=dongName,
        quarter=quarter,
    )
        return DashboardServiceSalesRankResponse(serviceSalesRanks=service_sales_ranks)

# 3. 요일별 매출액 분포 조회 API
@router.get("/weekdaySales", response_model=DashboardWeekdaySalesResponse)
def read_dashboard_weekdays_sales(
    districtName: str = Query(...),
    serviceCode: str | None=Query(None),
    dongName: str | None = Query(None),
    quarter: int = Query(...),   
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능
):
        weekdays_sales=crud.get_dashboard_weekdays_sales(
                db=db,
                district_name=districtName,
                service_code=serviceCode,
                dong_name=dongName,
                quarter=quarter,
        )
        return DashboardWeekdaySalesResponse(weekdaySales=weekdays_sales)

# 4. 시간대별 매출액 분포 조회 API
@router.get("/timeSales", response_model=DashboardTimeSalesResponse)
def read_dashboard_time_sales(
    districtName: str = Query(...),
    serviceCode: str | None=Query(None),
    dongName: str | None = Query(None),
    quarter: int = Query(...),   
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능   
):
        time_sales=crud.get_dashboard_times_sales(
                db=db,
                district_name=districtName,
                service_code=serviceCode,
                dong_name=dongName,
                quarter=quarter,

        )
        return DashboardTimeSalesResponse(timeSales=time_sales)

# 5. 연령대별 매출액 분포 조회 API
@router.get("/ageSales", response_model=DashboardAgeSalesResponse)
def read_dashboard_age_sales(
    districtName: str = Query(...),
    serviceCode: str | None=Query(None),
    dongName: str | None = Query(None),
    quarter: int = Query(...),
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능
):
        age_sales=crud.get_dashboard_age_sales(
            db=db,
            district_name=districtName,
            service_code=serviceCode,
            dong_name=dongName,
            quarter=quarter,

        )
        return DashboardAgeSalesResponse(ageSales=age_sales)

# 6. 사이드바 TOP5 업종 조회 API (분기별/시간대별/연령대별 공통)
@router.get("/sidebarServiceRank", response_model=SidebarServiceRankResponse)
def read_sidebar_service_rank(
    districtName: str = Query(...),
    dongName: str | None = Query(None),
    quarter: int = Query(...),
    rankingBasis: Literal["quarter", "time", "age"] = Query(...),
    timeCode: str | None = Query(None),
    ageCode: str | None = Query(None),
    db: Session = Depends(get_db), # DB 세션을 API 엔드포인트에 자동 주입하는 기능
):
        if rankingBasis == "time" and not timeCode:
            raise HTTPException(status_code=400, detail="rankingBasis가 'time'이면 timeCode가 필요합니다.")
        if rankingBasis == "age" and not ageCode:
            raise HTTPException(status_code=400, detail="rankingBasis가 'age'이면 ageCode가 필요합니다.")

        try:
            sidebar_service_ranks = crud.get_sidebar_service_rank(
                db=db,
                district_name=districtName,
                dong_name=dongName,
                quarter=quarter,
                ranking_basis=rankingBasis,
                time_code=timeCode,
                age_code=ageCode,
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        return SidebarServiceRankResponse(sidebarServiceRanks=sidebar_service_ranks)