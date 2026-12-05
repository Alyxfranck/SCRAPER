FROM alpine:3.20
RUN apk add --no-cache bash curl procps coreutils bind-tools openssl git
RUN git clone --depth 1 https://github.com/drwetter/testssl.sh.git /opt/testssl
WORKDIR /opt/testssl
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
