from pydantic import BaseModel

# 1. 분기별 총 추정매출액 리턴타입: int
class DashboardTotalSalesResponse(BaseModel):
    totalSales: int

# 2. 총 추정매출액 TOP5 업종 리턴타입: list
# list 내에는 아래 3개 변수가 포함되어서 리턴된다.
class DashboardServiceSalesRankItem(BaseModel):
    serviceCode: str
    serviceName: str
    salesAmount: int


class DashboardServiceSalesRankResponse(BaseModel):
    serviceSalesRanks: list[DashboardServiceSalesRankItem]

# 3. 요일별 매출액 분포 리턴타입: int(여러 개 int를 가진 한 행)
class DashboardWeekdaySalesItem(BaseModel):
    monSalesAmount: int
    tueSalesAmount: int
    wedSalesAmount: int
    thuSalesAmount: int
    friSalesAmount: int
    satSalesAmount: int
    sunSalesAmount: int
class DashboardWeekdaySalesResponse(BaseModel):
    weekdaySales:DashboardWeekdaySalesItem

# 4. 시간대별 매출액 분포 리턴타입: int(여러 개 int를 가진 한 행)
class DashboardTimeSalesItem(BaseModel):
    t0006SalesAmount: int;
    t0611SalesAmount: int;
    t1114SalesAmount: int;
    t1417SalesAmount: int;
    t1721SalesAmount: int;
    t2124SalesAmount: int;
class DashboardTimeSalesResponse(BaseModel):
    timeSales: DashboardTimeSalesItem

# 5. 연령대별 매출액 분포 리턴타입: int(여러 개 int를 가진 한 행)
class DashboardAgeSalesItem(BaseModel):
    age10SalesAmount: int;
    age20SalesAmount: int;
    age30SalesAmount: int;
    age40SalesAmount: int;
    age50SalesAmount: int;
    age60pSalesAmount: int;
class DashboardAgeSalesResponse(BaseModel):
    ageSales: DashboardAgeSalesItem

# 6. 사이드바 TOP5 업종 조회 리턴타입: list(분기별/시간대별/연령대별 공통)
class SidebarServiceRankItem(BaseModel):
    serviceCode: str
    serviceName: str
    salesAmount: int
    totalStoreCnt: int
    openRate: float
    closeRate: float

class SidebarServiceRankResponse(BaseModel):
    sidebarServiceRanks: list[SidebarServiceRankItem]