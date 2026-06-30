# Stage 1: Build & Verify Assets
FROM alpine:latest AS builder
WORKDIR /app
COPY . .

# Stage 2: Serve via Lightweight Nginx Container
FROM nginx:alpine
RUN rm -rf /usr/share/nginx/html/*
COPY --from=builder /app /usr/share/nginx/html/
COPY default.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]