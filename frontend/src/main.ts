// src/main.ts

import { bootstrapApplication } from '@angular/platform-browser';
import { AppComponent } from './app/app.component';
import { appConfig } from './app/app.config';

// 👇 IMPORTANTE: agregar estas dos líneas
import { registerLocaleData } from '@angular/common';
import localeEs from '@angular/common/locales/es';

// Registrar data del locale español
registerLocaleData(localeEs);

bootstrapApplication(AppComponent, appConfig)
  .catch((err) => console.error(err));