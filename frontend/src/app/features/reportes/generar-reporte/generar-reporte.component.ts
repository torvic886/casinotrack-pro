// src/app/features/reportes/generar-reporte/generar-reporte.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { ReportesService } from '../../../core/services/reportes.service';
import { MaquinasService } from '../../../core/services/maquinas.service';
import { MaquinaSimple } from '../../../shared/models/maquina.model';
import { ReportePreviewResponse } from '../../../shared/models/reporte.model';

@Component({
  selector: 'app-generar-reporte',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-6xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Generar Reporte</h1>
          <p class="mt-1 text-sm text-gray-600">
            Genera un reporte de utilidades con Tabla 1 y Tabla 2
          </p>
        </div>
        <a routerLink="/reportes/historial" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Ver Historial
        </a>
      </div>

      <!-- PASO 1: FORMULARIO -->
      @if (!previewGenerado()) {
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-6">Paso 1: Configurar Reporte</h2>

          @if (errorMessage()) {
            <div class="alert-danger mb-6">{{ errorMessage() }}</div>
          }

          <form [formGroup]="reporteForm" (ngSubmit)="generarPreview()" class="space-y-6">
            
            <!-- Fecha del Reporte -->
            <div>
              <label for="fecha_reporte" class="label">
                Fecha del Reporte <span class="text-danger-500">*</span>
              </label>
              <input
                id="fecha_reporte"
                type="date"
                formControlName="fecha_reporte"
                class="input"
              />
              <p class="mt-1 text-xs text-gray-500">
                Fecha en la que se generó este reporte
              </p>
            </div>

            <!-- Número de Recaudo -->
            <div>
              <label for="numero_recaudo" class="label">
                Número de Recaudo <span class="text-danger-500">*</span>
              </label>
              <select
                id="numero_recaudo"
                formControlName="numero_recaudo"
                class="input"
              >
                <option value="">-- Seleccione --</option>
                <option value="1">Recaudo #1</option>
                <option value="2">Recaudo #2</option>
                <option value="3">Recaudo #3</option>
              </select>
              <p class="mt-1 text-xs text-gray-500">
                Selecciona qué número de recaudo incluir en el reporte
              </p>
            </div>

            <!-- Máquinas para Tabla 2 -->
            <div>
              <label class="label">
                Máquinas para Tabla 2 (Opcional)
              </label>
              <div class="space-y-2 max-h-64 overflow-y-auto border border-gray-200 rounded-lg p-4">
                @if (maquinasDisponibles().length === 0) {
                  <p class="text-sm text-gray-500 text-center py-4">
                    No hay máquinas disponibles
                  </p>
                } @else {
                  @for (maquina of maquinasDisponibles(); track maquina.id) {
                    <label class="flex items-center cursor-pointer hover:bg-gray-50 p-2 rounded">
                      <input
                        type="checkbox"
                        [value]="maquina.id"
                        (change)="toggleMaquinaTabla2(maquina.id, $event)"
                        class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                      />
                      <span class="ml-3 text-sm text-gray-700">
                        {{ maquina.nombre }} 
                        <span class="text-xs text-gray-500">
                          ({{ maquina.estado_ciclo }}, {{ maquina.numero_recaudos }}/3)
                        </span>
                      </span>
                    </label>
                  }
                }
              </div>
              <p class="mt-2 text-xs text-gray-500">
                Las máquinas seleccionadas irán en Tabla 2 (sin descuento de GastoTransporte)
              </p>
            </div>

            <!-- Info -->
            <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div class="flex">
                <svg class="h-5 w-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                </svg>
                <div class="ml-3 text-sm text-blue-700">
                  <p class="font-semibold mb-2">Estructura del Reporte:</p>
                  <ul class="list-disc list-inside space-y-1">
                    <li><strong>Tabla 1:</strong> Todas las máquinas excepto las seleccionadas (con descuento de GastoTransporte)</li>
                    <li><strong>Tabla 2:</strong> Máquinas seleccionadas (sin descuento de GastoTransporte)</li>
                    <li><strong>Total General:</strong> Suma de ambas tablas</li>
                  </ul>
                </div>
              </div>
            </div>

            <!-- Botón Preview -->
            <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
              <a routerLink="/dashboard" class="btn-secondary">Cancelar</a>
              <button
                type="submit"
                [disabled]="reporteForm.invalid || isGeneratingPreview()"
                class="btn-primary"
              >
                @if (isGeneratingPreview()) {
                  <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Generando...
                } @else {
                  Ver Preview →
                }
              </button>
            </div>
          </form>
        </div>
      }

      <!-- PASO 2: PREVIEW DEL REPORTE -->
      @if (previewGenerado() && preview(); as prev) {
        <div class="space-y-6">
          
          <div class="alert-success">
            ✅ Preview generado correctamente. Revisa los datos y confirma la generación del reporte.
          </div>

          <!-- Información del Reporte -->
          <div class="card">
            <div class="flex items-center justify-between mb-6">
              <div>
                <h2 class="text-2xl font-bold text-gray-900">Reporte de Utilidades</h2>
                <p class="text-sm text-gray-600 mt-1">
                  Fecha: {{ prev.fecha_reporte | date:'dd/MM/yyyy' }} | 
                  Recaudo #{{ prev.numero_recaudo }}
                </p>
              </div>
              <div class="text-right">
                <p class="text-sm text-gray-600">Configuraciones Vigentes</p>
                <p class="text-xs text-gray-500">
                  Gasto Energía: $ {{ prev.gasto_energia_vigente | number:'1.0-0' }} | 
                  Gasto Transporte: $ {{ prev.gasto_transporte_vigente | number:'1.0-0' }}
                </p>
              </div>
            </div>

            <!-- TABLA 1 -->
            <div class="mb-8">
              <h3 class="text-lg font-bold text-gray-900 mb-4 bg-primary-50 p-3 rounded">
                📊 Tabla 1 - Máquinas Principales
              </h3>
              
              @if (prev.tabla1.maquinas.length > 0) {
                <div class="overflow-x-auto">
                  <table class="table">
                    <thead>
                      <tr>
                        <th>Máquina</th>
                        <th class="text-right">Utilidad F</th>
                      </tr>
                    </thead>
                    <tbody>
                      @for (maquina of prev.tabla1.maquinas; track maquina.maquina_id) {
                        <tr>
                          <td class="font-medium">{{ maquina.maquina_nombre }}</td>
                          <td class="text-right font-semibold text-success-600">
                            $ {{ maquina.utilidad_f | number:'1.0-0' }}
                          </td>
                        </tr>
                      }
                      <!-- Subtotal -->
                      <tr class="bg-gray-50 font-semibold">
                        <td>Subtotal Tabla 1</td>
                        <td class="text-right text-primary-600">
                          $ {{ prev.tabla1.subtotal | number:'1.0-0' }}
                        </td>
                      </tr>
                      <!-- Gasto Transporte -->
                      <tr class="bg-gray-50">
                        <td>Gasto Transporte</td>
                        <td class="text-right text-danger-600">
                          -$ {{ prev.tabla1.gasto_transporte | number:'1.0-0' }}
                        </td>
                      </tr>
                      <!-- Total Tabla 1 -->
                      <tr class="bg-primary-100 font-bold text-lg">
                        <td>Total Tabla 1</td>
                        <td class="text-right text-primary-700">
                          $ {{ prev.tabla1.total | number:'1.0-0' }}
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              } @else {
                <p class="text-sm text-gray-500 text-center py-4">
                  No hay máquinas en Tabla 1
                </p>
              }
            </div>

            <!-- TABLA 2 -->
            <div class="mb-8">
              <h3 class="text-lg font-bold text-gray-900 mb-4 bg-warning-50 p-3 rounded">
                📊 Tabla 2 - Máquinas Especiales
              </h3>
              
              @if (prev.tabla2.maquinas.length > 0) {
                <div class="overflow-x-auto">
                  <table class="table">
                    <thead>
                      <tr>
                        <th>Máquina</th>
                        <th class="text-right">Utilidad F</th>
                      </tr>
                    </thead>
                    <tbody>
                      @for (maquina of prev.tabla2.maquinas; track maquina.maquina_id) {
                        <tr>
                          <td class="font-medium">{{ maquina.maquina_nombre }}</td>
                          <td class="text-right font-semibold text-success-600">
                            $ {{ maquina.utilidad_f | number:'1.0-0' }}
                          </td>
                        </tr>
                      }
                      <!-- Total Tabla 2 -->
                      <tr class="bg-warning-100 font-bold text-lg">
                        <td>Total Tabla 2</td>
                        <td class="text-right text-warning-700">
                          $ {{ prev.tabla2.total | number:'1.0-0' }}
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              } @else {
                <p class="text-sm text-gray-500 text-center py-4">
                  No hay máquinas en Tabla 2
                </p>
              }
            </div>

            <!-- TOTAL GENERAL -->
            <div class="bg-gradient-to-r from-success-50 to-success-100 p-6 rounded-lg border-2 border-success-300">
              <div class="flex justify-between items-center">
                <div>
                  <h3 class="text-2xl font-bold text-gray-900">TOTAL GENERAL</h3>
                  <p class="text-sm text-gray-600 mt-1">
                    {{ prev.recaudos_incluidos }} recaudos incluidos
                  </p>
                </div>
                <div class="text-right">
                  <p class="text-4xl font-bold text-success-700">
                    $ {{ prev.total_general | number:'1.0-0' }}
                  </p>
                </div>
              </div>
            </div>

          </div>

          <!-- Botones de Acción -->
          <div class="card">
            <div class="flex justify-end space-x-3">
              <button
                (click)="volverAlFormulario()"
                [disabled]="isGuardando()"
                class="btn-secondary"
              >
                ← Modificar
              </button>
              <button
                (click)="guardarReporte()"
                [disabled]="isGuardando()"
                class="btn-success"
              >
                @if (isGuardando()) {
                  <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Guardando...
                } @else {
                  ✓ Guardar Reporte
                }
              </button>
            </div>
          </div>
        </div>
      }

    </div>
  `,
  styles: []
})
export class GenerarReporteComponent implements OnInit {
  private fb = inject(FormBuilder);
  private reportesService = inject(ReportesService);
  private maquinasService = inject(MaquinasService);
  private router = inject(Router);

  reporteForm!: FormGroup;
  maquinasDisponibles = signal<MaquinaSimple[]>([]);
  maquinasTabla2: number[] = [];

  isGeneratingPreview = signal(false);
  isGuardando = signal(false);
  errorMessage = signal('');

  previewGenerado = signal(false);
  preview = signal<ReportePreviewResponse | null>(null);

  ngOnInit(): void {
    this.inicializarFormulario();
    this.cargarMaquinas();
  }

  inicializarFormulario(): void {
    const hoy = new Date().toISOString().split('T')[0];

    this.reporteForm = this.fb.group({
      fecha_reporte: [hoy, Validators.required],
      numero_recaudo: ['', Validators.required]
    });
  }

  cargarMaquinas(): void {
    this.maquinasService.getMaquinasSimple().subscribe({
      next: (data) => {
        this.maquinasDisponibles.set(data.filter(m => m.activa));
      },
      error: (error) => {
        console.error('Error al cargar máquinas:', error);
      }
    });
  }

  toggleMaquinaTabla2(id: number, event: any): void {
    if (event.target.checked) {
      this.maquinasTabla2.push(id);
    } else {
      this.maquinasTabla2 = this.maquinasTabla2.filter(mId => mId !== id);
    }
  }

  generarPreview(): void {
    if (this.reporteForm.invalid || this.isGeneratingPreview()) {
      return;
    }

    this.isGeneratingPreview.set(true);
    this.errorMessage.set('');

    const data = {
      fecha_reporte: this.reporteForm.value.fecha_reporte,
      numero_recaudo: Number(this.reporteForm.value.numero_recaudo),
      maquinas_tabla2_ids: this.maquinasTabla2.length > 0 ? this.maquinasTabla2 : undefined
    };

    this.reportesService.generarPreview(data).subscribe({
      next: (response) => {
        console.log('✅ Preview generado:', response);
        this.preview.set(response);
        this.previewGenerado.set(true);
        this.isGeneratingPreview.set(false);
      },
      error: (error) => {
        console.error('❌ Error al generar preview:', error);
        this.errorMessage.set(error.message || 'Error al generar el preview');
        this.isGeneratingPreview.set(false);
      }
    });
  }

  guardarReporte(): void {
    if (this.isGuardando()) {
      return;
    }

    this.isGuardando.set(true);
    this.errorMessage.set('');

    const data = {
      fecha_reporte: this.reporteForm.value.fecha_reporte,
      numero_recaudo: Number(this.reporteForm.value.numero_recaudo),
      maquinas_tabla2_ids: this.maquinasTabla2.length > 0 ? this.maquinasTabla2 : undefined
    };

    this.reportesService.crearReporte(data).subscribe({
      next: (reporte) => {
        console.log('✅ Reporte guardado:', reporte);
        alert('¡Reporte generado y guardado exitosamente!');
        this.router.navigate(['/reportes/historial']);
      },
      error: (error) => {
        console.error('❌ Error al guardar reporte:', error);
        this.errorMessage.set(error.message || 'Error al guardar el reporte');
        this.isGuardando.set(false);
      }
    });
  }

  volverAlFormulario(): void {
    this.previewGenerado.set(false);
    this.preview.set(null);
  }
}