from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from text_analyzer import analyze_text


app = FastAPI(title="Text Analyzer")
PAGE = Path(__file__).with_name("index.html")
app.mount("/assets", StaticFiles(directory=PAGE.parent / "assets"), name="assets")


class AnalyzeRequest(BaseModel):
    text: str


class WordFrequency(BaseModel):
    word: str
    count: int


class Analysis(BaseModel):
    word_count: int
    character_count: int
    top_words: list[WordFrequency]


@app.get("/", response_class=FileResponse, include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(PAGE, media_type="text/html")


@app.post("/analyze")
def analyze(request: AnalyzeRequest) -> Analysis:
    word_count, character_count, frequencies = analyze_text(request.text)
    return Analysis(
        word_count=word_count,
        character_count=character_count,
        top_words=[WordFrequency(word=word, count=count) for word, count in frequencies],
    )
