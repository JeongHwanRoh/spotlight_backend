from sqlalchemy import func, select
from sqlalchemy.orm import Session

# model에서 필요한 모델 객체 가져오기 
from domain.dashboard.models import (
    District, # TB_DISTRICT
    Dong,  # TB_DONG
    SalesSummaryByGu,  # TB_SALES_SUMMARY_BY_GU_ATTR
    SalesSummaryByDong, # TB_SALES_SUMMARY_BY_DONG_ATTR
    Service, # TB_SERVICE
    StoreSummaryByGu,  # TB_STORE_SUMMARY_BY_GU_SERVICE
    StoreSummaryByDong, # TB_STORE_SUMMARY_BY_DONG_SERVICE

)

# 1. 분기별 총 추정 매출액 산정 
def get_dashboard_total_sales(
    db: Session,
    district_name: str,
    dong_name: str | None, # dong_name(행정동)은 null일 수도 있음
    quarter: int,
) -> int:
    # 행정동이 있는 경우 -> 행정동 기준 총매출액 산출
    if dong_name:
        stmt = (
            select(func.coalesce(func.sum(SalesSummaryByDong.monthly_sales_amt), 0))
            .join(Dong, SalesSummaryByDong.dong_code == Dong.dong_code)
            .where(Dong.dong_name == dong_name)
            .where(SalesSummaryByDong.quarter_code == quarter)
        )
    # 행정동이 없는 경우 -> 자치구 기준 총매출액 산출
    else:
        stmt = (
            select(func.coalesce(func.sum(SalesSummaryByGu.monthly_sales_amt), 0))
            .join(District, SalesSummaryByGu.district_code == District.district_code)
            .where(District.district_name == district_name)
            .where(SalesSummaryByGu.quarter_code == quarter)
        )
    # scalar_one() : SQLAlchemy 쿼리 결과에서 정확히 하나 값을 가져올 때 사용
    # all() 또는 scalars().all(): 여러 행을 가져올 때 사용
    return int(db.execute(stmt).scalar_one())

# 2. 총 추정매출액 TOP5 업종 조회
def get_dashboard_service_sales_rank(
    db: Session,
    district_name: str,
    dong_name: str | None,
    quarter: int,
) -> list[dict]:
    # 행정동이 있는 경우 -> 행정동 기준 TOP5 업종 조회
    if dong_name:
        stmt = (
            select(
                SalesSummaryByDong.service_code.label("service_code"),
                Service.Service_name.label("service_name"),
                func.coalesce(SalesSummaryByDong.monthly_sales_amt, 0).label("sales_amount"),
            )
            .join(Service, SalesSummaryByDong.service_code == Service.service_code)
            .join(Dong, SalesSummaryByDong.dong_code == Dong.dong_code)
            .where(Dong.dong_name == dong_name)
            .where(SalesSummaryByDong.quarter_code == quarter)
            .order_by(func.coalesce(SalesSummaryByDong.monthly_sales_amt, 0).desc())
            .limit(5)
        )
    # 행정동이 없는 경우 -> 자치구 기준 TOP5 업종 조회
    else:
        stmt = (
            select(
                SalesSummaryByGu.service_code.label("service_code"),
                Service.Service_name.label("service_name"),
                func.coalesce(SalesSummaryByGu.monthly_sales_amt, 0).label("sales_amount"),
            )
            .join(Service, SalesSummaryByGu.service_code == Service.service_code)
            .join(District, SalesSummaryByGu.district_code == District.district_code)
            .where(District.district_name == district_name)
            .where(SalesSummaryByGu.quarter_code == quarter)
            .order_by(func.coalesce(SalesSummaryByGu.monthly_sales_amt, 0).desc())
            .limit(5)
        )

    rows = db.execute(stmt).all()
    return [
        {
            "serviceCode": row.service_code,
            "serviceName": row.service_name,
            "salesAmount": int(row.sales_amount or 0),
        }
        for row in rows
    ]

# 3. 요일별 매출액 분포
def get_dashboard_weekdays_sales(
    db: Session,
    district_name: str,
    service_code: str | None,
    dong_name: str | None,
    quarter: int, 
)-> dict:
    weekday_columns_by_dong = [
        SalesSummaryByDong.mon_sales_amt,
        SalesSummaryByDong.tue_sales_amt,
        SalesSummaryByDong.wed_sales_amt,
        SalesSummaryByDong.thu_sales_amt,
        SalesSummaryByDong.fri_sales_amt,
        SalesSummaryByDong.sat_sales_amt,
        SalesSummaryByDong.sun_sales_amt,
    ]
    weekday_columns_by_gu = [
        SalesSummaryByGu.mon_sales_amt,
        SalesSummaryByGu.tue_sales_amt,
        SalesSummaryByGu.wed_sales_amt,
        SalesSummaryByGu.thu_sales_amt,
        SalesSummaryByGu.fri_sales_amt,
        SalesSummaryByGu.sat_sales_amt,
        SalesSummaryByGu.sun_sales_amt,
    ]

    # 행정동이 있는 경우 -> 행정동 기준 요일별 매출액 산출
    if dong_name:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        weekday_columns_by_dong,
                        [
                            "mon_sales_amount",
                            "tue_sales_amount",
                            "wed_sales_amount",
                            "thu_sales_amount",
                            "fri_sales_amount",
                            "sat_sales_amount",
                            "sun_sales_amount",
                        ],
                    )
                ]
            )
            .join(Dong, SalesSummaryByDong.dong_code == Dong.dong_code)
            .where(Dong.dong_name == dong_name)
            .where(SalesSummaryByDong.quarter_code == quarter)
        )
        if service_code:
            stmt = stmt.where(SalesSummaryByDong.service_code == service_code)

    # 행정동이 없는 경우 -> 자치구 기준 요일별 매출액 산출
    else:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        weekday_columns_by_gu,
                        [
                            "mon_sales_amount",
                            "tue_sales_amount",
                            "wed_sales_amount",
                            "thu_sales_amount",
                            "fri_sales_amount",
                            "sat_sales_amount",
                            "sun_sales_amount",
                        ],
                    )
                ]
            )
            .join(District, SalesSummaryByGu.district_code == District.district_code)
            .where(District.district_name == district_name)
            .where(SalesSummaryByGu.quarter_code == quarter)
        )
        if service_code:
            stmt = stmt.where(SalesSummaryByGu.service_code == service_code)

    row = db.execute(stmt).one()
    return {
        "monSalesAmount": int(row.mon_sales_amount or 0),
        "tueSalesAmount": int(row.tue_sales_amount or 0),
        "wedSalesAmount": int(row.wed_sales_amount or 0),
        "thuSalesAmount": int(row.thu_sales_amount or 0),
        "friSalesAmount": int(row.fri_sales_amount or 0),
        "satSalesAmount": int(row.sat_sales_amount or 0),
        "sunSalesAmount": int(row.sun_sales_amount or 0),
    }
