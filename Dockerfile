FROM node:22-bookworm

RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    libglib2.0-0 \
    libgomp1 \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY backend/requirements.txt backend/requirements.txt
RUN python3 -m venv /opt/ocr \
  && /opt/ocr/bin/pip install --no-cache-dir -r backend/requirements.txt \
  && /opt/ocr/bin/python -c "from rapidocr import RapidOCR; RapidOCR()"

COPY package.json ./
COPY frontend/package.json frontend/package-lock.json frontend/
COPY backend/package.json backend/package-lock.json backend/
COPY frontend frontend
COPY backend backend

RUN npm install --prefix frontend --include=dev \
  && npm run build --prefix frontend \
  && npm install --prefix backend --omit=dev

ENV NODE_ENV=production
ENV OCR_AUTOSTART=1
ENV OCR_PYTHON=/opt/ocr/bin/python
ENV PORT=8000

EXPOSE 8000
CMD ["node", "backend/src/start.js"]
