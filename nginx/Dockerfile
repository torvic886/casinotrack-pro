# ===============================================
# CASINOTRACK PRO - NGINX DOCKERFILE
# Reverse proxy y servidor estático
# ===============================================

FROM nginx:1.25-alpine

# Metadatos
LABEL maintainer="CasinoTrack Pro"
LABEL version="1.0.0"
LABEL description="Nginx reverse proxy para CasinoTrack Pro"

# Copiar configuración personalizada
COPY nginx.conf /etc/nginx/nginx.conf

# Crear directorio para archivos estáticos
RUN mkdir -p /usr/share/nginx/html

# Exponer puertos
EXPOSE 80 443

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:80/health || exit 1

# Comando por defecto
CMD ["nginx", "-g", "daemon off;"]