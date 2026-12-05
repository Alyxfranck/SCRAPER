FROM golang:1.22-alpine AS build
RUN go install github.com/ffuf/ffuf/v2@latest

FROM alpine:3.20
RUN apk add --no-cache ca-certificates curl
COPY --from=build /go/bin/ffuf /usr/local/bin/ffuf
# small built-in common wordlist; mount a bigger one via volume if needed
ADD https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt /wordlists/common.txt
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
