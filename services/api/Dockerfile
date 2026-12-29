FROM python:3.12-slim AS build
WORKDIR /app
COPY . .
RUN python -m compileall -q .
FROM python:3.12-slim
RUN useradd -m appuser
WORKDIR /app
COPY --from=build /app /app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1
CMD ["python","app.py"]
