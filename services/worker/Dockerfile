FROM python:3.12-slim AS build
WORKDIR /app
COPY . .
RUN python -m compileall -q .
FROM python:3.12-slim
RUN useradd -m appuser
WORKDIR /app
COPY --from=build /app /app
USER appuser
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "print('alive')" || exit 1
CMD ["python","worker.py"]
