# 하이브리드 광고 플랫폼

광고, 추천, 검색 기능을 하나의 흐름으로 운영할 수 있도록 만든 Python + Vue 기반 하이브리드 플랫폼입니다.

## 프로젝트 구성

- `backend/`: FastAPI 기반 API 서버
- `frontend/`: Vue 3 + Vite 기반 웹 콘솔
- `supabase/`: Supabase SQL 스키마 !

## 현재 방향

- 데이터베이스: Supabase
- 동작 방식: 로그인 없이 각자 로컬 PC에서 실행
- 사용 목적: 광고 운영, 추천 정책 관리, 검색 문서 관리, 시뮬레이션, 업로드, 로그 추적

## 주요 기능

- 광고, 추천, 검색 통합 API
- 성과 비교와 요약이 가능한 대시보드
- 캠페인 생성, 상태 변경, 운영 관리
- 추천 정책 저장
- 운영 판단 재계산
- 시나리오 시뮬레이션
- Excel 업로드
  - 캠페인 업로드
  - 검색 문서 업로드
- 검색 문서 등록 및 삭제
- 운영 로그 기록
- 다중 페이지 웹 콘솔
  - 대시보드
  - 운영 관리
  - 데이터 스튜디오

## Supabase 설정

1. Supabase 프로젝트를 생성합니다.
2. [schema.sql](c:\Users\sunny\Desktop\study\advertise_python_vue\supabase\schema.sql)을 SQL Editor에서 실행합니다.
3. `backend/.env.example`를 복사해 `backend/.env` 파일을 만듭니다.
4. 아래 값을 입력합니다.

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-secret-key
SUPABASE_SCHEMA=public
```

## 실행 방법

### 백엔드

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

기본 주소:
- `http://localhost:8000`
- `http://localhost:8000/docs`

`SUPABASE_URL`과 `SUPABASE_KEY`가 없거나 연결이 실패하면 샘플 데이터로 폴백됩니다.

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```

기본 주소:
- `http://localhost:5173`

## 업로드 형식

### 캠페인 Excel/CSV

헤더 예시:

```csv
name,channel,status,goal,budget,roas,ctr,margin,audience_fit
New Commerce Push,commerce,active,growth,70000,4.6,0.07,0.36,0.82
```

### 검색 문서 Excel/CSV

헤더 예시:

```csv
title,description,keywords,score
Unified bidding guide,How to align bid strategy with profitability,"bidding,profitability,ads",0.91
```

## git 업로드 전 확인

현재 `.gitignore`에는 아래 항목이 제외되도록 설정되어 있습니다.

- Python 가상환경
- Node 모듈
- 빌드 산출물
- `.env`
- 캐시 파일
- 로그 파일

커밋 전 확인:

```bash
git status
```
