"""
===============================================
CASINOTRACK PRO - UTILS: GENERADOR DE PDF
Generación de reportes en PDF
===============================================
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfgen import canvas
from datetime import datetime
from typing import Dict, List
import os
from pathlib import Path


class PDFGenerator:
    """Generador de reportes en PDF"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.width, self.height = letter
        
        # Crear estilos personalizados
        self._crear_estilos_personalizados()
    
    def _crear_estilos_personalizados(self):
        """Crear estilos personalizados para el PDF"""
        
        # Estilo para título principal
        self.styles.add(ParagraphStyle(
            name='TituloPrincipal',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#6B46C1'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Estilo para subtítulo
        self.styles.add(ParagraphStyle(
            name='Subtitulo',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#3B82F6'),
            spaceAfter=8,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        ))
        
        # Estilo para información
        self.styles.add(ParagraphStyle(
            name='Info',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_LEFT
        ))
        
        # Estilo para total
        self.styles.add(ParagraphStyle(
            name='Total',
            parent=self.styles['Normal'],
            fontSize=16,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#059669'),
            alignment=TA_CENTER
        ))
    
    def generar_reporte(
        self,
        datos_reporte: Dict,
        output_path: str
    ) -> str:
        """
        Generar reporte en PDF.
        
        Args:
            datos_reporte: Diccionario con datos del reporte
            output_path: Ruta de salida del PDF
        
        Returns:
            Ruta del archivo PDF generado
        """
        # Crear documento
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )
        
        # Contenido del PDF
        story = []
        
        # Encabezado
        story.extend(self._crear_encabezado(datos_reporte))
        
        # Información del reporte
        story.extend(self._crear_info_reporte(datos_reporte))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Tabla 1: Máquinas Principales
        story.extend(self._crear_tabla1(datos_reporte))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Tabla 2: Máquinas Especiales
        story.extend(self._crear_tabla2(datos_reporte))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Total General
        story.extend(self._crear_total_general(datos_reporte))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Notas
        story.extend(self._crear_notas(datos_reporte))
        
        # Footer
        story.extend(self._crear_footer(datos_reporte))
        
        # Construir PDF
        doc.build(story)
        
        return output_path
    
    def _crear_encabezado(self, datos: Dict) -> List:
        """Crear encabezado del reporte"""
        elementos = []
        
        # Título
        titulo = Paragraph(
            "🎰 CASINOTRACK PRO",
            self.styles['TituloPrincipal']
        )
        elementos.append(titulo)
        
        # Subtítulo
        subtitulo = Paragraph(
            "Sistema de Control de Recaudo",
            self.styles['Info']
        )
        elementos.append(subtitulo)
        elementos.append(Spacer(1, 0.2*inch))
        
        # Línea separadora
        elementos.append(self._crear_linea())
        elementos.append(Spacer(1, 0.1*inch))
        
        return elementos
    
    def _crear_info_reporte(self, datos: Dict) -> List:
        """Crear información del reporte"""
        elementos = []
        
        fecha_reporte = datos.get('fecha_reporte', 'N/A')
        numero_recaudo = datos.get('numero_recaudo', 0)
        usuario = datos.get('usuario_nombre', 'N/A')
        
        # Formatear fecha de generación
        fecha_gen = datos.get('fecha_generacion', '')
        if fecha_gen and isinstance(fecha_gen, str) and 'T' in fecha_gen:
            try:
                # Convertir ISO format a fecha legible
                dt = datetime.fromisoformat(fecha_gen.replace('Z', '+00:00'))
                fecha_generacion = dt.strftime('%d/%m/%Y %H:%M')
            except Exception:
                fecha_generacion = datetime.now().strftime('%d/%m/%Y %H:%M')
        else:
            fecha_generacion = datetime.now().strftime('%d/%m/%Y %H:%M')
        
        info = f"""
        <b>Fecha de Recaudo:</b> {fecha_reporte}<br/>
        <b>Número de Recaudo:</b> {numero_recaudo}<br/>
        <b>Generado por:</b> {usuario}<br/>
        <b>Fecha de Generación:</b> {fecha_generacion}
        """
        
        elementos.append(Paragraph(info, self.styles['Info']))
        
        return elementos
    
    def _crear_tabla1(self, datos: Dict) -> List:
        """Crear Tabla 1: Máquinas Principales"""
        elementos = []
        
        # Calcular cantidad de máquinas
        cantidad = len(datos.get('maquinas_tabla1', []))
        singular_plural = "máquina" if cantidad == 1 else "máquinas"
        
        # Título de la tabla
        titulo = Paragraph(
            f"TABLA 1: MÁQUINAS PRINCIPALES ({cantidad} {singular_plural})",
            self.styles['Subtitulo']
        )
        elementos.append(titulo)
        elementos.append(Spacer(1, 0.1*inch))
        
        # Datos de la tabla
        table_data = [['Nombre Máquina', 'Utilidad F']]
        
        for maquina in datos.get('maquinas_tabla1', []):
            table_data.append([
                maquina.get('nombre', ''),
                f"${maquina.get('utilidad_f', 0):,.2f}"
            ])
        
        # Subtotal
        subtotal = datos.get('subtotal_tabla1', 0)
        table_data.append(['SUBTOTAL TABLA 1', f"${subtotal:,.2f}"])
        
        # GastoTransporte
        gasto_transporte = datos.get('gasto_transporte_aplicado', 0)
        table_data.append([f'(-) GastoTransporte', f"-${gasto_transporte:,.2f}"])
        
        # Total Tabla 1
        total_tabla1 = datos.get('total_tabla1', 0)
        table_data.append(['TOTAL TABLA 1', f"${total_tabla1:,.2f}"])
        
        # Crear tabla
        table = Table(table_data, colWidths=[4*inch, 2*inch])
        
        # Estilo de la tabla
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6B46C1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -4), colors.white),
            ('GRID', (0, 0), (-1, -4), 0.5, colors.grey),
            
            # Subtotal
            ('BACKGROUND', (0, -3), (-1, -3), colors.HexColor('#F3F4F6')),
            ('FONTNAME', (0, -3), (-1, -3), 'Helvetica-Bold'),
            
            # GastoTransporte
            ('BACKGROUND', (0, -2), (-1, -2), colors.HexColor('#FEF3C7')),
            ('TEXTCOLOR', (1, -2), (1, -2), colors.HexColor('#DC2626')),
            
            # Total Tabla 1
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#DBEAFE')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
        ]))
        
        elementos.append(table)
        
        return elementos
    
    def _crear_tabla2(self, datos: Dict) -> List:
        """Crear Tabla 2: Máquinas Especiales"""
        elementos = []
        
        # Calcular cantidad de máquinas
        cantidad = len(datos.get('maquinas_tabla2', []))
        singular_plural = "máquina seleccionada" if cantidad == 1 else "máquinas seleccionadas"
        
        # Título de la tabla
        titulo = Paragraph(
            f"TABLA 2: MÁQUINAS ESPECIALES ({cantidad} {singular_plural})",
            self.styles['Subtitulo']
        )
        elementos.append(titulo)
        elementos.append(Spacer(1, 0.1*inch))
        
        # Datos de la tabla
        table_data = [['Nombre Máquina', 'Utilidad F']]
        
        for maquina in datos.get('maquinas_tabla2', []):
            table_data.append([
                maquina.get('nombre', ''),
                f"${maquina.get('utilidad_f', 0):,.2f}"
            ])
        
        # Total Tabla 2
        total_tabla2 = datos.get('total_tabla2', 0)
        table_data.append(['TOTAL TABLA 2', f"${total_tabla2:,.2f}"])
        
        # Crear tabla
        table = Table(table_data, colWidths=[4*inch, 2*inch])
        
        # Estilo de la tabla
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10B981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -2), colors.white),
            ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
            
            # Total
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#D1FAE5')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
        ]))
        
        elementos.append(table)
        
        return elementos
    
    def _crear_total_general(self, datos: Dict) -> List:
        """Crear sección de total general"""
        elementos = []
        
        # Línea separadora
        elementos.append(self._crear_linea(grosor=2))
        elementos.append(Spacer(1, 0.2*inch))  # ← MÁS ESPACIO
        
        # Total general
        total_general = datos.get('total_general', 0)
        subtotal_t1 = datos.get('subtotal_tabla1', 0)
        total_t2 = datos.get('total_tabla2', 0)
        
        # PRIMERO: Mostrar el cálculo (arriba, pequeño)
        calculo_text = f"<i>Cálculo: Subtotal Tabla 1 (${subtotal_t1:,.2f}) + Total Tabla 2 (${total_t2:,.2f})</i>"
        calculo_para = Paragraph(calculo_text, self.styles['Info'])
        elementos.append(calculo_para)
        
        # Espacio entre cálculo y total
        elementos.append(Spacer(1, 0.1*inch))
        
        # SEGUNDO: Mostrar el total grande
        total_text = f"<b>TOTAL GENERAL: ${total_general:,.2f}</b>"
        total_para = Paragraph(total_text, self.styles['Total'])
        elementos.append(total_para)
        
        # Línea separadora inferior
        elementos.append(Spacer(1, 0.1*inch))
        elementos.append(self._crear_linea(grosor=2))
        
        return elementos
    
    def _crear_notas(self, datos: Dict) -> List:
        """Crear sección de notas"""
        elementos = []
        
        numero_recaudo = datos.get('numero_recaudo', 0)
        gasto_energia = datos.get('gasto_energia_vigente', 0)
        gasto_transporte = datos.get('gasto_transporte_vigente', 0)
        
        notas = f"""
        <b>NOTAS:</b><br/>
        • Recaudo número: {numero_recaudo}<br/>
        • GastoEnergia aplicado: ${gasto_energia:,.2f} por máquina (Tabla 1)<br/>
        • GastoTransporte aplicado: ${gasto_transporte:,.2f} (Tabla 1)<br/>
        • Las máquinas de Tabla 2 NO tienen descuentos aplicados<br/>
        • UtilidadJ se calcula igual que UtilidadF pero no se muestra en reporte
        """
        
        elementos.append(Paragraph(notas, self.styles['Info']))
        
        return elementos
    
    def _crear_footer(self, datos: Dict) -> List:
        """Crear footer del reporte"""
        elementos = []
        
        elementos.append(Spacer(1, 0.2*inch))
        
        footer_text = f"""
        <i>Reporte generado automáticamente por CasinoTrack Pro<br/>
        Sistema de Control de Recaudo Inteligente<br/>
        {datetime.now().strftime('%d/%m/%Y %H:%M')} - Zona Horaria: Colombia (UTC-5)</i>
        """
        
        footer = Paragraph(footer_text, self.styles['Info'])
        elementos.append(footer)
        
        return elementos
    
    def _crear_linea(self, grosor: float = 1) -> Table:
        """Crear línea separadora"""
        line_data = [['', '']]
        line_table = Table(line_data, colWidths=[7*inch])
        line_table.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (-1, 0), grosor, colors.HexColor('#6B7280')),
        ]))
        return line_table


# ===============================================
# FUNCIÓN DE CONVENIENCIA
# ===============================================

def generar_pdf_reporte(datos_reporte: Dict, output_dir: str = "/tmp") -> str:
    """
    Función de conveniencia para generar PDF de reporte.
    
    Args:
        datos_reporte: Diccionario con datos del reporte
        output_dir: Directorio de salida
    
    Returns:
        Ruta del archivo PDF generado
    """
    generator = PDFGenerator()
    
    # Crear nombre de archivo
    fecha = datos_reporte.get('fecha_reporte', datetime.now().strftime('%Y%m%d'))
    numero = datos_reporte.get('numero_recaudo', 0)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    filename = f"reporte_{fecha}_R{numero}_{timestamp}.pdf"
    output_path = os.path.join(output_dir, filename)
    
    # Crear directorio si no existe
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generar PDF
    return generator.generar_reporte(datos_reporte, output_path)