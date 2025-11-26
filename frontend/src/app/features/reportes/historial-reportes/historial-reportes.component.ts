// src/app/features/reportes/historial-reportes/historial-reportes.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ReportesService } from '../../../core/services/reportes.service';
import { ReporteGuardado } from '../../../shared/models/reporte.model';

@Component({
  selector: 'app-historial-reportes',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Historial de Reportes</h1>
          <p class="mt-1 text-sm text-gray-600">
            Consulta y descarga los reportes generados
          </p>
        </div>
        <a routerLink="/reportes/generar" class="btn-primary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          Nuevo Reporte
        </a>
      </div>

      <!-- LOADING -->
      @if (isLoading()) {
        <div class="flex justify-center items-center py-12">
          <svg class="animate-spin h-10 w-10 text-primary-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>
      }

      <!-- LISTA DE REPORTES -->
      @if (!isLoading()) {
        @if (reportes().length === 0) {
          <div class="card text-center py-12">
            <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <h3 class="mt-2 text-sm font-medium text-gray-900">No hay reportes</h3>
            <p class="mt-1 text-sm text-gray-500">
              Comienza generando un nuevo reporte
            </p>
          </div>
        } @else {
          <div class="grid grid-cols-1 gap-4">
            @for (reporte of reportes(); track reporte.id) {
              <div class="card hover:shadow-lg transition-shadow">
                <div class="flex items-start justify-between">
                  
                  <!-- Info del Reporte -->
                  <div class="flex-1">
                    <div class="flex items-center space-x-3">
                      <h3 class="text-lg font-semibold text-gray-900">
                        Reporte #{{ reporte.numero_recaudo }}
                      </h3>
                      <span class="badge badge-info">
                        {{ reporte.fecha_reporte | date:'dd/MM/yyyy' }}
                      </span>
                    </div>
                    
                    <div class="mt-2 grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      <div>
                        <p class="text-gray-600">Tabla 1</p>
                        <p class="font-semibold text-gray-900">
                          $ {{ reporte.total_tabla1 | number:'1.0-0' }}
                        </p>
                      </div>
                      <div>
                        <p class="text-gray-600">Tabla 2</p>
                        <p class="font-semibold text-gray-900">
                          $ {{ reporte.total_tabla2 | number:'1.0-0' }}
                        </p>
                      </div>
                      <div>
                        <p class="text-gray-600">Total General</p>
                        <p class="font-bold text-success-600 text-lg">
                          $ {{ reporte.total_general | number:'1.0-0' }}
                        </p>
                      </div>
                      <div>
                        <p class="text-gray-600">Generado</p>
                        <p class="font-medium text-gray-900">
                          {{ reporte.fecha_generacion | date:'dd/MM/yy HH:mm' }}
                        </p>
                      </div>
                    </div>

                    <div class="mt-3 flex items-center space-x-4 text-xs text-gray-500">
                      <span>Máquinas T1: {{ reporte.maquinas_tabla1.length }}</span>
                      <span>Máquinas T2: {{ reporte.maquinas_tabla2.length }}</span>
                      <span>Gasto Energía: $ {{ reporte.gasto_energia_vigente | number:'1.0-0' }}</span>
                      <span>Gasto Transporte: $ {{ reporte.gasto_transporte_vigente | number:'1.0-0' }}</span>
                    </div>
                  </div>

                  <!-- Acciones -->
                  <div class="ml-4 flex flex-col space-y-2">
                    <button
                      (click)="descargarPDF(reporte.id)"
                      [disabled]="descargando() === reporte.id"
                      class="btn-sm btn-danger flex items-center"
                      title="Descargar PDF"
                    >
                      @if (descargando() === reporte.id && tipoDescarga() === 'pdf') {
                        <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                      } @else {
                        <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                        </svg>
                      }
                      <span class="ml-1">PDF</span>
                    </button>
                    
                    <button
                      (click)="descargarExcel(reporte.id)"
                      [disabled]="descargando() === reporte.id"
                      class="btn-sm btn-success flex items-center"
                      title="Descargar Excel"
                    >
                      @if (descargando() === reporte.id && tipoDescarga() === 'excel') {
                        <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                      } @else {
                        <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                      }
                      <span class="ml-1">Excel</span>
                    </button>
                  </div>
                </div>
              </div>
            }
          </div>
        }
      }

    </div>
  `,
  styles: []
})
export class HistorialReportesComponent implements OnInit {
  private reportesService = inject(ReportesService);

  reportes = signal<ReporteGuardado[]>([]);
  isLoading = signal(true);
  descargando = signal<number | null>(null);
  tipoDescarga = signal<'pdf' | 'excel' | null>(null);

  ngOnInit(): void {
    this.cargarReportes();
  }

  cargarReportes(): void {
    this.isLoading.set(true);
    this.reportesService.getReportes().subscribe({
      next: (data) => {
        this.reportes.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar reportes:', error);
        this.isLoading.set(false);
      }
    });
  }

  descargarPDF(id: number): void {
    this.descargando.set(id);
    this.tipoDescarga.set('pdf');

    this.reportesService.exportarPDF(id).subscribe({
      next: (blob) => {
        this.descargarArchivo(blob, `reporte_${id}.pdf`);
        this.descargando.set(null);
        this.tipoDescarga.set(null);
      },
      error: (error) => {
        console.error('Error al descargar PDF:', error);
        alert('Error al descargar el PDF');
        this.descargando.set(null);
        this.tipoDescarga.set(null);
      }
    });
  }

  descargarExcel(id: number): void {
    this.descargando.set(id);
    this.tipoDescarga.set('excel');

    this.reportesService.exportarExcel(id).subscribe({
      next: (blob) => {
        this.descargarArchivo(blob, `reporte_${id}.xlsx`);
        this.descargando.set(null);
        this.tipoDescarga.set(null);
      },
      error: (error) => {
        console.error('Error al descargar Excel:', error);
        alert('Error al descargar el Excel');
        this.descargando.set(null);
        this.tipoDescarga.set(null);
      }
    });
  }

  private descargarArchivo(blob: Blob, filename: string): void {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    window.URL.revokeObjectURL(url);
  }
}