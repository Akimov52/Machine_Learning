import os
from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

BASE_MODEL = "Helsinki-NLP/opus-mt-en-ru"
DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "models" / "final"
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH)))
MODEL_SOURCE = str(MODEL_PATH) if (MODEL_PATH / "config.json").is_file() else BASE_MODEL
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

tokenizer = AutoTokenizer.from_pretrained(MODEL_SOURCE)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_SOURCE).to(DEVICE)
model.eval()

app = FastAPI(title="Переводчик описаний гостиниц", version="1.0.0")


class TranslationRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000, description="Текст на английском языке")


@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health():
    return {"status": "ok", "device": str(DEVICE), "model": MODEL_SOURCE}


@app.post("/translate")
def translate(request: TranslationRequest):
    source_text = request.text.strip()
    if not source_text:
        raise HTTPException(status_code=422, detail="Введите английский текст.")

    inputs = tokenizer(
        source_text,
        return_tensors="pt",
        truncation=True,
        max_length=160,
    ).to(DEVICE)

    try:
        with torch.inference_mode():
            output_ids = model.generate(
                **inputs,
                num_beams=4,
                max_new_tokens=160,
            )
        translated_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail="Не удалось выполнить перевод.") from error

    return {
        "source": source_text,
        "translation": translated_text,
        "model": MODEL_SOURCE,
    }
