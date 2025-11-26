import { Injectable } from '@angular/core';
import { environment } from '@environments/environment';

@Injectable({
  providedIn: 'root'
})
export class StorageService {

  // ==================== TOKEN ====================
  
  setToken(token: string): void {
    localStorage.setItem(environment.tokenKey, token);
  }

  getToken(): string | null {
    return localStorage.getItem(environment.tokenKey);
  }

  removeToken(): void {
    localStorage.removeItem(environment.tokenKey);
  }

  // ==================== REFRESH TOKEN ====================
  
  setRefreshToken(token: string): void {
    localStorage.setItem(environment.refreshTokenKey, token);
  }

  getRefreshToken(): string | null {
    return localStorage.getItem(environment.refreshTokenKey);
  }

  removeRefreshToken(): void {
    localStorage.removeItem(environment.refreshTokenKey);
  }

  // ==================== USUARIO ====================
  
  setUser(user: any): void {
    localStorage.setItem(environment.userKey, JSON.stringify(user));
  }

  getUser(): any | null {
    const user = localStorage.getItem(environment.userKey);
    return user ? JSON.parse(user) : null;
  }

  removeUser(): void {
    localStorage.removeItem(environment.userKey);
  }

  // ==================== LIMPIAR TODO ====================
  
  clearAll(): void {
    this.removeToken();
    this.removeRefreshToken();
    this.removeUser();
  }

  // ==================== UTILIDADES ====================
  
  isAuthenticated(): boolean {
    return !!this.getToken();
  }

  getUserRole(): string | null {
    const user = this.getUser();
    return user ? user.rol : null;
  }

  isAdmin(): boolean {
    return this.getUserRole() === 'admin';
  }
}