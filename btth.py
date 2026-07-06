from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {
        "code": "SUMMER25",
        "discount_rate": 0.15,
        "max_budget": 50000000,
        "is_active": True,
    },
    "WELCOME50": {
        "code": "WELCOME50",
        "discount_rate": 0.50,
        "max_budget": 10000000,
        "is_active": False,
    },
}


class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int
    is_active: bool


class PromoPublic(BaseModel):
    code: str
    discount_rate: float


def api_response(
    status_code: int,
    message: str,
    data=None,
    error=None,
    path: str = "",
):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path,
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    return api_response(
        status_code=exc.status_code,
        message="Failed",
        error=exc.detail,
        path=request.url.path,
    )


@app.get(
    "/promos/{code}",
    response_model=PromoPublic,
    status_code=status.HTTP_200_OK,
)
def get_promo(code: str):

    promo = promo_codes_db.get(code)

    if promo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại",
        )

    if promo["is_active"] is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng",
        )

    return PromoPublic(**promo)
