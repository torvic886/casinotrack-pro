// src/app/features/chat-ia/chat-ia.component.ts

import { Component, OnInit, inject, signal, ViewChild, ElementRef, AfterViewChecked } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators, FormsModule } from '@angular/forms';
import { ChatIaService, ChatResponse, MaquinaBajoRendimiento } from '../../core/services/chat-ia.service';
import { MaquinasService } from '../../core/services/maquinas.service';
import { MaquinaSimple } from '../../shared/models/maquina.model';

interface Mensaje {
  tipo: 'usuario' | 'ia' | 'sistema';
  contenido: string;
  timestamp: Date;
  metadata?: any;
}

@Component({
  selector: 'app-chat-ia',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, FormsModule],
  template: `
    <div class="max-w-6xl mx-auto space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">🤖 Chat IA - Asistente Inteligente</h1>
          <p class="mt-1 text-sm text-gray-600">
            Analiza datos, obtén recomendaciones y consulta sobre el rendimiento de las máquinas
          </p>
        </div>
        <div class="flex space-x-2">
          <button
            (click)="detectarBajoRendimiento()"
            [disabled]="isLoading()"
            class="btn-warning btn-sm"
            title="Detectar máquinas con bajo rendimiento"
          >
            <svg class="inline-block h-4 w-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Detectar Bajo Rendimiento
          </button>
          <button
            (click)="limpiarChat()"
            class="btn-secondary btn-sm"
          >
            <svg class="inline-block h-4 w-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
            Limpiar Chat
          </button>
        </div>
      </div>

      <!-- ACCIONES RÁPIDAS -->
      <div class="card">
        <h3 class="text-sm font-semibold text-gray-700 mb-3">Acciones Rápidas</h3>
        <div class="flex flex-wrap gap-2">
          <button
            (click)="preguntaRapida('¿Cuáles son las 5 mejores máquinas del mes?')"
            class="btn-sm bg-blue-50 text-blue-700 hover:bg-blue-100"
          >
            Top 5 Máquinas
          </button>
          <button
            (click)="preguntaRapida('¿Cuál es el total de utilidades del mes actual?')"
            class="btn-sm bg-green-50 text-green-700 hover:bg-green-100"
          >
            Utilidades del Mes
          </button>
          <button
            (click)="preguntaRapida('Dame un resumen del estado actual del sistema')"
            class="btn-sm bg-purple-50 text-purple-700 hover:bg-purple-100"
          >
            Estado del Sistema
          </button>
          <button
            (click)="preguntaRapida('¿Qué máquinas requieren atención?')"
            class="btn-sm bg-orange-50 text-orange-700 hover:bg-orange-100"
          >
            Máquinas con Atención
          </button>
        </div>
      </div>

      <!-- ANALIZAR MÁQUINA ESPECÍFICA -->
      <div class="card">
        <h3 class="text-sm font-semibold text-gray-700 mb-3">Analizar Máquina Específica</h3>
        <div class="flex space-x-3">
          <select
            [(ngModel)]="maquinaSeleccionada"
            class="input flex-1"
          >
            <option value="">-- Selecciona una máquina --</option>
            @for (maquina of maquinasDisponibles(); track maquina.id) {
              <option [value]="maquina.nombre">{{ maquina.nombre }}</option>
            }
          </select>
          <button
            (click)="analizarMaquina()"
            [disabled]="!maquinaSeleccionada || isLoading()"
            class="btn-primary"
          >
            <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            Analizar
          </button>
        </div>
      </div>

      <!-- ÁREA DE CHAT -->
      <div class="card p-0 flex flex-col" style="height: 600px;">
        
        <!-- Mensajes -->
        <div #chatContainer class="flex-1 overflow-y-auto p-6 space-y-4">
          
          @if (mensajes().length === 0) {
            <div class="text-center py-12">
              <div class="mx-auto w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mb-4">
                <svg class="h-8 w-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                </svg>
              </div>
              <h3 class="text-lg font-semibold text-gray-900 mb-2">
                ¡Hola! Soy tu asistente IA
              </h3>
              <p class="text-sm text-gray-600 max-w-md mx-auto">
                Puedo ayudarte a analizar el rendimiento de las máquinas, detectar problemas,
                generar recomendaciones y responder preguntas sobre tus datos.
              </p>
            </div>
          }

          @for (mensaje of mensajes(); track mensaje.timestamp) {
            <div 
              class="flex"
              [class.justify-end]="mensaje.tipo === 'usuario'"
              [class.justify-start]="mensaje.tipo === 'ia' || mensaje.tipo === 'sistema'"
            >
              <div 
                class="max-w-3xl rounded-lg p-4"
                [class.bg-primary-600]="mensaje.tipo === 'usuario'"
                [class.text-white]="mensaje.tipo === 'usuario'"
                [class.bg-gray-100]="mensaje.tipo === 'ia'"
                [class.text-gray-900]="mensaje.tipo === 'ia'"
                [class.bg-blue-50]="mensaje.tipo === 'sistema'"
                [class.text-blue-900]="mensaje.tipo === 'sistema'"
                [class.border]="mensaje.tipo === 'sistema'"
                [class.border-blue-200]="mensaje.tipo === 'sistema'"
              >
                <!-- Icono -->
                <div class="flex items-start space-x-3">
                  @if (mensaje.tipo === 'ia') {
                    <div class="flex-shrink-0">
                      <div class="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center">
                        <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                        </svg>
                      </div>
                    </div>
                  }
                  @if (mensaje.tipo === 'sistema') {
                    <div class="flex-shrink-0">
                      <svg class="h-5 w-5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                      </svg>
                    </div>
                  }
                  
                  <div class="flex-1">
                    <p class="text-sm whitespace-pre-wrap">{{ mensaje.contenido }}</p>
                    
                    <!-- Metadata (para bajo rendimiento) -->
                    @if (mensaje.metadata?.maquinas) {
                      <div class="mt-3 space-y-2">
                        @for (maquina of mensaje.metadata.maquinas; track maquina.maquina_id) {
                          <div class="bg-white rounded p-3 text-gray-900 text-xs">
                            <div class="flex justify-between items-start mb-2">
                              <p class="font-semibold">{{ maquina.maquina_nombre }}</p>
                              <span class="badge badge-danger">{{ maquina.porcentaje_rendimiento | number:'1.0-0' }}%</span>
                            </div>
                            <p class="text-gray-600 mb-2">{{ maquina.analisis }}</p>
                            @if (maquina.recomendaciones?.length > 0) {
                              <div class="mt-2">
                                <p class="font-medium text-gray-700 mb-1">Recomendaciones:</p>
                                <ul class="list-disc list-inside space-y-1">
                                  @for (rec of maquina.recomendaciones; track rec) {
                                    <li class="text-gray-600">{{ rec }}</li>
                                  }
                                </ul>
                              </div>
                            }
                          </div>
                        }
                      </div>
                    }

                    <p class="text-xs opacity-75 mt-2">
                      {{ mensaje.timestamp | date:'HH:mm' }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          }

          @if (isLoading()) {
            <div class="flex justify-start">
              <div class="bg-gray-100 rounded-lg p-4">
                <div class="flex items-center space-x-2">
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
              </div>
            </div>
          }
        </div>

        <!-- Formulario de entrada -->
        <div class="border-t border-gray-200 p-4">
          <form [formGroup]="chatForm" (ngSubmit)="enviarMensaje()" class="flex space-x-3">
            <input
              type="text"
              formControlName="mensaje"
              placeholder="Escribe tu pregunta aquí..."
              class="input flex-1"
              [disabled]="isLoading()"
            />
            <button
              type="submit"
              [disabled]="chatForm.invalid || isLoading()"
              class="btn-primary"
            >
              @if (isLoading()) {
                <svg class="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
              } @else {
                <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              }
            </button>
          </form>
        </div>
      </div>

    </div>
  `,
  styles: []
})
export class ChatIaComponent implements OnInit, AfterViewChecked {
  @ViewChild('chatContainer') private chatContainer!: ElementRef;
  
