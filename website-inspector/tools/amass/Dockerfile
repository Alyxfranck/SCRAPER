FROM golang:1.22-alpine AS build
RUN go install -v github.com/owasp-amass/amass/v4/...@master

FROM alpine:3.20
RUN apk add --no-cache ca-certificates
COPY --from=build /go/bin/amass /usr/local/bin/amass
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
