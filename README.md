<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=16324F&height=200&section=header&text=ClearView&fontSize=65&fontColor=ffffff" width="100%"/>

### AI 기반 피부질환 이미지 분석 및 상담 챗봇

AI-Based Skin Disease Classification & Consultation System

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)

</div>

## 📌 Project Overview

ClearView는 사용자가 업로드하거나 직접 촬영한 피부 이미지를
CNN 모델을 통해 분석하고, 분석 결과와 관련된 질환 정보를
AI 상담 챗봇을 통해 제공하는 웹 기반 시스템입니다.

이미지 분석부터 상담까지 하나의 웹페이지에서
연속적으로 이용할 수 있도록 구성하였습니다.

| 항목 | 내용 |
| :--- | :--- |
| 개발 기간 | 2025.04.01 ~ 2025.06.16 |
| 개발 인원 | 4명 |
| 담당 역할 | CNN 모델 학습, 웹페이지 구현 및 서비스 연동 |
| 리팩터링 | 2026.12 |

<br>

## 👩‍💻 My Role

### Initial Development

- 피부질환 이미지 데이터 수집 및 분류
- 이미지 데이터 전처리 및 라벨 구성
- CNN 모델 설계 및 학습
- HTML/CSS/JavaScript 기반 웹페이지 구현
- 웹캠 촬영 및 이미지 업로드 기능 구현
- AI 분석 결과 및 질환 설명 화면 연동

<br>

## 🛠️ Tech Stack

| Category | Technologies |
| :--- | :--- |
| Backend | Python, FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| AI / Deep Learning | TensorFlow, Keras, CNN |
| Data Processing | NumPy, Pillow |
| Generative AI | Gemini API |
| Initial Chatbot | Rasa |
| Version Control | Git, GitHub |

<br>

## 💻 Key Features

### 01. Main Page

피부 이미지 분석 및 AI 상담 서비스를 이용할 수 있는
웹 메인 화면입니다.

<p align="center">
  <img src="./readme_assets/main-page.png" width="90%"/>
</p>

<br>

### 02. Image Upload & Camera Capture

기기에 저장된 이미지를 업로드하거나 웹캠을 이용하여
피부 이미지를 직접 촬영할 수 있습니다.

<p align="center">
  <img src="./readme_assets/image-upload.gif" width="45%"/>
  <img src="./readme_assets/camera-capture.gif" width="45%"/>
</p>

<br>

### 03. AI Image Classification

CNN 모델을 통해 피부 이미지를 분석하고
예측 클래스와 모델 점수, 관련 질환 정보를 제공합니다.

<p align="center">
  <img src="./readme_assets/prediction-result.png" width="75%"/>
</p>

<br>

### 04. AI Consultation Chatbot

Gemini API 기반 상담 챗봇 '피피'를 통해
피부질환에 대한 일반적인 정보를 확인할 수 있습니다.

이미지 분석 결과를 챗봇에 전달하고 이전 대화 문맥을
유지하여 연속적인 질문과 답변을 지원합니다.

<p align="center">
  <img src="./readme_assets/chatbot-demo.gif" width="65%"/>
</p>

<br>

## 🏗️ System Architecture

```mermaid
flowchart TD
    U["User"]
    WEB["HTML / CSS / JavaScript"]
    API["FastAPI Server"]
    PRE["Image Preprocessing"]
    CNN["TensorFlow / Keras CNN"]
    RESULT["Prediction Result"]
    CHAT["Chat Interface"]
    CONTEXT["Analysis Context / Chat History"]
    GEMINI["Gemini API"]

    U --> WEB
    WEB -->|POST /predict| API
    API --> PRE --> CNN --> RESULT
    RESULT --> WEB
    RESULT -->|Session Storage| CHAT
    WEB --> CHAT
    CHAT -->|POST /chat| API
    API --> CONTEXT --> GEMINI
    GEMINI --> API
    API --> CHAT

    classDef core fill:#16324F,stroke:#16324F,color:#FFFFFF
    class API,CNN,GEMINI core
```

<br>

## 🧠 AI Model

피부 이미지의 시각적 특징을 추출하기 위해
Convolutional Neural Network(CNN)를 활용하였습니다.

```mermaid
flowchart TD
    A["Input Image (128 × 128 × 3)"]
    B["Rescaling (1/255)"]
    C["Conv2D × 2 / 64 Filters"]
    D["MaxPooling"]
    E["Conv2D × 2 / 128 Filters"]
    F["MaxPooling"]
    G["Conv2D × 2 / 256 Filters"]
    H["MaxPooling"]
    I["Conv2D × 2 / 512 Filters"]
    J["MaxPooling"]
    K["Flatten"]
    L["Dense 512 / Dropout 0.5"]
    M["Dense 256 / Dropout 0.3"]
    N["Softmax Classification"]

    A --> B --> C --> D --> E --> F
    F --> G --> H --> I --> J --> K
    K --> L --> M --> N
```

| Component | Description |
| :--- | :--- |
| Dataset | AI Hub 피부종양 이미지 합성 데이터 |
| Input Shape | 128 × 128 × 3 |
| Model | CNN |
| Optimizer | Adam |
| Learning Rate | 0.0001 |
| Loss Function | Categorical Crossentropy |
| Epochs | 40 |

<br>

## 🔌 API

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| GET | `/` | 메인 웹페이지 |
| POST | `/predict` | 피부 이미지 분석 |
| POST | `/chat` | AI 상담 및 대화 응답 |

<br>

## 📂 Project Structure

```text
ClearView/
├── main.py              # FastAPI 및 AI 서비스 연동
├── main.html            # 메인 및 이미지 분석 페이지
├── index.html           # 챗봇 페이지
├── chat.js              # 챗봇 API 및 대화 문맥 처리
├── chat.css             # 챗봇 스타일
├── phone.png            # 메인 화면 이미지
├── disease.png          # 피부질환 예시 이미지
├── acc.png              # 기존 모델 학습 결과 이미지
├── readme_assets/       # 프로젝트 시연 자료
├── requirements.txt    # Python 의존성
├── .env.example        # 환경변수 설정 예시
├── .gitignore
└── README.md
```

<br>

## 🚀 Getting Started

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Variables

`.env.example`을 참고하여 `.env` 파일을 생성합니다.

```dotenv
GEMINI_API_KEY=YOUR_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
MODEL_PATH=YOUR_MODEL_PATH
```

학습 모델은 대용량 파일로 인해 소스 코드와 별도로 관리합니다.

### Run Server

```bash
uvicorn main:app --reload
```

- Main Page: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs

<br>

> 본 프로젝트는 교육 및 연구 목적으로 개발되었으며,
> 실제 의료진의 진단이나 처방을 대체하지 않습니다.

<img src="https://capsule-render.vercel.app/api?type=waving&color=16324F&height=100&section=footer" width="100%"/>
