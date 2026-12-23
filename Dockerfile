FROM python:3.12-slim-bookworm
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HOME=/opt/hf \
    HF_HUB_DISABLE_IMPLICIT_TOKEN=1 HF_HUB_DISABLE_TELEMETRY=1 \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates tesseract-ocr tesseract-ocr-eng libgl1 libglib2.0-0 libgomp1 libsm6 libxext6 libxrender1 \
    && rm -rf /var/lib/apt/lists/*
COPY app/requirements.txt app/requirements.txt
RUN python -m pip install --no-cache-dir -r app/requirements.txt && python -m pip check
# Populate the named HF cache before any kit data enters the build.
RUN python -c "from faster_whisper.utils import download_model; print(download_model('tiny.en', use_auth_token=False))" \
    && chmod -R a+rX /opt/hf
# The free local meaning-match model, downloaded before the network is switched off.
ENV FASTEMBED_CACHE_PATH=/opt/fastembed SEARCH_CACHE=/opt/search
RUN python -c "from fastembed import TextEmbedding; list(TextEmbedding('BAAI/bge-small-en-v1.5', cache_dir='/opt/fastembed').embed(['warm up']))" \
    && chmod -R a+rX /opt/fastembed
ENV HF_HUB_OFFLINE=1 HOME=/tmp DESK_MODE=public
COPY app/ app/
COPY data/ data/
# Build the clause index (keyword and meaning vectors) now, so the first question is not slow and the
# non-root runtime user never has to write it. The file name is a hash of the documents, so a changed document rebuilds it.
RUN cd app && python -c "import search; ix = search.index('../data'); assert ix.vectors is not None and len(ix.chunks) > 100, 'index not built'; print('search index', len(ix.chunks), 'clauses')" \
    && chmod -R a+rX /opt/search
USER 10001:10001
RUN python -c "from rapidocr_onnxruntime import RapidOCR; RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)" \
    && python -c "from faster_whisper import WhisperModel; WhisperModel('tiny.en', device='cpu', compute_type='int8', cpu_threads=2, local_files_only=True)" \
    && test -r app/static/index.html && test -r app/static/lanesure.html && test -r data/database/lanesure_claims.db \
    && test ! -e data/documents/24_IT_Service_Desk_Export_Dec2026.csv
CMD ["python", "app/app.py"]
