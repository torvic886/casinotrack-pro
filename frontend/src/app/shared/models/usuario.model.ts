export interface Usuario {
  id: number;
  username: string;
  nombre_completo: string;
  email: string;
  rol: 'admin' | 'usuario';
  activo: boolean;
  fecha_creacion: string;
}

export interface UsuarioCreate {
  username: string;
  password: string;
  nombre_completo: string;
  email: string;
  rol: 'admin' | 'usuario';
}

export interface UsuarioUpdate {
  nombre_completo?: string;
  email?: string;
  rol?: 'admin' | 'usuario';
  activo?: boolean;
}

export interface CambiarPasswordRequest {
  password_actual: string;
  password_nueva: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  usuario: Usuario;
}

export interface TokenPayload {
  usuario_id: number;
  username: string;
  rol: 'admin' | 'usuario';
  exp: number;
  type: 'access' | 'refresh';
}