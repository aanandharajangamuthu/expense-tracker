
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.routers.auth import router as auth_router
from app.routers.accounts import router as accounts_router
from app.routers.categories import router as categories_router
from app.routers.transactions import router as transactions_router
from app.routers.budgets import router as budgets_router
from app.routers.recurring_transactions import router as recurring_transactions 
from app.routers.reports import router as reports

app = FastAPI(title="Expense Tracker API")

app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(categories_router)
app.include_router(transactions_router)
app.include_router(budgets_router)
app.include_router(recurring_transactions)
app.include_router(reports)


@app.get("/")
def home():
    return {"message": "Expense Tracker API is running"}


@app.get("/db-check")
def database_check(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(text("SELECT 1")).scalar_one()
    return {"database": "connected", "result": result}
