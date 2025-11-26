
import { Routes } from '@angular/router';
import { authGuard } from '@core/guards/auth.guard';
import { adminGuard } from '@core/guards/admin.guard';

export const routes: Routes = [
  // ==================== REDIRECCIÓN INICIAL ====================
  {
    path: '',
    redirectTo: '/dashboard',
    pathMatch: 'full'
  },

  // ==================== AUTH (Sin protección) ====================
  {
    path: 'auth',
    loadComponent: () => import('./layout/auth-layout/auth-layout.component')
      .then(m => m.AuthLayoutComponent),
    children: [
      {
        path: 'login',
        loadComponent: () => import('./features/auth/login/login.component')
          .then(m => m.LoginComponent)
      },
      {
        path: '',
        redirectTo: 'login',
        pathMatch: 'full'
      }
    ]
  },

  // ==================== RUTAS PROTEGIDAS ====================
  {
    path: '',
    canActivate: [authGuard],
    loadComponent: () => import('./layout/main-layout/main-layout.component')
      .then(m => m.MainLayoutComponent),
    children: [
      // DASHBOARD
      {
        path: 'dashboard',
        loadComponent: () => import('./features/dashboard/dashboard.component')
          .then(m => m.DashboardComponent)
      },

      // MÁQUINAS
      {
        path: 'maquinas',
        children: [
          {
            path: '',
            loadComponent: () => import('./features/maquinas/lista-maquinas/lista-maquinas.component')
              .then(m => m.ListaMaquinasComponent)
          },
          {
            path: 'crear',
            canActivate: [adminGuard],
            loadComponent: () => import('./features/maquinas/crear-maquina/crear-maquina.component')
              .then(m => m.CrearMaquinaComponent)
          },
          {
            path: ':id',
            loadComponent: () => import('./features/maquinas/detalle-maquina/detalle-maquina.component')
              .then(m => m.DetalleMaquinaComponent)
          },
          {
            path: ':id/editar',
            canActivate: [adminGuard],
            loadComponent: () => import('./features/maquinas/editar-maquina/editar-maquina.component')
              .then(m => m.EditarMaquinaComponent)
          }
        ]
      },

      // RECAUDOS
      {
        path: 'recaudos',
        children: [
          {
            path: 'registrar',
            loadComponent: () => import('./features/recaudos/registrar-recaudo/registrar-recaudo.component')
              .then(m => m.RegistrarRecaudoComponent)
          },
          {
            path: 'historial',   // ✔ CORREGIDO
            loadComponent: () =>
              import('./features/recaudos/historial-recaudos/historial-recaudos.component')
                .then(m => m.HistorialRecaudosComponent)
          },
          {
            path: ':id',
            loadComponent: () => import('./features/recaudos/detalle-recaudo/detalle-recaudo.component')
              .then(m => m.DetalleRecaudoComponent)
          }
        ]
      },

      // REPORTES
      {
        path: 'reportes',
        children: [
          {
            path: 'generar',
            loadComponent: () => import('./features/reportes/generar-reporte/generar-reporte.component')
              .then(m => m.GenerarReporteComponent)
          },
          {
            path: 'historial',
            loadComponent: () => import('./features/reportes/historial-reportes/historial-reportes.component')
              .then(m => m.HistorialReportesComponent)
          }
        ]
      },

      // CONFIGURACIONES (Solo Admin)
      {
        path: 'configuraciones',
        canActivate: [adminGuard],
        children: [
          {
            path: '',
            loadComponent: () => import('./features/configuraciones/configuraciones.component')
              .then(m => m.ConfiguracionesComponent)
          },
          {
            path: 'usuarios',
            loadComponent: () => import('./features/configuraciones/gestionar-usuarios/gestionar-usuarios.component')
              .then(m => m.GestionarUsuariosComponent)
          }
        ]
      },

      // CHAT IA
      {
        path: 'chat-ia',
        loadComponent: () => import('./features/chat-ia/chat-ia.component')
          .then(m => m.ChatIaComponent)
      },

      // AUDITORÍA (Solo Admin)
      {
        path: 'auditoria',
        canActivate: [adminGuard],
        loadComponent: () => import('./features/auditoria/auditoria.component')
          .then(m => m.AuditoriaComponent)
      }
    ]
  },

  // ==================== 404 ====================
  {
    path: '**',
    redirectTo: '/dashboard'
  }
];