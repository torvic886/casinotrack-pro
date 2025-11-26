// src/app/features/recaudos/registrar-recaudo/registrar-recaudo.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { RecaudosService } from '../../../core/services/recaudos.service';
import { MaquinasService } from '../../../core/services/maquinas.service';
import { MaquinaSimple } from '../../../shared/models/maquina.model';
import { RecaudoCalculoResponse } from '../../../shared/models/recaudo.model';
import { ToastService } from '../../../shared/components/toast/toast.service';


@Component({
  selector: 'app-registrar-recaudo',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-4xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Registrar Recaudo</h1>
          <p class="mt-1 text-sm text-gray-600">
            Registra un nuevo recaudo para una máquina
          </p>
        </div>
        <a routerLink="/recaudos/historial" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Ver Historial
        </a>
      </div>

      <!-- PASO 1: FORMULARIO -->
      @if (!calculoRealizado()) {
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-6">Paso 1: Datos del Recaudo</h2>

          @if (errorMessage()) {
            <div class="alert-danger mb-6">{{ errorMessage() }}</div>
          }

          <form [formGroup]="recaudoForm" (ngSubmit)="calcularRecaudo()" class="space-y-6">
            
            <!-- Máquina -->
            <div>
              <label for="maquina_id" class="label">
                Seleccionar Máquina <span class="text-danger-500">*</span>
              </label>
              <select
                id="maquina_id"
                formControlName="maquina_id"
                [class.input-error]="isFieldInvalid('maquina_id')"
                class="input"
              >
                <option value="">-- Seleccione una máquina --</option>
                @for (maquina of maquinasDisponibles(); track maquina.id) {
                  <option [value]="maquina.id">
                    {{ maquina.nombre }} - {{ maquina.estado_ciclo }} ({{ maquina.numero_recaudos }}/3)
                  </option>
                }
              </select>
              @if (isFieldInvalid('maquina_id')) {
                <p class="mt-1 text-sm text-danger-600">Debe seleccionar una máquina</p>
              }
            </div>

            <!-- Fecha -->
            <div>
              <label for="fecha_recaudo" class="label">
                Fecha del Recaudo <span class="text-danger-500">*</span>
              </label>
              <input
                id="fecha_recaudo"
                type="date"
                formControlName="fecha_recaudo"
                [class.input-error]="isFieldInvalid('fecha_recaudo')"
                class="input"
              />
              @if (isFieldInvalid('fecha_recaudo')) {
                <p class="mt-1 text-sm text-danger-600">La fecha es requerida</p>
              }
            </div>

            <!-- Contadores -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              
              <!-- Contador IN -->
              <div>
                <label for="contador_in_actual" class="label">
                  Contador IN Actual <span class="text-danger-500">*</span>
                </label>
                <input
                  id="contador_in_actual"
                  type="number"
                  formControlName="contador_in_actual"
                  [class.input-error]="isFieldInvalid('contador_in_actual')"
                  class="input"
                  placeholder="0"
                  min="0"
                />
                @if (isFieldInvalid('contador_in_actual')) {
                  <p class="mt-1 text-sm text-danger-600">
                    Debe ser un número mayor o igual a 0
                  </p>
                }
              </div>

              <!-- Contador OUT -->
              <div>
                <label for="contador_out_actual" class="label">
                  Contador OUT Actual <span class="text-danger-500">*</span>
                </label>
                <input
                  id="contador_out_actual"
                  type="number"
                  formControlName="contador_out_actual"
                  [class.input-error]="isFieldInvalid('contador_out_actual')"
                  class="input"
                  placeholder="0"
                  min="0"
                />
                @if (isFieldInvalid('contador_out_actual')) {
                  <p class="mt-1 text-sm text-danger-600">
                    Debe ser un número mayor o igual a 0
                  </p>
                }
              </div>
            </div>

            <!-- Va en Tabla 2 -->
            <div>
              <label class="flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  formControlName="va_en_tabla2"
                  class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <span class="ml-2 text-sm text-gray-700">
                  Incluir en Tabla 2 del reporte
                </span>
              </label>
              <p class="mt-1 text-xs text-gray-500">
                Las máquinas en Tabla 2 no tienen descuento de GastoTransporte
              </p>
            </div>

            <!-- Botón Calcular -->
            <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
              <a routerLink="/dashboard" class="btn-secondary">Cancelar</a>
              <button
                type="submit"
                [disabled]="recaudoForm.invalid || isCalculating()"
                class="btn-primary"
              >
                @if (isCalculating()) {
                  <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Calculando...
                } @else {
                  Calcular →
                }
              </button>
            </div>
          </form>
        </div>
      }

      <!-- PASO 2: CONFIRMACIÓN -->
      @if (calculoRealizado() && calculoPreview(); as calculo) {
        <div class="space-y-6">
          
          <!-- Alertas del cálculo -->
          @if (calculo.alertas && calculo.alertas.length > 0) {
            <div class="alert-warning">
              <h3 class="font-semibold mb-2">⚠️ Advertencias:</h3>
              <ul class="list-disc list-inside space-y-1">
                @for (alerta of calculo.alertas; track alerta) {
                  <li class="text-sm">{{ alerta }}</li>
                }
              </ul>
            </div>
          }

          @if (!calculo.puede_proceder) {
            <div class="alert-danger">
              <div class="flex items-start">
                <svg class="h-5 w-5 text-danger-500 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
                </svg>
                <div class="ml-3">
                  <p class="font-semibold text-sm">❌ No se puede proceder con el recaudo</p>
                  <p class="text-sm mt-1">{{ calculo.mensaje }}</p>
                  @if (calculo.alertas && calculo.alertas.length > 0) {
                    <ul class="mt-2 list-disc list-inside text-xs space-y-1">
                      @for (alerta of calculo.alertas; track alerta) {
                        <li>{{ alerta }}</li>
                      }
                    </ul>
                  }
                </div>
              </div>
            </div>
          } @else {
            <div class="alert-success">
              <p class="font-semibold">✅ Cálculo realizado correctamente</p>
              <p class="text-sm mt-1">Revisa los datos y confirma el registro</p>
            </div>
          }

          <!-- Preview del Recaudo -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-6">Paso 2: Confirmar Datos</h2>

            <div class="space-y-6">
              
              <!-- Información general -->
              <div class="grid grid-cols-2 gap-4 pb-4 border-b">
                <div>
                  <p class="text-sm text-gray-600">Máquina</p>
                  <p class="font-semibold text-gray-900">{{ calculo.maquina_nombre }}</p>
                </div>
                <div>
                  <p class="text-sm text-gray-600">Número de Recaudo</p>
                  <p class="font-semibold text-gray-900">#{{ calculo.numero_recaudo }}</p>
                </div>
              </div>

              <!-- Contadores Anteriores -->
              <div>
                <h3 class="font-semibold text-gray-900 mb-3">Contadores Anteriores</h3>
                <div class="grid grid-cols-3 gap-4 text-center">
                  <div class="bg-blue-50 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">IN Anterior</p>
                    <p class="text-2xl font-bold text-blue-600">{{ calculo.contador_in_anterior | number }}</p>
                  </div>
                  <div class="bg-orange-50 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">OUT Anterior</p>
                    <p class="text-2xl font-bold text-orange-600">{{ calculo.contador_out_anterior | number }}</p>
                  </div>
                  <div class="bg-gray-50 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">Diferencia Anterior</p>
                    <p class="text-2xl font-bold text-gray-900">{{ calculo.diferencia_anterior | number }}</p>
                  </div>
                </div>
              </div>

              <!-- Contadores Actuales -->
              <div>
                <h3 class="font-semibold text-gray-900 mb-3">Contadores Actuales</h3>
                <div class="grid grid-cols-3 gap-4 text-center">
                  <div class="bg-blue-100 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">IN Actual</p>
                    <p class="text-2xl font-bold text-blue-700">{{ calculo.contador_in_actual | number }}</p>
                  </div>
                  <div class="bg-orange-100 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">OUT Actual</p>
                    <p class="text-2xl font-bold text-orange-700">{{ calculo.contador_out_actual | number }}</p>
                  </div>
                  <div class="bg-gray-100 p-4 rounded-lg">
                    <p class="text-xs text-gray-600 mb-1">Diferencia Actual</p>
                    <p class="text-2xl font-bold text-gray-900">{{ calculo.diferencia_actual | number }}</p>
                  </div>
                </div>
              </div>

              <!-- Cálculos de Utilidad -->
              <div class="bg-gradient-to-r from-success-50 to-success-100 p-6 rounded-lg border border-success-200">
                <h3 class="font-semibold text-gray-900 mb-4">💰 Cálculos de Utilidad</h3>
                <div class="space-y-3">
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-700">Diferencia Incremental:</span>
                    <span class="text-lg font-bold text-primary-600">
                      {{ calculo.diferencia_incremental | number }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-700">Utilidad Bruta (× 10):</span>
                    <span class="text-lg font-bold text-success-600">
                      $ {{ calculo.utilidad_bruta | number:'1.0-0' }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-700">Gasto Energía:</span>
                    <span class="text-lg font-bold text-danger-600">
                      -$ {{ calculo.gasto_energia_aplicado | number:'1.0-0' }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center pt-3 border-t-2 border-success-300">
                    <span class="text-sm font-semibold text-gray-900">Utilidad Neta:</span>
                    <span class="text-xl font-bold text-success-700">
                      $ {{ calculo.utilidad_neta | number:'1.0-0' }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-700">Utilidad F (50%):</span>
                    <span class="text-lg font-bold text-success-600">
                      $ {{ calculo.utilidad_f | number:'1.0-0' }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-700">Utilidad J (50%):</span>
                    <span class="text-lg font-bold text-gray-600">
                      $ {{ calculo.utilidad_j | number:'1.0-0' }}
                    </span>
                  </div>
                </div>
              </div>

            </div>

            <!-- Botones de acción -->
            <div class="flex justify-end space-x-3 pt-6 border-t border-gray-200 mt-6">
              <button
                (click)="volverAlFormulario()"
                [disabled]="isSubmitting()"
                class="btn-secondary"
              >
                ← Modificar
              </button>
              <button
                (click)="confirmarRegistro()"
                [disabled]="!calculo.puede_proceder || isSubmitting()"
                class="btn-success"
              >
                @if (isSubmitting()) {
                  <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Registrando...
                } @else {
                  ✓ Confirmar Registro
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
export class RegistrarRecaudoComponent implements OnInit {
  private fb = inject(FormBuilder);
  private recaudosService = inject(RecaudosService);
  private maquinasService = inject(MaquinasService);
  private router = inject(Router);
  private toast = inject(ToastService);


  recaudoForm!: FormGroup;
  maquinasDisponibles = signal<MaquinaSimple[]>([]);
  
  isCalculating = signal(false);
  isSubmitting = signal(false);
  errorMessage = signal('');
  
  calculoRealizado = signal(false);
  calculoPreview = signal<RecaudoCalculoResponse | null>(null);

  ngOnInit(): void {
    this.inicializarFormulario();
    this.cargarMaquinas();
  }

  inicializarFormulario(): void {
    // Usar ayer como fecha por defecto para evitar problemas de zona horaria
    const ayer = new Date();
    ayer.setDate(ayer.getDate() - 1);
    const fechaAyer = ayer.toISOString().split('T')[0];
    
    this.recaudoForm = this.fb.group({
      maquina_id: ['', Validators.required],
      fecha_recaudo: [fechaAyer, Validators.required],
      contador_in_actual: [null, [Validators.required, Validators.min(0)]],
      contador_out_actual: [null, [Validators.required, Validators.min(0)]],
      va_en_tabla2: [false]
    });
  }

  cargarMaquinas(): void {
    this.maquinasService.getMaquinasSimple().subscribe({
      next: (data) => {
        this.maquinasDisponibles.set(data.filter(m => m.activa));
      },
      error: (error) => {
        console.error('Error al cargar máquinas:', error);
        this.errorMessage.set('Error al cargar las máquinas disponibles');
      }
    });
  }

  calcularRecaudo(): void {
    if (this.recaudoForm.invalid || this.isCalculating()) {
      return;
    }

    this.isCalculating.set(true);
    this.errorMessage.set('');

    const data = {
      maquina_id: Number(this.recaudoForm.value.maquina_id),
      fecha_recaudo: this.recaudoForm.value.fecha_recaudo,
      contador_in_actual: Number(this.recaudoForm.value.contador_in_actual),
      contador_out_actual: Number(this.recaudoForm.value.contador_out_actual),
      va_en_tabla2: this.recaudoForm.value.va_en_tabla2
    };

    this.recaudosService.calcularRecaudo(data).subscribe({
      next: (response) => {
        console.log('✅ Cálculo realizado:', response);
        this.calculoPreview.set(response);
        this.calculoRealizado.set(true);
        this.isCalculating.set(false);
      },
      error: (error) => {
        console.error('❌ Error al calcular:', error);
        this.errorMessage.set(error.message || 'Error al calcular el recaudo');
        this.isCalculating.set(false);
      }
    });
  }

  confirmarRegistro(): void {
    const calculo = this.calculoPreview();

    console.log("🧩 DEBUG calculo antes de confirmar:", JSON.stringify(calculo, null, 2));
    
    if (!calculo?.puede_proceder) {
      console.warn("🚫 DEBUG: puede_proceder ES FALSE O UNDEFINED");
      console.warn("🚫 DEBUG: mensaje:", calculo?.mensaje);
      this.errorMessage.set(calculo?.mensaje || 'No se puede proceder con el recaudo');
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }


    this.isSubmitting.set(true);
    this.errorMessage.set('');

    const data = {
      maquina_id: Number(this.recaudoForm.value.maquina_id),
      fecha_recaudo: this.recaudoForm.value.fecha_recaudo,
      contador_in_actual: Number(this.recaudoForm.value.contador_in_actual),
      contador_out_actual: Number(this.recaudoForm.value.contador_out_actual),
      va_en_tabla2: this.recaudoForm.value.va_en_tabla2
    };

    this.recaudosService.registrarRecaudo(data).subscribe({
      next: (recaudo) => {
        console.log('✅ Recaudo registrado:', recaudo);
        this.toast.showSuccess('¡Recaudo registrado exitosamente!');
        //alert('¡Recaudo registrado exitosamente!');
        this.router.navigate(['/recaudos', recaudo.id]);
      },
      error: (error) => {
        console.error('❌ Error al registrar:', error);
        this.errorMessage.set(error.message || 'Error al registrar el recaudo');
        this.isSubmitting.set(false);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    });
  }

  volverAlFormulario(): void {
    this.calculoRealizado.set(false);
    this.calculoPreview.set(null);
  }

  isFieldInvalid(fieldName: string): boolean {
    const field = this.recaudoForm.get(fieldName);
    return !!(field && field.invalid && (field.dirty || field.touched));
  }
}