FROM python:3.12-slim
WORKDIR /srv/studypoint
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --no-create-home studypoint
COPY app ./app
COPY alembic.ini .
COPY migrations ./migrations
COPY scripts/start.py ./scripts/start.py
RUN chmod -R a+rX /srv/studypoint
USER studypoint
EXPOSE 8000
CMD ["python", "scripts/start.py"]
