FROM python:3.12-alpine
RUN pip install --no-cache-dir requests
COPY entrypoint.py /entrypoint.py
ENTRYPOINT ["python", "/entrypoint.py"]
