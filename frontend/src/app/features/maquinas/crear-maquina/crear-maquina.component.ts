// src/app/features/maquinas/crear-maquina/crear-maquina.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { MaquinasService } from '@core/services/maquinas.service';


@Component({
  selector: 'app-crear-maquina',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-2xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Nueva Máquina</h1>
          <p class="mt-1 text-sm text-gray-600">
            Registra una nueva máquina en el sistema
          </p>
        </div>
        <a routerLink="/maquinas" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Volver
        </a>
      </div>

      <!-- FORMULARIO -->
      <div class="card">
        
        <!-- Alerta de error -->
        @if (errorMessage()) {
          <div class="alert-danger mb-6">
            <div class="flex">
              <svg class="h-5 w-5 text-danger-500" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
              </svg>
              <p class="ml-3 text-sm">{{ errorMessage() }}</p>
            </div>
          </div>
        }

        <!-- Alerta de éxito -->
        @if (successMessage()) {
          <div class="alert-success mb-6">
            <div class="flex">
              <svg class="h-5 w-5 text-success-500" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <p class="ml-3 text-sm">{{ successMessage() }}</p>
            </div>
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
              placeholder="Ej: Maquina 1"
            />
            @if (isFieldInvalid('nombre')) {
              <p class="mt-1 text-sm text-danger-600">
                @if (maquinaForm.get('nombre')?.errors?.['required']) {
                  El nombre es requerido
                }
                @if (maquinaForm.get('nombre')?.errors?.['minlength']) {
                  El nombre debe tener al menos 2 caracteres
                }
                @if (maquinaForm.get('nombre')?.errors?.['maxlength']) {
                  El nombre no puede exceder 100 caracteres
                }
              </p>
            }
            <p class="mt-1 text-xs text-gray-500">
              El nombre debe ser único y descriptivo
            </p>
          </div>

          <!-- Información adicional -->
          <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div class="flex">
              <svg class="h-5 w-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
              </svg>
              <div class="ml-3">
                <h3 class="text-sm font-medium text-blue-800">
                  Valores iniciales
                </h3>
                <div class="mt-2 text-xs text-blue-700 space-y-1">
                  <p>• Los contadores IN y OUT empezarán en 0</p>
                  <p>• La máquina estará activa por defecto</p>
                  <p>• Estado del ciclo: Pendiente (0 recaudos)</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Botones -->
          <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            <a routerLink="/maquinas" class="btn-secondary">
              Cancelar
            </a>
            <button
              type="submit"
              [disabled]="maquinaForm.invalid || isSubmitting()"
              class="btn-primary"
            >
              @if (isSubmitting()) {
                <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Creando...
              } @else {
                <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                Crear Máquina
              }
            </button>
          </div>
        </form>
      </div>

      <!-- PREVIEW -->
      <div class="card bg-gray-50">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Vista Previa</h3>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between">
            <span class="text-gray-600">Nombre:</span>
            <span class="font-medium text-gray-900">
              {{ maquinaForm.get('nombre')?.value || '(vacío)' }}
            </span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-600">Contador IN:</span>
            <span class="font-medium text-gray-900">0</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-600">Contador OUT:</span>
            <span class="font-medium text-gray-900">0</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-600">Estado:</span>
            <span class="badge badge-success">Activa</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-600">Ciclo:</span>
            <span class="badge badge-warning">Pendiente (0/3)</span>
          </div>
        </div>
      </div>

    </div>
  `,
  styles: []
})
export class CrearMaquinaComponent implements OnInit {
  private fb = inject(FormBuilder);
  private maquinasService = inject(MaquinasService);
  private router = inject(Router);

  maquinaForm!: FormGroup;
  isSubmitting = signal(false);
  errorMessage = signal('');
  successMessage = signal('');

  ngOnInit(): void {
    this.maquinaForm = this.fb.group({
      nombre: ['', [
        Validators.required, 
        Validators.minLength(2),
        Validators.maxLength(100)
      ]]
    });
  }

  onSubmit(): void {
    if (this.maquinaForm.invalid || this.isSubmitting()) {
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set('');
    this.successMessage.set('');

    const data = {
      nombre: this.maquinaForm.value.nombre.trim()
    };

    this.maquinasService.createMaquina(data).subscribe({
      next: (maquina) => {
        console.log('✅ Máquina creada:', maquina);
        this.successMessage.set('¡Máquina creada exitosamente!');
        this.isSubmitting.set(false);
        
        // Redirigir después de 1.5 segundos
        setTimeout(() => {
          this.router.navigate(['/maquinas']);
        }, 1500);
      },
      error: (error) => {
        console.error('❌ Error al crear máquina:', error);
        this.errorMessage.set(error.message || 'Error al crear la máquina');
        this.isSubmitting.set(false);
      }
    });
  }

  isFieldInvalid(fieldName: string): boolean {
    const field = this.maquinaForm.get(fieldName);
    return !!(field && field.invalid && (field.dirty || field.touched));
  }
}