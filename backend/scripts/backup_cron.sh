#!/bin/bash

# ===============================================
# CASINOTRACK PRO - SCRIPT DE BACKUP AUTOMÁTICO
# Se ejecuta diariamente a las 2:00 AM (Colombia)
# ===============================================

# Variables de entorno (configuradas en Docker)
DB_HOST="${PGHOST:-db}"
DB_PORT="${PGPORT:-5432}"
DB_USER="${PGUSER:-casinotrack_user}"
DB_NAME="${PGDATABASE:-casinotrack}"
BACKUP_DIR="${BACKUP_DIR:-/backups}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"

# Zona horaria Colombia
export TZ="America/Bogota"

# Fecha y hora actual
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DATE=$(date +"%Y-%m-%d %H:%M:%S")

# Nombres de archivos
BACKUP_FILE="casinotrack_backup_${TIMESTAMP}.sql"
BACKUP_COMPRESSED="casinotrack_backup_${TIMESTAMP}.sql.gz"
LOG_FILE="${BACKUP_DIR}/backup.log"

# ===============================================
# FUNCIONES
# ===============================================

log_message() {
  echo "[${DATE}] $1" | tee -a "$LOG_FILE"
}

send_email_notification() {
  # TODO: Implementar envío de email
  # Se implementará en el servicio de Python
  log_message "Notificación: $1"
}

# ===============================================
# INICIO DEL BACKUP
# ===============================================

log_message "================================================"
log_message "Iniciando backup de base de datos"
log_message "================================================"

# Verificar que el directorio de backups existe
if [ ! -d "$BACKUP_DIR" ]; then
  log_message "Creando directorio de backups: $BACKUP_DIR"
  mkdir -p "$BACKUP_DIR"
fi

# Verificar conexión a la base de datos
log_message "Verificando conexión a la base de datos..."
if ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" > /dev/null 2>&1; then
  log_message "ERROR: No se puede conectar a la base de datos"
  send_email_notification "ERROR: Backup falló - No hay conexión a BD"
  exit 1
fi

log_message "Conexión exitosa"

# ===============================================
# REALIZAR BACKUP
# ===============================================

log_message "Realizando dump de la base de datos..."

# Ejecutar pg_dump
if pg_dump -h "$DB_HOST" \
           -p "$DB_PORT" \
           -U "$DB_USER" \
           -d "$DB_NAME" \
           --no-owner \
           --no-acl \
           --clean \
           --if-exists \
           -F p \
           -f "${BACKUP_DIR}/${BACKUP_FILE}"; then
  
  log_message "Dump completado exitosamente"
  
  # Comprimir el backup
  log_message "Comprimiendo backup..."
  if gzip "${BACKUP_DIR}/${BACKUP_FILE}"; then
    log_message "Backup comprimido: ${BACKUP_COMPRESSED}"
    
    # Obtener tamaño del archivo
    BACKUP_SIZE=$(du -h "${BACKUP_DIR}/${BACKUP_COMPRESSED}" | cut -f1)
    log_message "Tamaño del backup: ${BACKUP_SIZE}"
    
    # Verificar integridad del archivo comprimido
    if gzip -t "${BACKUP_DIR}/${BACKUP_COMPRESSED}" 2>/dev/null; then
      log_message "Verificación de integridad: OK"
      send_email_notification "Backup completado exitosamente - Tamaño: ${BACKUP_SIZE}"
    else
      log_message "ERROR: El archivo comprimido está corrupto"
      send_email_notification "ERROR: Backup corrupto"
      exit 1
    fi
  else
    log_message "ERROR: Falló la compresión del backup"
    send_email_notification "ERROR: Falló compresión de backup"
    exit 1
  fi
else
  log_message "ERROR: Falló el dump de la base de datos"
  send_email_notification "ERROR: Falló dump de base de datos"
  exit 1
fi

# ===============================================
# LIMPIEZA DE BACKUPS ANTIGUOS
# ===============================================

log_message "Limpiando backups antiguos (mayores a ${RETENTION_DAYS} días)..."

# Contar backups antes de la limpieza
BACKUPS_BEFORE=$(find "$BACKUP_DIR" -name "casinotrack_backup_*.sql.gz" | wc -l)

# Eliminar backups antiguos
find "$BACKUP_DIR" \
     -name "casinotrack_backup_*.sql.gz" \
     -type f \
     -mtime +$RETENTION_DAYS \
     -delete

# Contar backups después de la limpieza
BACKUPS_AFTER=$(find "$BACKUP_DIR" -name "casinotrack_backup_*.sql.gz" | wc -l)
BACKUPS_DELETED=$((BACKUPS_BEFORE - BACKUPS_AFTER))

if [ $BACKUPS_DELETED -gt 0 ]; then
  log_message "Se eliminaron ${BACKUPS_DELETED} backup(s) antiguo(s)"
else
  log_message "No hay backups antiguos para eliminar"
fi

log_message "Total de backups actuales: ${BACKUPS_AFTER}"

# ===============================================
# RESUMEN FINAL
# ===============================================

log_message "================================================"
log_message "Backup completado exitosamente"
log_message "Archivo: ${BACKUP_COMPRESSED}"
log_message "Tamaño: ${BACKUP_SIZE}"
log_message "Backups totales: ${BACKUPS_AFTER}"
log_message "================================================"

# ===============================================
# OPCIONAL: SUBIR A ALMACENAMIENTO EN LA NUBE
# ===============================================

# Descomentar y configurar según tu proveedor de almacenamiento

# AWS S3
# if command -v aws &> /dev/null; then
#   log_message "Subiendo backup a AWS S3..."
#   aws s3 cp "${BACKUP_DIR}/${BACKUP_COMPRESSED}" \
#             "s3://tu-bucket/backups/${BACKUP_COMPRESSED}"
#   log_message "Backup subido a S3"
# fi

# Google Cloud Storage
# if command -v gsutil &> /dev/null; then
#   log_message "Subiendo backup a Google Cloud Storage..."
#   gsutil cp "${BACKUP_DIR}/${BACKUP_COMPRESSED}" \
#             "gs://tu-bucket/backups/${BACKUP_COMPRESSED}"
#   log_message "Backup subido a GCS"
# fi

# ===============================================
# LISTAR ÚLTIMOS 5 BACKUPS
# ===============================================

log_message "Últimos 5 backups disponibles:"
find "$BACKUP_DIR" -name "casinotrack_backup_*.sql.gz" -type f -printf "%T@ %p\n" | \
  sort -rn | \
  head -5 | \
  awk '{print $2}' | \
  xargs -I {} basename {} | \
  while read -r backup; do
    log_message "  - ${backup}"
  done

# ===============================================
# FIN DEL SCRIPT
# ===============================================

exit 0