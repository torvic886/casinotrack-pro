// src/app/features/configuraciones/gestionar-usuarios/gestionar-usuarios.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { UsuariosService } from '../../../core/services/usuarios.service';
import { AuthService } from '../../../core/services/auth.service';
import { Usuario, UsuarioCreate } from '../../../shared/models/usuario.model';

@Component({
  selector: 'app-gestionar-usuarios',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <div class="max-w-6xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Gestionar Usuarios</h1>
          <p class="mt-1 text-sm text-gray-600">
            Administra los usuarios del sistema
          </p>
        </div>
        <a routerLink="/configuraciones" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Volver
        </a>
      </div>

      <!-- ALERTAS -->
      @if (successMessage()) {
        <div class="alert-success">✅ {{ successMessage() }}</div>
      }

      @if (errorMessage()) {
        <div class="alert-danger">❌ {{ errorMessage() }}</div>
      }

      <!-- CREAR USUARIO -->
      <div class="card">
        <h2 class="text-xl font-bold text-gray-900 mb-6">
          @if (usuarioEditando()) {
            Editar Usuario
          } @else {
            Crear Nuevo Usuario
          }
        </h2>

        <form [formGroup]="usuarioForm" (ngSubmit)="guardarUsuario()" class="space-y-6">
          
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            
            <!-- Username -->
            <div>
              <label for="username" class="label">
                Usuario <span class="text-danger-500">*</span>
              </label>
              <input
                id="username"
                type="text"
                formControlName="username"
                [class.input-error]="isFieldInvalid('username')"
                class="input"
                placeholder="admin"
              />
              @if (isFieldInvalid('username')) {
                <p class="mt-1 text-sm text-danger-600">El usuario es requerido</p>
              }
            </div>

            <!-- Password (solo al crear) -->
            @if (!usuarioEditando()) {
              <div>
                <label for="password" class="label">
                  Contraseña <span class="text-danger-500">*</span>
                </label>
                <input
                  id="password"
                  type="password"
                  formControlName="password"
                  [class.input-error]="isFieldInvalid('password')"
                  class="input"
                  placeholder="••••••••"
                />
                @if (isFieldInvalid('password')) {
                  <p class="mt-1 text-sm text-danger-600">La contraseña es requerida (mín. 6 caracteres)</p>
                }
              </div>
            }

            <!-- Nombre Completo -->
            <div>
              <label for="nombre_completo" class="label">
                Nombre Completo <span class="text-danger-500">*</span>
              </label>
              <input
                id="nombre_completo"
                type="text"
                formControlName="nombre_completo"
                [class.input-error]="isFieldInvalid('nombre_completo')"
                class="input"
                placeholder="Juan Pérez"
              />
              @if (isFieldInvalid('nombre_completo')) {
                <p class="mt-1 text-sm text-danger-600">El nombre es requerido</p>
              }
            </div>

            <!-- Email -->
            <div>
              <label for="email" class="label">
                Email <span class="text-danger-500">*</span>
              </label>
              <input
                id="email"
                type="email"
                formControlName="email"
                [class.input-error]="isFieldInvalid('email')"
                class="input"
                placeholder="usuario@ejemplo.com"
              />
              @if (isFieldInvalid('email')) {
                <p class="mt-1 text-sm text-danger-600">Email válido es requerido</p>
              }
            </div>

            <!-- Rol -->
            <div>
              <label for="rol" class="label">
                Rol <span class="text-danger-500">*</span>
              </label>
              <select
                id="rol"
                formControlName="rol"
                class="input"
              >
                <option value="usuario">Usuario</option>
                <option value="admin">Administrador</option>
              </select>
            </div>

            <!-- Activo (solo al editar) -->
            @if (usuarioEditando()) {
              <div>
                <label class="label">Estado</label>
                <div class="flex items-center space-x-4 mt-2">
                  <label class="flex items-center cursor-pointer">
                    <input
                      type="radio"
                      formControlName="activo"
                      [value]="true"
                      class="h-4 w-4 text-primary-600"
                    />
                    <span class="ml-2 text-sm">Activo</span>
                  </label>
                  <label class="flex items-center cursor-pointer">
                    <input
                      type="radio"
                      formControlName="activo"
                      [value]="false"
                      class="h-4 w-4 text-primary-600"
                    />
                    <span class="ml-2 text-sm">Inactivo</span>
                  </label>
                </div>
              </div>
            }
          </div>

          <!-- Botones -->
          <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            @if (usuarioEditando()) {
              <button
                type="button"
                (click)="cancelarEdicion()"
                class="btn-secondary"
              >
                Cancelar
              </button>
            }
            <button
              type="submit"
              [disabled]="usuarioForm.invalid || isSaving()"
              class="btn-primary"
            >
              @if (isSaving()) {
                <svg class="animate-spin h-5 w-5 inline-block mr-2" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Guardando...
              } @else {
                @if (usuarioEditando()) {
                  Actualizar Usuario
                } @else {
                  Crear Usuario
                }
              }
            </button>
          </div>
        </form>
      </div>

      <!-- LISTA DE USUARIOS -->
      <div class="card overflow-hidden p-0">
        <div class="p-6 border-b border-gray-200">
          <h2 class="text-xl font-bold text-gray-900">Usuarios Registrados</h2>
        </div>

        @if (isLoading()) {
          <div class="flex justify-center items-center py-12">
            <svg class="animate-spin h-10 w-10 text-primary-600" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          </div>
        } @else {
          <div class="overflow-x-auto">
            <table class="table">
              <thead>
                <tr>
                  <th>Usuario</th>
                  <th>Nombre Completo</th>
                  <th>Email</th>
                  <th>Rol</th>
                  <th>Estado</th>
                  <th>Fecha Creación</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                @for (usuario of usuarios(); track usuario.id) {
                  <tr>
                    <td class="font-medium">{{ usuario.username }}</td>
                    <td>{{ usuario.nombre_completo }}</td>
                    <td class="text-sm">{{ usuario.email }}</td>
                    <td>
                      @if (usuario.rol === 'admin') {
                        <span class="badge badge-warning">Admin</span>
                      } @else {
                        <span class="badge badge-info">Usuario</span>
                      }
                    </td>
                    <td>
                      @if (usuario.activo) {
                        <span class="badge badge-success">Activo</span>
                      } @else {
                        <span class="badge badge-danger">Inactivo</span>
                      }
                    </td>
                    <td class="text-sm">{{ usuario.fecha_creacion | date:'dd/MM/yyyy' }}</td>
                    <td>
                      <div class="flex items-center space-x-2">
                        <button
                          (click)="editarUsuario(usuario)"
                          class="text-warning-600 hover:text-warning-900"
                          title="Editar"
                        >
                          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                          </svg>
                        </button>

                        @if (!esUsuarioActual(usuario.id)) {
                          <button
                            (click)="confirmarEliminar(usuario)"
                            class="text-danger-600 hover:text-danger-900"
                            title="Eliminar"
                          >
                            <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                            </svg>
                          </button>
                        }
                      </div>
                    </td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        }
      </div>

      <!-- MODAL ELIMINAR -->
      @if (usuarioAEliminar()) {
        <div class="fixed inset-0 bg-gray-900 bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div class="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
            <h3 class="text-lg font-bold text-gray-900 mb-4">Confirmar Eliminación</h3>
            <p class="text-sm text-gray-600 mb-6">
              ¿Está seguro que desea eliminar al usuario <strong>{{ usuarioAEliminar()!.username }}</strong>?
              Esta acción no se puede deshacer.
            </p>
            <div class="flex justify-end space-x-3">
              <button
                (click)="cancelarEliminar()"
                [disabled]="isDeleting()"
                class="btn-secondary"
              >
                Cancelar
              </button>
              <button
                (click)="eliminarUsuario()"
                [disabled]="isDeleting()"
                class="btn-danger"
              >
                @if (isDeleting()) {
                  <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                } @else {
                  Eliminar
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
export class GestionarUsuariosComponent implements OnInit {
  private fb = inject(FormBuilder);
  private usuariosService = inject(UsuariosService);
  private authService = inject(AuthService);

  usuarioForm!: FormGroup;
  usuarios = signal<Usuario[]>([]);
  
  isLoading = signal(true);
  isSaving = signal(false);
  isDeleting = signal(false);
  successMessage = signal('');
  errorMessage = signal('');

  usuarioEditando = signal<Usuario | null>(null);
  usuarioAEliminar = signal<Usuario | null>(null);

  ngOnInit(): void {
    this.inicializarFormulario();
    this.cargarUsuarios();
  }

  inicializarFormulario(): void {
    this.usuarioForm = this.fb.group({
      username: ['', Validators.required],
      password: ['', [Validators.required, Validators.minLength(6)]],
      nombre_completo: ['', Validators.required],
      email: ['', [Validators.required, Validators.email]],
      rol: ['usuario', Validators.required],
      activo: [true]
    });
  }

  cargarUsuarios(): void {
    this.isLoading.set(true);
    this.usuariosService.getUsuarios().subscribe({
      next: (data) => {
        this.usuarios.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar usuarios:', error);
        this.errorMessage.set('Error al cargar los usuarios');
        this.isLoading.set(false);
      }
    });
  }

  guardarUsuario(): void {
    if (this.usuarioForm.invalid || this.isSaving()) {
      return;
    }

    this.isSaving.set(true);
    this.successMessage.set('');
    this.errorMessage.set('');

    if (this.usuarioEditando()) {
      // Actualizar
      const { password, ...data } = this.usuarioForm.value;
      
      this.usuariosService.updateUsuario(this.usuarioEditando()!.id, data).subscribe({
        next: (usuario) => {
          console.log('✅ Usuario actualizado:', usuario);
          this.successMessage.set('Usuario actualizado correctamente');
          this.isSaving.set(false);
          this.cancelarEdicion();
          this.cargarUsuarios();
        },
        error: (error) => {
          console.error('❌ Error al actualizar:', error);
          this.errorMessage.set(error.message || 'Error al actualizar el usuario');
          this.isSaving.set(false);
        }
      });
    } else {
      // Crear
      const data: UsuarioCreate = this.usuarioForm.value;
      
      this.usuariosService.createUsuario(data).subscribe({
        next: (usuario) => {
          console.log('✅ Usuario creado:', usuario);
          this.successMessage.set('Usuario creado correctamente');
          this.isSaving.set(false);
          this.usuarioForm.reset({ rol: 'usuario', activo: true });
          this.cargarUsuarios();
        },
        error: (error) => {
          console.error('❌ Error al crear:', error);
          this.errorMessage.set(error.message || 'Error al crear el usuario');
          this.isSaving.set(false);
        }
      });
    }
  }

  editarUsuario(usuario: Usuario): void {
    this.usuarioEditando.set(usuario);
    this.usuarioForm.patchValue({
      username: usuario.username,
      nombre_completo: usuario.nombre_completo,
      email: usuario.email,
      rol: usuario.rol,
      activo: usuario.activo
    });
    
    // Remover validación de password al editar
    this.usuarioForm.get('password')?.clearValidators();
    this.usuarioForm.get('password')?.updateValueAndValidity();
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  cancelarEdicion(): void {
    this.usuarioEditando.set(null);
    this.usuarioForm.reset({ rol: 'usuario', activo: true });
    this.usuarioForm.get('password')?.setValidators([Validators.required, Validators.minLength(6)]);
    this.usuarioForm.get('password')?.updateValueAndValidity();
  }

  confirmarEliminar(usuario: Usuario): void {
    this.usuarioAEliminar.set(usuario);
  }

  cancelarEliminar(): void {
    this.usuarioAEliminar.set(null);
  }

  eliminarUsuario(): void {
    const usuario = this.usuarioAEliminar();
    if (!usuario) return;

    this.isDeleting.set(true);
    this.usuariosService.deleteUsuario(usuario.id).subscribe({
      next: () => {
        console.log('✅ Usuario eliminado');
        this.successMessage.set('Usuario eliminado correctamente');
        this.isDeleting.set(false);
        this.usuarioAEliminar.set(null);
        this.cargarUsuarios();
      },
      error: (error) => {
        console.error('❌ Error al eliminar:', error);
        this.errorMessage.set(error.message || 'Error al eliminar el usuario');
        this.isDeleting.set(false);
      }
    });
  }

  esUsuarioActual(id: number): boolean {
    return this.authService.getUserValue()?.id === id;
  }

  isFieldInvalid(fieldName: string): boolean {
    const field = this.usuarioForm.get(fieldName);
    return !!(field && field.invalid && (field.dirty || field.touched));
  }
}