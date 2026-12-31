FROM nginx:1.30.9-alpine@sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce
RUN apk upgrade --no-cache && rm -rf /usr/share/nginx/html/*
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY site/ /usr/share/nginx/html/
LABEL org.opencontainers.image.source="https://github.com/joshmans/homelab-images" \
      org.opencontainers.image.description="Homelab drive caddy label maker (static site on nginx)" \
      org.opencontainers.image.licenses="CC-BY-SA-4.0"
