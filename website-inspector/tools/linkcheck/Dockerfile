FROM python:3.12-alpine
RUN pip install --no-cache-dir linkchecker
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
