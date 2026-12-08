import logging
import os
from pathlib import Path
from typing import List, Literal, Optional

import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from google import genai
from google.genai import types
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field
import tensorflow as tf

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = os.getenv("MODEL_PATH", "skinModel+normal99.keras")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"

ALLOWED_STATIC_FILES = {
    "main.html",
    "index.html",
    "chat.css",
    "chat.js",
    "phone.png",
    "acc.png",
    "disease.png",
}

app = FastAPI(title="ClearView Skin Analysis & Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _resolve_model_path(raw_path: str) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else BASE_DIR / path


model = tf.keras.models.load_model(_resolve_model_path(MODEL_PATH))

# 모델 첫 은닉층의 Rescaling(1/255) 내장 여부 확인 (중복 정규화 방지)
HAS_INTERNAL_RESCALING = any(
    isinstance(layer, tf.keras.layers.Rescaling) for layer in model.layers
)
logger.info(
    "Loaded model=%s output_units=%s internal_rescaling=%s",
    MODEL_PATH,
    model.output_shape[-1],
    HAS_INTERNAL_RESCALING,
)

class_names = [
    "정상",
    "비립종",
    "보웬병",
    "광선각화증",
    "기저세포암",
    "혈관종",
    "악성흑색종",
    "흑색점",
    "화농육아종",
    "멜라닌세포모반",
    "편평세포암",
    "피지샘증식증",
    "피부섬유종",
    "표피낭종",
    "사마귀",
    "지루각화증",
]


def _get_class_name(index: int) -> str:
    if 0 <= index < len(class_names):
        return class_names[index]
    return f"class_{index}"


def preprocess_image(file) -> np.ndarray:
    """Resize image to 128x128 RGB in 0..255 float32 scale (model has internal Rescaling)."""
    try:
        img = Image.open(file).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status_code=400, detail="유효한 이미지 파일이 아닙니다.") from exc

    img = img.resize((128, 128))
    img_array = tf.keras.utils.img_to_array(img).astype("float32")
    if not HAS_INTERNAL_RESCALING:
        img_array = img_array / 255.0
    return np.expand_dims(img_array, axis=0)


class PredictionItem(BaseModel):
    class_name: str = Field(..., alias="class", max_length=100)
    confidence: float = Field(..., ge=0.0, le=1.0)

    model_config = {"populate_by_name": True}


class AnalysisContext(BaseModel):
    top_classes: List[PredictionItem] = Field(default_factory=list, max_length=5)
    message: Optional[str] = Field(default=None, max_length=500)


class ChatTurn(BaseModel):
    role: Literal["user", "model"]
    text: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: List[ChatTurn] = Field(default_factory=list, max_length=20)
    analysis_context: Optional[AnalysisContext] = None


SYSTEM_INSTRUCTION = """당신은 ClearView의 피부질환 상담 챗봇 '피피'입니다.
다음 원칙을 반드시 지켜 친절한 한국어 존댓말로 답변하세요.
1. 일반적인 피부질환 정보(정의, 흔한 증상, 일반적 원인, 주의사항, 생활 관리 방법)만 안내합니다.
2. 사용자의 상태를 확정적으로 진단("~입니다", "확실합니다", "진단됩니다" 등)하는 표현을 절대 사용하지 마세요.
3. 특정 의약품 처방, 복용량 지시, 자가 시술 또는 검증되지 않은 민간요법을 권유하지 마세요.
4. 이미지 분석 결과가 함께 전달된 경우, 이는 AI 모델의 참고용 예측 결과일 뿐 의학적 진단이 아님을 전제로 설명하세요.
5. 정확한 진단과 치료를 위해 피부과 전문의와 상담할 것을 안내하세요. 크기나 색상의 급격한 변화, 출혈, 궤양 등 위험 징후가 언급되면 조속한 내원을 권고하세요.
"""


def _build_chat_contents(req: ChatRequest) -> List[types.Content]:
    contents: List[types.Content] = []

    if req.analysis_context and req.analysis_context.top_classes:
        summary_lines = [
            f"- {item.class_name}: {item.confidence * 100:.2f}%"
            for item in req.analysis_context.top_classes
        ]
        context_text = (
            "[참고용 AI 이미지 분석 결과 - 확정 진단 아님]\n"
            + "\n".join(summary_lines)
        )
        if req.analysis_context.message:
            context_text += f"\n안내 메시지: {req.analysis_context.message}"
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=context_text)],
            )
        )
        contents.append(
            types.Content(
                role="model",
                parts=[
                    types.Part.from_text(
                        text="참고용 이미지 분석 결과를 확인했습니다. 해당 결과와 관련된 일반적인 피부질환 정보를 안내해 드릴게요."
                    )
                ],
            )
        )

    for turn in req.history[-12:]:
        contents.append(
            types.Content(
                role=turn.role,
                parts=[types.Part.from_text(text=turn.text)],
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=req.message.strip())],
        )
    )
    return contents


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    processed = preprocess_image(file.file)
    raw_pred = model.predict(processed, verbose=0)[0]

    logger.info("예측 전체 확률:")
    for i, p in enumerate(raw_pred):
        logger.info("%s: %.4f", _get_class_name(i), p)

    max_prob_idx = int(np.argmax(raw_pred))
    max_prob = float(raw_pred[max_prob_idx])
    top_label = _get_class_name(max_prob_idx)

    if max_prob >= 0.90:
        return {
            "top_classes": [
                {
                    "class": top_label,
                    "confidence": max_prob,
                }
            ],
            "message": f"{top_label}일 확률이 {max_prob:.1%}입니다.",
        }

    top3_idx = np.argsort(raw_pred)[-3:][::-1]
    top3 = [
        {
            "class": _get_class_name(int(i)),
            "confidence": float(raw_pred[i]),
        }
        for i in top3_idx
    ]
    return {
        "top_classes": top3,
        "message": "확실한 진단을 위해서는 전문의와 상담이 필요합니다.",
    }


@app.post("/chat")
async def chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY", "").strip() or GEMINI_API_KEY
    model_name = os.getenv("GEMINI_MODEL", "").strip() or GEMINI_MODEL

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY 환경변수가 설정되지 않았습니다.",
        )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=_build_chat_contents(req),
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.4,
            ),
        )
        reply_text = (response.text or "").strip()
        if not reply_text:
            reply_text = "죄송합니다. 현재 응답을 생성하지 못했습니다. 잠시 후 다시 질문해 주세요."
        return {"reply": reply_text}
    except Exception as exc:
        logger.exception("Gemini API 호출 실패")
        raise HTTPException(
            status_code=502,
            detail=f"챗봇 응답 생성 중 오류가 발생했습니다: {exc}",
        ) from exc


@app.get("/")
async def serve_root():
    return FileResponse(BASE_DIR / "main.html")


@app.get("/{filename}")
async def serve_frontend_asset(filename: str):
    if filename not in ALLOWED_STATIC_FILES:
        raise HTTPException(status_code=404, detail="Not Found")
    file_path = BASE_DIR / filename
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Not Found")
    return FileResponse(file_path)
