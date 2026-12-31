FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
RUN apk upgrade --no-cache && apk add --no-cache python3 iputils-ping ca-certificates tzdata \
 && adduser -D -u 10001 speedflux
COPY speedflux.py /app/speedflux.py
USER speedflux
ENV PYTHONDONTWRITEBYTECODE=1
LABEL org.opencontainers.image.source="https://github.com/joshmans/homelab-images" \
      org.opencontainers.image.description="Speed test and ping logger for InfluxDB"
CMD ["python3", "/app/speedflux.py"]
