import { Injectable, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap, BehaviorSubject, catchError, of, throwError } from 'rxjs';
import { ApiService } from './api.service';
import { StorageService } from './storage.service';
import { LoginRequest, LoginResponse, Usuario } from '@shared/models/usuario.model';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private apiService = inject(ApiService);
  private storageService = inject(StorageService);
  private router = inject(Router);

  // Estado reactivo del usuario actual
  private currentUserSubject = new BehaviorSubject<Usuario | null>(null);
  public currentUser$ = this.currentUserSubject.asObservable();

  // Signal para usar en componentes standalone
  public isAuthenticated = signal<boolean>(false);
  public currentUser = signal<Usuario | null>(null);

  constructor() {
    this.loadUserFromStorage();
  }

  // ==================== CARGAR USUARIO DEL STORAGE ====================

  private loadUserFromStorage(): void {
    const user = this.storageService.getUser();
    const token = this.storageService.getToken();
    
    if (user && token) {
      this.setCurrentUser(user);
    }
  }

  // ==================== LOGIN ====================

  login(credentials: LoginRequest): Observable<LoginResponse> {
    return this.apiService.post<LoginResponse>('/auth/login', credentials).pipe(
      tap(response => {
        this.storageService.setToken(response.access_token);
        this.storageService.setRefreshToken(response.refresh_token);
        this.storageService.setUser(response.usuario);
        this.setCurrentUser(response.usuario);
      })
    );
  }

  // ==================== LOGOUT ====================

  logout(): void {
    // Llamar al endpoint de logout (opcional, depende del backend)
    this.apiService.post('/auth/logout', {}).pipe(
      catchError(() => of(null))
    ).subscribe();

    // Limpiar storage y estado
    this.storageService.clearAll();
    this.setCurrentUser(null);
    this.router.navigate(['/auth/login']);
  }

  // ==================== REFRESH TOKEN ====================

  refreshToken(): Observable<LoginResponse> {
    const refreshToken = this.storageService.getRefreshToken();
    
    if (!refreshToken) {
      return throwError(() => new Error('No refresh token available'));
    }

    return this.apiService.post<LoginResponse>('/auth/refresh', {
      refresh_token: refreshToken
    }).pipe(
      tap(response => {
        this.storageService.setToken(response.access_token);
        this.storageService.setRefreshToken(response.refresh_token);
        this.storageService.setUser(response.usuario);
        this.setCurrentUser(response.usuario);
      }),
      catchError(error => {
        this.logout();
        return throwError(() => error);
      })
    );
  }

  // ==================== VERIFICAR TOKEN ====================

  verifyToken(): Observable<any> {
    return this.apiService.get('/auth/verify');
  }

  // ==================== OBTENER USUARIO ACTUAL ====================

  getCurrentUser(): Observable<Usuario> {
    return this.apiService.get<Usuario>('/auth/me');
  }

  // ==================== SETEAR USUARIO ACTUAL ====================

  private setCurrentUser(user: Usuario | null): void {
    this.currentUserSubject.next(user);
    this.currentUser.set(user);
    this.isAuthenticated.set(!!user);
  }

  // ==================== UTILIDADES ====================

  isLoggedIn(): boolean {
    return this.storageService.isAuthenticated();
  }

  isAdmin(): boolean {
    return this.storageService.isAdmin();
  }

  getUserRole(): string | null {
    return this.storageService.getUserRole();
  }

  getToken(): string | null {
    return this.storageService.getToken();
  }

  getUserValue(): Usuario | null {
    return this.currentUserSubject.value;
  }
}