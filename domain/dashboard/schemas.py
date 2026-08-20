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