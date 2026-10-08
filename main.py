from fastapi import FastAPI
from pydantic import BaseModel

from ledger import load_orders, load_rates, get_current_orders
from query_engine import answer_question


app = FastAPI()

orders = get_current_orders(load_orders())
rates = load_rates()


class QuestionRequest(BaseModel):
    question: str


@app.post("/")
def ask_question(request: QuestionRequest):
    answer = answer_question(
        request.question,
        orders,
        rates,
    )

    return {
        "answer": answer
    }