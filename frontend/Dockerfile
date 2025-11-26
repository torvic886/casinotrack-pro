# ===============================================
# CASINOTRACK PRO - FRONTEND DOCKERFILE
# Angular 18 Standalone + Tailwind CSS
# ===============================================

FROM node:20-alpine AS builder

# Metadatos
LABEL maintainer="CasinoTrack Pro"
LABEL version="1.0.0"
LABEL description="Frontend Angular para CasinoTrack Pro"

# Variables de entorno
ENV NODE_ENV=development

# Instalar dependencias del sistema
RUN apk add --no-cache git

# Crear directorio de trabajo
WORKDIR /app

# Copiar package.json y package-lock.json
COPY package*.json ./

# Instalar dependencias
RUN npm ci

# Copiar código fuente
COPY . .

# Exponer puerto
EXPOSE 4200

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:4200 || exit 1

# Comando por defecto (desarrollo con hot reload)
CMD ["npm", "run", "start", "--", "--host", "0.0.0.0", "--port", "4200"]

# ===============================================
# STAGE 2: PRODUCCIÓN (descomentar para producción)
# ===============================================

# FROM builder AS production
# 
# # Build de producción
# RUN npm run build --prod
# 
# # Stage 3: Nginx para servir archivos estáticos
# FROM nginx:1.25-alpine
# 
# # Copiar build de Angular
# COPY --from=production /app/dist/casinotrack-pro /usr/share/nginx/html
# 
# # Copiar configuración de nginx
# COPY nginx.conf /etc/nginx/conf.d/default.conf
# 
# EXPOSE 80
# 
# CMD ["nginx", "-g", "daemon off;"]