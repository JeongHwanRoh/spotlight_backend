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
    # Pydantic 응답 모델과 프런트 타입에서 쓰는 camelCase 키로 변환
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
    # Pydantic 응답 모델과 프런트 타입에서 쓰는 camelCase 키로 변환
    return {
        "monSalesAmount": int(row.mon_sales_amount or 0),
        "tueSalesAmount": int(row.tue_sales_amount or 0),
        "wedSalesAmount": int(row.wed_sales_amount or 0),
        "thuSalesAmount": int(row.thu_sales_amount or 0),
        "friSalesAmount": int(row.fri_sales_amount or 0),
        "satSalesAmount": int(row.sat_sales_amount or 0),
        "sunSalesAmount": int(row.sun_sales_amount or 0),
    }


# 4. 시간대별 매출액 분포
def get_dashboard_times_sales(
    db: Session,
    district_name: str,
    service_code: str | None,
    dong_name: str | None,
    quarter: int, 
)-> dict:
    time_columns_by_dong = [
        SalesSummaryByDong.t0006_sales_amt,
        SalesSummaryByDong.t0611_sales_amt,
        SalesSummaryByDong.t1114_sales_amt,
        SalesSummaryByDong.t1417_sales_amt,
        SalesSummaryByDong.t1721_sales_amt,
        SalesSummaryByDong.t2124_sales_amt,
    ]
    time_columns_by_gu = [
        SalesSummaryByGu.t0006_sales_amt,
        SalesSummaryByGu.t0611_sales_amt,
        SalesSummaryByGu.t1114_sales_amt,
        SalesSummaryByGu.t1417_sales_amt,
        SalesSummaryByGu.t1721_sales_amt,
        SalesSummaryByGu.t2124_sales_amt,
    ]

    # 행정동이 있는 경우 -> 행정동 기준 시간대별 매출액 산출
    if dong_name:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        time_columns_by_dong,
                        [
                            "t0006_sales_amt",
                            "t0611_sales_amt",
                            "t1114_sales_amt",
                            "t1417_sales_amt",
                            "t1721_sales_amt",
                            "t2124_sales_amt",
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

    # 행정동이 없는 경우 -> 자치구 기준 시간대별 매출액 산출
    else:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        time_columns_by_gu,
                        [
                             "t0006_sales_amt",
                             "t0611_sales_amt",
                             "t1114_sales_amt",
                             "t1417_sales_amt",
                             "t1721_sales_amt",
                             "t2124_sales_amt",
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
    # Pydantic 응답 모델과 프런트 타입에서 쓰는 camelCase 키로 변환
    return {
        "t0006SalesAmount": int(row.t0006_sales_amt or 0),
        "t0611SalesAmount": int(row.t0611_sales_amt or 0),
        "t1114SalesAmount": int(row.t1114_sales_amt or 0),
        "t1417SalesAmount": int(row.t1417_sales_amt or 0),
        "t1721SalesAmount": int(row.t1721_sales_amt or 0),
        "t2124SalesAmount": int(row.t2124_sales_amt or 0),
    }

# 5. 연령대별 매출액 분포
def get_dashboard_age_sales(
    db: Session,
    district_name: str,
    service_code: str | None,
    dong_name: str | None,
    quarter: int,
)-> dict:
    age_columns_by_dong = [
        SalesSummaryByDong.age10_sales_amt,
        SalesSummaryByDong.age20_sales_amt,
        SalesSummaryByDong.age30_sales_amt,
        SalesSummaryByDong.age40_sales_amt,
        SalesSummaryByDong.age50_sales_amt,
        SalesSummaryByDong.age60p_sales_amt,
    ]
    age_columns_by_gu = [
        SalesSummaryByGu.age10_sales_amt,
        SalesSummaryByGu.age20_sales_amt,
        SalesSummaryByGu.age30_sales_amt,
        SalesSummaryByGu.age40_sales_amt,
        SalesSummaryByGu.age50_sales_amt,
        SalesSummaryByGu.age60p_sales_amt,
    ]

    # 행정동이 있는 경우 -> 행정동 기준 연령대별 매출액 산출
    if dong_name:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        age_columns_by_dong,
                        [
                            "age10_sales_amt",
                            "age20_sales_amt",
                            "age30_sales_amt",
                            "age40_sales_amt",
                            "age50_sales_amt",
                            "age60p_sales_amt",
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

    # 행정동이 없는 경우 -> 자치구 기준 연령대별 매출액 산출
    else:
        stmt = (
            select(
                *[
                    func.coalesce(func.sum(column), 0).label(label)
                    for column, label in zip(
                        age_columns_by_gu,
                        [
                            "age10_sales_amt",
                            "age20_sales_amt",
                            "age30_sales_amt",
                            "age40_sales_amt",
                            "age50_sales_amt",
                            "age60p_sales_amt",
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
    # Pydantic 응답 모델과 프런트 타입에서 쓰는 camelCase 키로 변환
    return {
        "age10SalesAmount": int(row.age10_sales_amt or 0),
        "age20SalesAmount": int(row.age20_sales_amt or 0),
        "age30SalesAmount": int(row.age30_sales_amt or 0),
        "age40SalesAmount": int(row.age40_sales_amt or 0),
        "age50SalesAmount": int(row.age50_sales_amt or 0),
        "age60pSalesAmount": int(row.age60p_sales_amt or 0),
    }

# 6. 사이드바 TOP5 업종 조회(분기별/시간대별/연령대별 공통) - 업종명, 총매출액, 전체점포수, 개업률, 폐업률
# 랭킹 기준(ranking_basis)에 따라 정렬/집계에 쓸 매출 컬럼만 바꾸고, 나머지 조인 구조는 동일하게 재사용한다.
_SIDEBAR_TIME_COLUMNS_BY_GU = {
    "t0006": SalesSummaryByGu.t0006_sales_amt,
    "t0611": SalesSummaryByGu.t0611_sales_amt,
    "t1114": SalesSummaryByGu.t1114_sales_amt,
    "t1417": SalesSummaryByGu.t1417_sales_amt,
    "t1721": SalesSummaryByGu.t1721_sales_amt,
    "t2124": SalesSummaryByGu.t2124_sales_amt,
}
_SIDEBAR_TIME_COLUMNS_BY_DONG = {
    "t0006": SalesSummaryByDong.t0006_sales_amt,
    "t0611": SalesSummaryByDong.t0611_sales_amt,
    "t1114": SalesSummaryByDong.t1114_sales_amt,
    "t1417": SalesSummaryByDong.t1417_sales_amt,
    "t1721": SalesSummaryByDong.t1721_sales_amt,
    "t2124": SalesSummaryByDong.t2124_sales_amt,
}
_SIDEBAR_AGE_COLUMNS_BY_GU = {
    "age10": SalesSummaryByGu.age10_sales_amt,
    "age20": SalesSummaryByGu.age20_sales_amt,
    "age30": SalesSummaryByGu.age30_sales_amt,
    "age40": SalesSummaryByGu.age40_sales_amt,
    "age50": SalesSummaryByGu.age50_sales_amt,
    "age60p": SalesSummaryByGu.age60p_sales_amt,
}
_SIDEBAR_AGE_COLUMNS_BY_DONG = {
    "age10": SalesSummaryByDong.age10_sales_amt,
    "age20": SalesSummaryByDong.age20_sales_amt,
    "age30": SalesSummaryByDong.age30_sales_amt,
    "age40": SalesSummaryByDong.age40_sales_amt,
    "age50": SalesSummaryByDong.age50_sales_amt,
    "age60p": SalesSummaryByDong.age60p_sales_amt,
}

def get_sidebar_service_rank(
    db: Session,
    district_name: str,
    dong_name: str | None,
    quarter: int,
    ranking_basis: str,  # "quarter" | "time" | "age"
    time_code: str | None,
    age_code: str | None,
) -> list[dict]:
    # 행정동이 있는 경우 -> 행정동 기준 TOP5 업종 + 점포현황 조회
    if dong_name:
        if ranking_basis == "time":
            if time_code not in _SIDEBAR_TIME_COLUMNS_BY_DONG:
                raise ValueError(f"invalid timeCode: {time_code}")
            sales_column = _SIDEBAR_TIME_COLUMNS_BY_DONG[time_code]
        elif ranking_basis == "age":
            if age_code not in _SIDEBAR_AGE_COLUMNS_BY_DONG:
                raise ValueError(f"invalid ageCode: {age_code}")
            sales_column = _SIDEBAR_AGE_COLUMNS_BY_DONG[age_code]
        else:
            sales_column = SalesSummaryByDong.monthly_sales_amt

        # 1) 행정동 + 분기 조건으로 매출 TOP5 업종코드만 먼저 추출
        top5_subquery = (
            select(
                SalesSummaryByDong.dong_code.label("dong_code"),
                SalesSummaryByDong.service_code.label("service_code"),
                func.coalesce(sales_column, 0).label("sales_amount"),
            )
            .join(Dong, SalesSummaryByDong.dong_code == Dong.dong_code)
            .where(Dong.dong_name == dong_name)
            .where(SalesSummaryByDong.quarter_code == quarter)
            .order_by(func.coalesce(sales_column, 0).desc())
            .limit(5)
            .subquery()
        )

        # 2) 업종명 + 점포 요약(개업률/폐업률/전체점포수) 조인
        stmt = (
            select(
                Service.service_code.label("service_code"),
                Service.Service_name.label("service_name"),
                top5_subquery.c.sales_amount.label("sales_amount"),
                StoreSummaryByDong.total_store_cnt.label("total_store_cnt"),
                StoreSummaryByDong.open_rate.label("open_rate"),
                StoreSummaryByDong.close_rate.label("close_rate"),
            )
            .select_from(top5_subquery)
            .join(Service, top5_subquery.c.service_code == Service.service_code)
            .join(
                StoreSummaryByDong,
                (StoreSummaryByDong.service_code == top5_subquery.c.service_code)
                & (StoreSummaryByDong.dong_code == top5_subquery.c.dong_code)
                & (StoreSummaryByDong.quarter_code == quarter),
            )
            .order_by(top5_subquery.c.sales_amount.desc())
        )

    # 행정동이 없는 경우 -> 자치구 기준 TOP5 업종 + 점포현황 조회
    else:
        if ranking_basis == "time":
            if time_code not in _SIDEBAR_TIME_COLUMNS_BY_GU:
                raise ValueError(f"invalid timeCode: {time_code}")
            sales_column = _SIDEBAR_TIME_COLUMNS_BY_GU[time_code]
        elif ranking_basis == "age":
            if age_code not in _SIDEBAR_AGE_COLUMNS_BY_GU:
                raise ValueError(f"invalid ageCode: {age_code}")
            sales_column = _SIDEBAR_AGE_COLUMNS_BY_GU[age_code]
        else:
            sales_column = SalesSummaryByGu.monthly_sales_amt

        top5_subquery = (
            select(
                SalesSummaryByGu.district_code.label("district_code"),
                SalesSummaryByGu.service_code.label("service_code"),
                func.coalesce(sales_column, 0).label("sales_amount"),
            )
            .join(District, SalesSummaryByGu.district_code == District.district_code)
            .where(District.district_name == district_name)
            .where(SalesSummaryByGu.quarter_code == quarter)
            .order_by(func.coalesce(sales_column, 0).desc())
            .limit(5)
            .subquery()
        )

        stmt = (
            select(
                Service.service_code.label("service_code"),
                Service.Service_name.label("service_name"),
                top5_subquery.c.sales_amount.label("sales_amount"),
                StoreSummaryByGu.total_store_cnt.label("total_store_cnt"),
                StoreSummaryByGu.open_rate.label("open_rate"),
                StoreSummaryByGu.close_rate.label("close_rate"),
            )
            .select_from(top5_subquery)
            .join(Service, top5_subquery.c.service_code == Service.service_code)
            .join(
                StoreSummaryByGu,
                (StoreSummaryByGu.service_code == top5_subquery.c.service_code)
                & (StoreSummaryByGu.district_code == top5_subquery.c.district_code)
                & (StoreSummaryByGu.quarter_code == quarter),
            )
            .order_by(top5_subquery.c.sales_amount.desc())
        )

    rows = db.execute(stmt).all()
    # Pydantic 응답 모델과 프런트 타입에서 쓰는 camelCase 키로 변환
    return [
        {
            "serviceCode": row.service_code,
            "serviceName": row.service_name,
            "salesAmount": int(row.sales_amount or 0),
            "totalStoreCnt": int(row.total_store_cnt or 0),
            "openRate": float(row.open_rate or 0),
            "closeRate": float(row.close_rate or 0),
        }
        for row in rows
    ]