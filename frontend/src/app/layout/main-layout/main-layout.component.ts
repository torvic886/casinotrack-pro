import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterOutlet, RouterLink, RouterLinkActive, Router } from '@angular/router';
import { AuthService } from '@core/services/auth.service';

@Component({
  selector: 'app-main-layout',
  standalone: true,
  imports: [CommonModule, RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <div class="min-h-screen bg-gray-50">
      
      <!-- NAVBAR -->
      <nav class="bg-white shadow-sm border-b border-gray-200 fixed w-full z-30 top-0">
        <div class="px-4 sm:px-6 lg:px-8">
          <div class="flex justify-between h-16">
            
            <!-- LEFT: Logo + Menu Toggle -->
            <div class="flex items-center">
              <button
                (click)="toggleSidebar()"
                class="p-2 rounded-md text-gray-500 hover:text-gray-700 hover:bg-gray-100 focus:outline-none lg:hidden"
              >
                <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              </button>
              
              <div class="flex-shrink-0 flex items-center ml-4 lg:ml-0">
                <div class="h-8 w-8 bg-primary-600 rounded-lg flex items-center justify-center">
                  <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <span class="ml-3 text-xl font-bold text-gray-900 hidden sm:block">CasinoTrack Pro</span>
              </div>
            </div>

            <!-- RIGHT: Usuario + Logout -->
            <div class="flex items-center">
              @if (currentUser(); as user) {
                <div class="flex items-center space-x-4">
                  <div class="hidden md:block text-right">
                    <p class="text-sm font-medium text-gray-900">{{ user.nombre_completo }}</p>
                    <p class="text-xs text-gray-500">
                      <span [class.badge-success]="user.rol === 'admin'" 
                            [class.badge-info]="user.rol === 'usuario'"
                            class="badge">
                        {{ user.rol === 'admin' ? 'Administrador' : 'Usuario' }}
                      </span>
                    </p>
                  </div>
                  
                  <button
                    (click)="logout()"
                    class="p-2 rounded-md text-gray-500 hover:text-danger-600 hover:bg-danger-50 focus:outline-none transition-colors"
                    title="Cerrar sesión"
                  >
                    <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                    </svg>
                  </button>
                </div>
              }
            </div>
          </div>
        </div>
      </nav>

      <!-- SIDEBAR -->
      <div class="flex pt-16">
        
        <!-- Overlay para móvil -->
        @if (sidebarOpen() && isMobile()) {
          <div
            (click)="closeSidebar()"
            class="fixed inset-0 bg-gray-900 bg-opacity-50 z-20 lg:hidden"
          ></div>
        }

        <!-- Sidebar -->
        <aside
          [class.translate-x-0]="sidebarOpen()"
          [class.-translate-x-full]="!sidebarOpen()"
          class="fixed left-0 top-16 h-[calc(100vh-4rem)] w-64 bg-white border-r border-gray-200 z-20 transform transition-transform duration-300 ease-in-out lg:translate-x-0 overflow-y-auto"
        >
          <nav class="px-3 py-4 space-y-1">
            
            <!-- Dashboard -->
            <a
              routerLink="/dashboard"
              routerLinkActive="bg-primary-50 text-primary-700"
              [routerLinkActiveOptions]="{exact: false}"
              (click)="onLinkClick()"
              class="flex items-center px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors group"
            >
              <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
              </svg>
              Dashboard
            </a>

            <!-- Máquinas -->
            <a
              routerLink="/maquinas"
              routerLinkActive="bg-primary-50 text-primary-700"
              [routerLinkActiveOptions]="{exact: false}"
              (click)="onLinkClick()"
              class="flex items-center px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
            >
              <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
              </svg>
              Máquinas
            </a>

            <!-- Recaudos -->
            <div class="space-y-1">
              <button
                (click)="toggleRecaudosMenu()"
                class="w-full flex items-center justify-between px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
              >
                <div class="flex items-center">
                  <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  Recaudos
                </div>
                <svg
                  [class.rotate-180]="recaudosMenuOpen()"
                  class="h-4 w-4 transition-transform"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              
              @if (recaudosMenuOpen()) {
                <div class="ml-8 space-y-1">
                  <a
                    routerLink="/recaudos/registrar"
                    routerLinkActive="bg-primary-50 text-primary-700"
                    (click)="onLinkClick()"
                    class="block px-4 py-2 text-sm rounded-lg text-gray-600 hover:bg-gray-100"
                  >
                    Registrar
                  </a>
                  <a
                    routerLink="/recaudos/historial"
                    routerLinkActive="bg-primary-50 text-primary-700"
                    (click)="onLinkClick()"
                    class="block px-4 py-2 text-sm rounded-lg text-gray-600 hover:bg-gray-100"
                  >
                    Historial
                  </a>
                </div>
              }
            </div>

            <!-- Reportes -->
            <div class="space-y-1">
              <button
                (click)="toggleReportesMenu()"
                class="w-full flex items-center justify-between px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
              >
                <div class="flex items-center">
                  <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Reportes
                </div>
                <svg
                  [class.rotate-180]="reportesMenuOpen()"
                  class="h-4 w-4 transition-transform"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              
              @if (reportesMenuOpen()) {
                <div class="ml-8 space-y-1">
                  <a
                    routerLink="/reportes/generar"
                    routerLinkActive="bg-primary-50 text-primary-700"
                    (click)="onLinkClick()"
                    class="block px-4 py-2 text-sm rounded-lg text-gray-600 hover:bg-gray-100"
                  >
                    Generar
                  </a>
                  <a
                    routerLink="/reportes/historial"
                    routerLinkActive="bg-primary-50 text-primary-700"
                    (click)="onLinkClick()"
                    class="block px-4 py-2 text-sm rounded-lg text-gray-600 hover:bg-gray-100"
                  >
                    Historial
                  </a>
                </div>
              }
            </div>

            <!-- Chat IA -->
            <a
              routerLink="/chat-ia"
              routerLinkActive="bg-primary-50 text-primary-700"
              [routerLinkActiveOptions]="{exact: false}"
              (click)="onLinkClick()"
              class="flex items-center px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
            >
              <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
              Chat IA
            </a>

            @if (isAdmin()) {
              <!-- Divider -->
              <div class="border-t border-gray-200 my-2"></div>

              <!-- Configuraciones (Admin) -->
              <a
                routerLink="/configuraciones"
                routerLinkActive="bg-primary-50 text-primary-700"
                [routerLinkActiveOptions]="{exact: false}"
                (click)="onLinkClick()"
                class="flex items-center px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
              >
                <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                Configuraciones
              </a>

              <!-- Auditoría (Admin) -->
              <a
                routerLink="/auditoria"
                routerLinkActive="bg-primary-50 text-primary-700"
                [routerLinkActiveOptions]="{exact: false}"
                (click)="onLinkClick()"
                class="flex items-center px-4 py-3 text-sm font-medium rounded-lg text-gray-700 hover:bg-gray-100 transition-colors"
              >
                <svg class="mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Auditoría
              </a>
            }
          </nav>
        </aside>

        <!-- MAIN CONTENT -->
        <main class="flex-1 lg:ml-64 p-6">
          <router-outlet />
        </main>
      </div>
    </div>
  `,
  styles: []
})
export class MainLayoutComponent implements OnInit {
  private authService = inject(AuthService);
  private router = inject(Router);

  sidebarOpen = signal(true);
  recaudosMenuOpen = signal(false);
  reportesMenuOpen = signal(false);
  currentUser = this.authService.currentUser;

  ngOnInit(): void {
    // En móvil, cerrar sidebar por defecto
    if (this.isMobile()) {
      this.sidebarOpen.set(false);
    }
  }

  toggleSidebar(): void {
    this.sidebarOpen.update(value => !value);
  }

  closeSidebar(): void {
    if (this.isMobile()) {
      this.sidebarOpen.set(false);
    }
  }

  onLinkClick(): void {
    this.closeSidebar();
  }

  toggleRecaudosMenu(): void {
    this.recaudosMenuOpen.update(value => !value);
  }

  toggleReportesMenu(): void {
    this.reportesMenuOpen.update(value => !value);
  }

  isMobile(): boolean {
    return window.innerWidth < 1024;
  }

  isAdmin(): boolean {
    return this.authService.isAdmin();
  }

  logout(): void {
    if (confirm('¿Está seguro que desea cerrar sesión?')) {
      this.authService.logout();
    }
  }
}