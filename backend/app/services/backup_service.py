"""
===============================================
CASINOTRACK PRO - SERVICE: BACKUP
Servicio de backup de base de datos
===============================================
"""

import subprocess
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import logging
import gzip
import shutil

from config import settings

logger = logging.getLogger(__name__)


class BackupService:
    """Servicio para gestión de backups"""
    
    def __init__(self):
        self.backup_dir = Path(settings.BACKUP_DIR)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.retention_days = settings.BACKUP_RETENTION_DAYS
    
    # ===============================================
    # CREAR BACKUP
    # ===============================================
    
    def crear_backup(self, comprimir: bool = True) -> Dict[str, any]:
        """
        Crear backup de la base de datos.
        
        Args:
            comprimir: Si se debe comprimir el backup
        
        Returns:
            Diccionario con información del backup
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"casinotrack_backup_{timestamp}.sql"
            filepath = self.backup_dir / filename
            
            logger.info(f"Iniciando backup: {filename}")
            
            # Extraer información de la DATABASE_URL
            db_url = settings.DATABASE_URL
            
            # Parsear URL (formato: postgresql://user:pass@host:port/dbname)
            if "://" in db_url:
                parts = db_url.split("://")[1]
                user_pass, host_port_db = parts.split("@")
                user, password = user_pass.split(":")
                host_port, dbname = host_port_db.split("/")
                
                if ":" in host_port:
                    host, port = host_port.split(":")
                else:
                    host = host_port
                    port = "5432"
            else:
                raise ValueError("Formato de DATABASE_URL no válido")
            
            # Crear comando pg_dump
            env = os.environ.copy()
            env["PGPASSWORD"] = password
            
            cmd = [
                "pg_dump",
                "-h", host,
                "-p", port,
                "-U", user,
                "-d", dbname,
                "--no-owner",
                "--no-acl",
                "--clean",
                "--if-exists",
                "-F", "p",
                "-f", str(filepath)
            ]
            
            # Ejecutar pg_dump
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                raise Exception(f"pg_dump falló: {result.stderr}")
            
            # Comprimir si se solicita
            if comprimir:
                logger.info("Comprimiendo backup...")
                compressed_filepath = self.comprimir_archivo(filepath)
                filepath.unlink()  # Eliminar archivo sin comprimir
                filepath = compressed_filepath
                filename = compressed_filepath.name
            
            # Obtener tamaño del archivo
            size_bytes = filepath.stat().st_size
            size_mb = round(size_bytes / (1024 * 1024), 2)
            
            logger.info(f"✅ Backup creado exitosamente: {filename} ({size_mb} MB)")
            
            return {
                "success": True,
                "filename": filename,
                "filepath": str(filepath),
                "size_mb": size_mb,
                "timestamp": timestamp,
                "compressed": comprimir
            }
            
        except Exception as e:
            logger.error(f"❌ Error al crear backup: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # ===============================================
    # COMPRIMIR ARCHIVO
    # ===============================================
    
    def comprimir_archivo(self, filepath: Path) -> Path:
        """
        Comprimir archivo con gzip.
        
        Args:
            filepath: Ruta del archivo a comprimir
        
        Returns:
            Ruta del archivo comprimido
        """
        compressed_filepath = filepath.with_suffix(filepath.suffix + '.gz')
        
        with open(filepath, 'rb') as f_in:
            with gzip.open(compressed_filepath, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        return compressed_filepath
    
    # ===============================================
    # LISTAR BACKUPS
    # ===============================================
    
    def listar_backups(self) -> List[Dict[str, any]]:
        """
        Listar todos los backups disponibles.
        
        Returns:
            Lista de backups con información
        """
        backups = []
        
        for filepath in self.backup_dir.glob("casinotrack_backup_*.sql*"):
            stat = filepath.stat()
            size_mb = round(stat.st_size / (1024 * 1024), 2)
            
            backups.append({
                "filename": filepath.name,
                "filepath": str(filepath),
                "size_mb": size_mb,
                "created_at": datetime.fromtimestamp(stat.st_ctime),
                "compressed": filepath.suffix == '.gz'
            })
        
        # Ordenar por fecha de creación (más reciente primero)
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        
        return backups
    
    # ===============================================
    # RESTAURAR BACKUP
    # ===============================================
    
    def restaurar_backup(self, filename: str) -> Dict[str, any]:
        """
        Restaurar backup de la base de datos.
        
        Args:
            filename: Nombre del archivo de backup
        
        Returns:
            Diccionario con resultado de la operación
        """
        try:
            filepath = self.backup_dir / filename
            
            if not filepath.exists():
                raise FileNotFoundError(f"Backup no encontrado: {filename}")
            
            logger.info(f"Restaurando backup: {filename}")
            
            # Descomprimir si es necesario
            if filepath.suffix == '.gz':
                logger.info("Descomprimiendo backup...")
                decompressed_filepath = filepath.with_suffix('')
                
                with gzip.open(filepath, 'rb') as f_in:
                    with open(decompressed_filepath, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                
                filepath = decompressed_filepath
            
            # Extraer información de la DATABASE_URL
            db_url = settings.DATABASE_URL
            parts = db_url.split("://")[1]
            user_pass, host_port_db = parts.split("@")
            user, password = user_pass.split(":")
            host_port, dbname = host_port_db.split("/")
            
            if ":" in host_port:
                host, port = host_port.split(":")
            else:
                host = host_port
                port = "5432"
            
            # Crear comando psql
            env = os.environ.copy()
            env["PGPASSWORD"] = password
            
            cmd = [
                "psql",
                "-h", host,
                "-p", port,
                "-U", user,
                "-d", dbname,
                "-f", str(filepath)
            ]
            
            # Ejecutar psql
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True
            )
            
            # Limpiar archivo descomprimido temporal si existe
            if filepath.suffix == '':
                filepath.unlink()
            
            if result.returncode != 0:
                raise Exception(f"psql falló: {result.stderr}")
            
            logger.info(f"✅ Backup restaurado exitosamente: {filename}")
            
            return {
                "success": True,
                "filename": filename,
                "message": "Backup restaurado exitosamente"
            }
            
        except Exception as e:
            logger.error(f"❌ Error al restaurar backup: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # ===============================================
    # LIMPIAR BACKUPS ANTIGUOS
    # ===============================================
    
    def limpiar_backups_antiguos(self) -> Dict[str, any]:
        """
        Eliminar backups más antiguos que el período de retención.
        
        Returns:
            Diccionario con resultado de la limpieza
        """
        try:
            fecha_limite = datetime.now() - timedelta(days=self.retention_days)
            eliminados = 0
            
            for filepath in self.backup_dir.glob("casinotrack_backup_*.sql*"):
                stat = filepath.stat()
                created_at = datetime.fromtimestamp(stat.st_ctime)
                
                if created_at < fecha_limite:
                    filepath.unlink()
                    eliminados += 1
                    logger.info(f"Backup eliminado: {filepath.name}")
            
            if eliminados > 0:
                logger.info(f"✅ {eliminados} backup(s) antiguo(s) eliminado(s)")
            else:
                logger.info("No hay backups antiguos para eliminar")
            
            return {
                "success": True,
                "eliminados": eliminados,
                "retention_days": self.retention_days
            }
            
        except Exception as e:
            logger.error(f"❌ Error al limpiar backups: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # ===============================================
    # OBTENER ESTADÍSTICAS
    # ===============================================
    
    def obtener_estadisticas(self) -> Dict[str, any]:
        """
        Obtener estadísticas de backups.
        
        Returns:
            Diccionario con estadísticas
        """
        backups = self.listar_backups()
        
        if not backups:
            return {
                "total_backups": 0,
                "size_total_mb": 0,
                "backup_mas_reciente": None,
                "backup_mas_antiguo": None
            }
        
        size_total = sum(b['size_mb'] for b in backups)
        
        return {
            "total_backups": len(backups),
            "size_total_mb": round(size_total, 2),
            "backup_mas_reciente": backups[0],
            "backup_mas_antiguo": backups[-1]
        }
    
    # ===============================================
    # VERIFICAR INTEGRIDAD
    # ===============================================
    
    def verificar_integridad(self, filename: str) -> Dict[str, any]:
        """
        Verificar integridad de un archivo de backup.
        
        Args:
            filename: Nombre del archivo
        
        Returns:
            Diccionario con resultado de verificación
        """
        try:
            filepath = self.backup_dir / filename
            
            if not filepath.exists():
                raise FileNotFoundError(f"Backup no encontrado: {filename}")
            
            # Si está comprimido, verificar con gzip
            if filepath.suffix == '.gz':
                result = subprocess.run(
                    ["gzip", "-t", str(filepath)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    return {
                        "success": False,
                        "valid": False,
                        "error": "Archivo comprimido corrupto"
                    }
            
            return {
                "success": True,
                "valid": True,
                "filename": filename,
                "message": "Backup válido"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }