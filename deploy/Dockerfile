# Serves the freshly built site. The release pipeline (deploy/automation/we-site-release)
# builds from do-not-touch/source into `generated`, moves it to `public/`, then builds this
# image — so `public/` here is the generated site, not the committed by-type catalog.
# To build locally: EMLEN_OUT=public python tools/build.py && docker build -f deploy/Dockerfile -t emlen-site .
FROM nginx:1.27-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /var/www/emlen/
