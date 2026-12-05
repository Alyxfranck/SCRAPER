FROM golang:1.22-alpine AS build
ENV GOTOOLCHAIN=auto
RUN go install github.com/hahwul/dalfox/v2@latest

FROM alpine:3.20
RUN apk add --no-cache ca-certificates
COPY --from=build /go/bin/dalfox /usr/local/bin/dalfox
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
