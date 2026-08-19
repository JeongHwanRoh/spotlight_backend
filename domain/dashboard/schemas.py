from pydantic import BaseModel

# 1. 분기별 총 추정매출액 리턴타입: int
class DashboardTotalSalesResponse(BaseModel):
    totalSales: int