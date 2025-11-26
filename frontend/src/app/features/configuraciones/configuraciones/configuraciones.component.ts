// src/app/features/configuraciones/configuraciones.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
//import { ConfiguracionesService } from '../../core/services/configuraciones.service';
import { Configuracion } from '../../../shared/models/reporte.model';
import { ConfiguracionesService } from '@app/core/services/configuraciones.service';

@Component({
  selector: 'app-configuraciones',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-4xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Configuraciones del Sistema</h1>
          <p class="mt-1 text-sm text-gray-600">
            Administra los parámetros y descuentos del sistema
          </p>
        </div>
        <a routerLink="/configuraciones/usuarios" class="btn-primary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
          </svg>
          Gestionar Usuarios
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

      @if (!isLoading()) {
        
        <!-- ALERTAS -->
        @if (successMessage()) {
          <div class="alert-success">
            ✅ {{ successMessage() }}
          </div>
        }

        @if (errorMessage()) {
          <div class="alert-danger">
            ❌ {{ errorMessage() }}
          </div>
        }

        <!-- DESCUENTOS VIGENTES -->
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-6">Descuentos Vigentes ({{ anioActual }})</h2>

          <form [formGroup]="descuentosForm" (ngSubmit)="actualizarDescuentos()" class="space-y-6">
            
            <!-- Gasto Energía -->
            <div>
              <label for="gasto_energia" class="label">
                Gasto de Energía por Máquina <span class="text-danger-500">*</span>
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-gray-500">$</span>
                <input
                  id="gasto_energia"
                  type="number"
                  formControlName="gasto_energia"
                  class="input pl-7"
                  placeholder="40000"
                  min="0"
                  step="1000"
                />
              </div>
              <p class="mt-1 text-xs text-gray-500">
                Descuento aplicado a cada máquina en Tabla 1
              </p>
            </div>

            <!-- Gasto Transporte -->
            <div>
              <label for="gasto_transporte" class="label">
                Gasto de Transporte (Total) <span class="text-danger-500">*</span>
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-gray-500">$</span>
                <input
                  id="gasto_transporte"
                  type="number"
                  formControlName="gasto_transporte"
                  class="input pl-7"
                  placeholder="30000"
                  min="0"
                  step="1000"
                />
              </div>
              <p class="mt-1 text-xs text-gray-500">
                Descuento aplicado al subtotal de Tabla 1 (solo visual)
              </p>
            </div>

            <!-- Año -->
            <div>
              <label for="anio" class="label">
                Año de Vigencia <span class="text-danger-500">*</span>
              </label>
              <select
                id="anio"
                formControlName="anio"
                class="input"
              >
                <option [value]="anioActual - 1">{{ anioActual - 1 }}</option>
                <option [value]="anioActual">{{ anioActual }}</option>
                <option [value]="anioActual + 1">{{ anioActual + 1 }}</option>
              </select>
              <p class="mt-1 text-xs text-gray-500">
                Los descuentos se aplicarán a los reportes de este año
              </p>
            </div>

            <!-- Info -->
            <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div class="flex">
                <svg class="h-5 w-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                </svg>
                <div class="ml-3 text-sm text-blue-700">
                  <p class="font-semibold mb-1">Importante:</p>
                  <ul class="list-disc list-inside space-y-1">
                    <li>Los cambios afectarán solo a los nuevos reportes generados</li>
                    <li>Los reportes anteriores mantienen los valores con los que fueron generados</li>
                    <li>Puedes configurar descuentos para años futuros</li>
                  </ul>
                </div>
              </div>
            </div>

            <!-- Botón Guardar -->
            <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
              <button
                type="button"
                (click)="cancelarCambios()"
                class="btn-secondary"
              >
                Cancelar
              </button>
              <button
                type="submit"
                [disabled]="descuentosForm.invalid || !descuentosForm.dirty || isSaving()"
                class="btn-primary"
              >
                @if (isSaving()) {
                  <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Guardando...
                } @else {
                  Guardar Cambios
                }
              </button>
            </div>
          </form>
        </div>

        <!-- OTRAS CONFIGURACIONES -->
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-6">Otras Configuraciones</h2>
          
          @if (configuraciones().length > 0) {
            <div class="space-y-4">
              @for (config of configuraciones(); track config.id) {
                <div class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                  <div>
                    <p class="font-semibold text-gray-900">{{ config.nombre }}</p>
                    <p class="text-sm text-gray-600">{{ config.descripcion }}</p>
                    <p class="text-xs text-gray-500 mt-1">
                      Tipo: {{ config.tipo }} | 
                      Última modificación: {{ config.fecha_modificacion | date:'dd/MM/yyyy HH:mm' }}
                    </p>
                  </div>
                  <div class="text-right">
                    <p class="text-lg font-bold text-primary-600">
                      @if (config.nombre.includes('Umbral')) {
                        {{ config.valor * 100 }}%
                      } @else {
                        $ {{ config.valor | number:'1.0-0' }}
                      }
                    </p>
                  </div>
                </div>
              }
            </div>
          } @else {
            <p class="text-sm text-gray-500 text-center py-8">
              No hay configuraciones adicionales
            </p>
          }
        </div>

      }

    </div>
  `,
  styles: []
})
export class ConfiguracionesComponent implements OnInit {
  private fb = inject(FormBuilder);
  private configuracionesService = inject(ConfiguracionesService);

  descuentosForm!: FormGroup;
  configuraciones = signal<Configuracion[]>([]);
  
  isLoading = signal(true);
  isSaving = signal(false);
  successMessage = signal('');
  errorMessage = signal('');

  anioActual = new Date().getFullYear();

  ngOnInit(): void {
    this.inicializarFormulario();
    this.cargarConfiguraciones();
  }

  inicializarFormulario(): void {
    this.descuentosForm = this.fb.group({
      gasto_energia: [40000, [Validators.required, Validators.min(0)]],
      gasto_transporte: [30000, [Validators.required, Validators.min(0)]],
      anio: [this.anioActual, Validators.required]
    });
  }

  cargarConfiguraciones(): void {
    this.isLoading.set(true);
    
    this.configuracionesService.getConfiguracionesVigentes(this.anioActual).subscribe({
      next: (data) => {
        // Separar descuentos de otras configuraciones
        const gastoEnergia = data.find(c => c.nombre === 'GastoEnergia');
        const gastoTransporte = data.find(c => c.nombre === 'GastoTransporte');
        
        if (gastoEnergia && gastoTransporte) {
          this.descuentosForm.patchValue({
            gasto_energia: gastoEnergia.valor,
            gasto_transporte: gastoTransporte.valor,
            anio: gastoEnergia.anio_vigencia
          });
        }

        // Guardar otras configuraciones
        this.configuraciones.set(data.filter(c => 
          c.nombre !== 'GastoEnergia' && c.nombre !== 'GastoTransporte'
        ));

        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar configuraciones:', error);
        this.errorMessage.set('Error al cargar las configuraciones');
        this.isLoading.set(false);
      }
    });
  }

  actualizarDescuentos(): void {
    if (this.descuentosForm.invalid || this.isSaving()) {
      return;
    }

    this.isSaving.set(true);
    this.successMessage.set('');
    this.errorMessage.set('');

    const data = {
      gasto_energia: Number(this.descuentosForm.value.gasto_energia),
      gasto_transporte: Number(this.descuentosForm.value.gasto_transporte),
      anio: Number(this.descuentosForm.value.anio)
    };

    this.configuracionesService.updateDescuentos(data).subscribe({
      next: (response) => {
        console.log('✅ Descuentos actualizados:', response);
        this.successMessage.set('Descuentos actualizados correctamente');
        this.isSaving.set(false);
        this.descuentosForm.markAsPristine();
        
        // Recargar configuraciones
        setTimeout(() => {
          this.cargarConfiguraciones();
          this.successMessage.set('');
        }, 2000);
      },
      error: (error) => {
        console.error('❌ Error al actualizar descuentos:', error);
        this.errorMessage.set(error.message || 'Error al actualizar los descuentos');
        this.isSaving.set(false);
      }
    });
  }

  cancelarCambios(): void {
    this.cargarConfiguraciones();
    this.successMessage.set('');
    this.errorMessage.set('');
  }
}