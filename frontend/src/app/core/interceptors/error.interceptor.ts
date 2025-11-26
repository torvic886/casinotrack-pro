import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, throwError, switchMap } from 'rxjs';
import { AuthService } from '@core/services/auth.service';
import { Router } from '@angular/router';

export const errorInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  return next(req).pipe(
    catchError((error: HttpErrorResponse) => {
      let errorMessage = 'Ha ocurrido un error desconocido';

      if (error.error instanceof ErrorEvent) {
        // Error del cliente
        errorMessage = `Error: ${error.error.message}`;
      } else {
        // Error del servidor
        switch (error.status) {
          case 400:
            errorMessage = error.error?.detail || 'Solicitud incorrecta';
            break;
          case 401:
            // Token expirado - intentar refresh
            if (!req.url.includes('/auth/refresh') && !req.url.includes('/auth/login')) {
              return authService.refreshToken().pipe(
                switchMap(() => {
                  // Reintentar la petición original con el nuevo token
                  const clonedRequest = req.clone({
                    setHeaders: {
                      Authorization: `Bearer ${authService.getToken()}`
                    }
                  });
                  return next(clonedRequest);
                }),
                catchError((refreshError) => {
                  // Si el refresh falla, logout
                  authService.logout();
                  return throwError(() => refreshError);
                })
              );
            }
            errorMessage = 'No autorizado. Por favor inicie sesión nuevamente.';
            authService.logout();
            break;
          case 403:
            errorMessage = 'No tiene permisos para realizar esta acción';
            break;
          case 404:
            errorMessage = 'Recurso no encontrado';
            break;
          case 422:
            errorMessage = error.error?.detail || 'Error de validación';
            if (Array.isArray(error.error?.detail)) {
              const validationErrors = error.error.detail
                .map((err: any) => `${err.loc?.join('.')}: ${err.msg}`)
                .join(', ');
              errorMessage = `Errores de validación: ${validationErrors}`;
            }
            break;
          case 500:
            errorMessage = 'Error interno del servidor. Intente nuevamente más tarde.';
            break;
          case 503:
            errorMessage = 'Servicio no disponible. Intente nuevamente más tarde.';
            break;
          default:
            errorMessage = error.error?.detail || `Error del servidor: ${error.status}`;
        }
      }

      console.error('Error HTTP:', {
        status: error.status,
        message: errorMessage,
        url: req.url,
        error: error.error
      });

      return throwError(() => ({
        status: error.status,
        message: errorMessage,
        originalError: error
      }));
    })
  );
};