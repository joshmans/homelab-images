FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
RUN apk upgrade --no-cache && apk add --no-cache nginx fcgiwrap apcupsd apcupsd-webif tzdata
COPY nginx.conf /etc/nginx/nginx.conf
COPY web/ /usr/share/ups-dashboard/
COPY defaults/ /usr/share/ups-defaults/
COPY --chmod=755 status.cgi start.sh /usr/local/bin/
EXPOSE 80
LABEL org.opencontainers.image.source="https://github.com/joshmans/homelab-images" \
      org.opencontainers.image.description="apcupsd web dashboard and classic CGI pages on Alpine"
CMD ["/usr/local/bin/start.sh"]
