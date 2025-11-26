// src/app/features/maquinas/editar-maquina/editar-maquina.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, ActivatedRoute, RouterLink } from '@angular/router';
import { MaquinasService } from '@core/services/maquinas.service';
import { Maquina } from '@shared/models/maquina.model';

@Component({
  selector: 'app-editar-maquina',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-2xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Editar Máquina</h1>
          <p class="mt-1 text-sm text-gray-600">
            Modifica los datos de la máquina
          </p>
        </div>
        <a routerLink="/maquinas" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Volver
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

      <!-- FORMULARIO -->
      @if (!isLoading() && maquina()) {
        <div class="card">
          
          <!-- Alertas -->
          @if (errorMessage()) {
            <div class="alert-danger mb-6">
              {{ errorMessage() }}
            </div>
          }

          @if (successMessage()) {
            <div class="alert-success mb-6">
              {{ successMessage() }}
            </div>
          }

          <form [formGroup]="maquinaForm" (ngSubmit)="onSubmit()" class="space-y-6">
            
            <!-- Nombre -->
            <div>
              <label for="nombre" class="label">
                Nombre de la Máquina <span class="text-danger-500">*</span>
              </label>
              <input
                id="nombre"
                type="text"
                formControlName="nombre"
                [class.input-error]="isFieldInvalid('nombre')"
                class="input"
              />
              @if (isFieldInvalid('nombre')) {
                <p class="mt-1 text-sm text-danger-600">
                  El nombre es requerido (mín. 2 caracteres)
                </p>
              }
            </div>

            <!-- Estado Activo -->
            <div>
              <label class="label">Estado de la Máquina</label>
              <div class="flex items-center space-x-4">
                <label class="flex items-center cursor-pointer">
                  <input
                    type="radio"
                    formControlName="activa"
                    [value]="true"
                    class="h-4 w-4 text-primary-600 focus:ring-primary-500"
                  />
                  <span class="ml-2 text-sm text-gray-700">Activa</span>
                </label>
                <label class="flex items-center cursor-pointer">
                  <input
                    type="radio"
                    formControlName="activa"
                    [value]="false"
                    class="h-4 w-4 text-primary-600 focus:ring-primary-500"
                  />
                  <span class="ml-2 text-sm text-gray-700">Inactiva</span>
                </label>
              </div>
              <p class="mt-1 text-xs text-gray-500">
                Las máquinas inactivas no pueden registrar recaudos
              </p>
            </div>

            <!-- Información de solo lectura -->
            <div class="bg-gray-50 border border-gray-200 rounded-lg p-4 space-y-2">
              <h3 class="text-sm font-semibold text-gray-900 mb-3">Información del Sistema</h3>
              <div class="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span class="text-gray-600">Contador IN:</span>
                  <span class="ml-2 font-medium">{{ maquina()!.contador_in | number }}</span>
                </div>
                <div>
                  <span class="text-gray-600">Contador OUT:</span>
                  <span class="ml-2 font-medium">{{ maquina()!.contador_out | number }}</span>
                </div>
                <div>
                  <span class="text-gray-600">Diferencia:</span>
                  <span class="ml-2 font-medium">{{ maquina()!.diferencia_actual | number }}</span>
                </div>
                <div>
                  <span class="text-gray-600">Recaudos:</span>
                  <span class="ml-2 font-medium">{{ maquina()!.numero_recaudos }}/3</span>
                </div>
              </div>
              <p class="text-xs text-gray-500 mt-3">
                ℹ️ Los contadores solo se modifican al registrar recaudos
              </p>
            </div>

            <!-- Botones -->
            <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
              <a routerLink="/maquinas" class="btn-secondary">
                Cancelar
              </a>
              <button
                type="submit"
                [disabled]="maquinaForm.invalid || !maquinaForm.dirty || isSubmitting()"
                class="btn-primary"
              >
                @if (isSubmitting()) {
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
      }

    </div>
  `,
  styles: []
})
export class EditarMaquinaComponent implements OnInit {
  private fb = inject(FormBuilder);
  private maquinasService = inject(MaquinasService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  maquinaForm!: FormGroup;
  maquina = signal<Maquina | null>(null);
  isLoading = signal(true);
  isSubmitting = signal(false);
  errorMessage = signal('');
  successMessage = signal('');

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id) {
      this.cargarMaquina(id);
    }

    this.maquinaForm = this.fb.group({
      nombre: ['', [Validators.required, Validators.minLength(2)]],
      activa: [true]
    });
  }

  cargarMaquina(id: number): void {
    this.maquinasService.getMaquina(id).subscribe({
      next: (data) => {
        this.maquina.set(data);
        this.maquinaForm.patchValue({
          nombre: data.nombre,
          activa: data.activa
        });
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar máquina:', error);
        this.errorMessage.set('Error al cargar la máquina');
        this.isLoading.set(false);
      }
    });
  }

  onSubmit(): void {
    if (this.maquinaForm.invalid || this.isSubmitting() || !this.maquina()) {
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set('');
    this.successMessage.set('');

    const data = {
      nombre: this.maquinaForm.value.nombre.trim(),
      activa: this.maquinaForm.value.activa
    };

    this.maquinasService.updateMaquina(this.maquina()!.id, data).subscribe({
      next: (maquina) => {
        console.log('✅ Máquina actualizada:', maquina);
        this.successMessage.set('¡Máquina actualizada exitosamente!');
        this.isSubmitting.set(false);
        
        setTimeout(() => {
          this.router.navigate(['/maquinas']);
        }, 1500);
      },
      error: (error) => {
        console.error('❌ Error al actualizar máquina:', error);
        this.errorMessage.set(error.message || 'Error al actualizar la máquina');
        this.isSubmitting.set(false);
      }
    });
  }

  isFieldInvalid(fieldName: string): boolean {
    const field = this.maquinaForm.get(fieldName);
    return !!(field && field.invalid && (field.dirty || field.touched));
  }
}