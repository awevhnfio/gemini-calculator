import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
app = FastAPI()
client = genai.Client()


# Pydantic 응답 구조 정의
class CalculationItem(BaseModel):
    original: float = Field(description="입력받은 원본 숫자")
    result: int = Field(description="원본 숫자에 1.7을 곱하고 반올림한 결과")


class MultiCalculatorResult(BaseModel):
    items: list[CalculationItem]


SYSTEM_INSTRUCTION = """
너는 줄바꿈으로 구분된 여러 숫자를 계산하는 계산기다.
입력된 각 숫자에 1.7을 곱한 뒤, 소수점 첫째 자리에서 반올림하여 입력 순서 그대로 반환해라.
"""


class RequestBody(BaseModel):
    text: str


@app.post("/api/calculate")
def calculate(body: RequestBody):
    if not body.text.strip():
        return {"result": ""}

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=body.text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=MultiCalculatorResult,
                temperature=0.0,
            ),
        )
        parsed: MultiCalculatorResult = response.parsed
        results = [str(item.result) for item in parsed.items]
        return {"result": "\n".join(results)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/", response_class=HTMLResponse)
def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()