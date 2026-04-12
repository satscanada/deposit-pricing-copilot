# Static product UI + reverse proxy to FastAPI (`/api` → `api:8000`).
FROM cgr.dev/chainguard/node:latest-dev AS build

WORKDIR /home/node/app

COPY --chown=node:node frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY --chown=node:node frontend/ ./
RUN npm run build

FROM cgr.dev/chainguard/nginx:latest

COPY --from=build --chown=nginx:nginx /home/node/app/dist /usr/share/nginx/html
COPY --chown=nginx:nginx frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080
