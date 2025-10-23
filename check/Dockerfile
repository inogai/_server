FROM python:3.12-alpine

WORKDIR /app

COPY check.py /app/check.py

ENTRYPOINT ["python", "/app/check.py"]
CMD ["--root", "/mnt/app"]