  private fb = inject(FormBuilder);
  private chatIaService = inject(ChatIaService);
  private maquinasService = inject(MaquinasService);

  chatForm!: FormGroup;
  mensajes = signal<Mensaje[]>([]);
  maquinasDisponibles = signal<MaquinaSimple[]>([]);
  
  isLoading = signal(false);
  maquinaSeleccionada = '';
  
  private shouldScrollToBottom = false;

  ngOnInit(): void {
    this.chatForm = this.fb.group({
      mensaje: ['', Validators.required]
    });

    this.cargarMaquinas();
    
    // Mensaje de bienvenida
    this.agregarMensaje('sistema', 
      '¡Bienvenido al Chat IA! Puedo ayudarte con:\n\n' +
      '• Análisis de rendimiento de máquinas\n' +
      '• Detección de bajo rendimiento\n' +
      '• Recomendaciones para optimizar utilidades\n' +
      '• Consultas sobre datos históricos\n' +
      '• Predicciones y tendencias\n\n' +
      'Escribe tu pregunta o usa las acciones rápidas.'
    );
  }

  ngAfterViewChecked(): void {
    if (this.shouldScrollToBottom) {
      this.scrollToBottom();
      this.shouldScrollToBottom = false;
    }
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

  enviarMensaje(): void {
    if (this.chatForm.invalid || this.isLoading()) {
      return;
    }

    const pregunta = this.chatForm.value.mensaje.trim();
    this.agregarMensaje('usuario', pregunta);
    this.chatForm.reset();

    this.isLoading.set(true);

    this.chatIaService.consultarIA({ pregunta }).subscribe({
      next: (response) => {
        this.agregarMensaje('ia', response.respuesta, response.metadata);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al consultar IA:', error);
        this.agregarMensaje('sistema', 
          'Lo siento, hubo un error al procesar tu consulta. ' +
          'Por favor, verifica que el servicio de Gemini esté configurado correctamente.'
        );
        this.isLoading.set(false);
      }
    });
  }

  preguntaRapida(pregunta: string): void {
    this.chatForm.patchValue({ mensaje: pregunta });
    this.enviarMensaje();
  }

  analizarMaquina(): void {
    if (!this.maquinaSeleccionada || this.isLoading()) {
      return;
    }

    this.agregarMensaje('usuario', `Analiza la máquina: ${this.maquinaSeleccionada}`);
    this.isLoading.set(true);

    this.chatIaService.analizarMaquina(this.maquinaSeleccionada).subscribe({
      next: (response) => {
        let mensaje = `📊 Análisis de ${response.maquina_nombre}\n\n`;
        mensaje += `${response.analisis}\n\n`;
        
        if (response.recomendaciones?.length > 0) {
          mensaje += '💡 Recomendaciones:\n';
          response.recomendaciones.forEach((rec, i) => {
            mensaje += `${i + 1}. ${rec}\n`;
          });
        }

        this.agregarMensaje('ia', mensaje);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al analizar máquina:', error);
        this.agregarMensaje('sistema', 
          'Error al analizar la máquina. Verifica que existan recaudos registrados.'
        );
        this.isLoading.set(false);
      }
    });
  }

  detectarBajoRendimiento(): void {
    if (this.isLoading()) return;

    this.agregarMensaje('usuario', 'Detecta máquinas con bajo rendimiento');
    this.isLoading.set(true);

    this.chatIaService.detectarBajoRendimiento().subscribe({
      next: (response) => {
        if (response.length === 0) {
          this.agregarMensaje('ia', 
            '✅ ¡Excelente! No se detectaron máquinas con bajo rendimiento.\n\n' +
            'Todas las máquinas están operando dentro de los parámetros normales.'
          );
        } else {
          this.agregarMensaje('ia', 
            `⚠️ Se detectaron ${response.length} máquina(s) con bajo rendimiento:`,
            { maquinas: response }
          );
        }
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al detectar bajo rendimiento:', error);
        this.agregarMensaje('sistema', 
          'Error al detectar bajo rendimiento. Verifica que existan recaudos registrados.'
        );
        this.isLoading.set(false);
      }
    });
  }

  limpiarChat(): void {
    this.mensajes.set([]);
    this.agregarMensaje('sistema', 
      'Chat limpiado. ¿En qué puedo ayudarte?'
    );
  }

  private agregarMensaje(tipo: 'usuario' | 'ia' | 'sistema', contenido: string, metadata?: any): void {
    this.mensajes.update(msgs => [...msgs, {
      tipo,
      contenido,
      timestamp: new Date(),
      metadata
    }]);
    this.shouldScrollToBottom = true;
  }

  private scrollToBottom(): void {
    try {
      this.chatContainer.nativeElement.scrollTop = this.chatContainer.nativeElement.scrollHeight;
    } catch (err) {
      console.error('Error al hacer scroll:', err);
    }
  }
}