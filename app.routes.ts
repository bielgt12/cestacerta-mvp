import { Routes } from '@angular/router';

import { exigirLogin } from './nucleo/autenticacao';
import { Busca } from './paginas/busca';
import { Ficha } from './paginas/ficha';
import { Login } from './paginas/login';
import { Resultado } from './paginas/resultado';

export const routes: Routes = [
  { path: 'login', component: Login, title: 'Entrar – CestaCerta' },
  { path: '', component: Busca, canActivate: [exigirLogin], title: 'Buscar família – CestaCerta' },
  { path: 'familia/:id', component: Ficha, canActivate: [exigirLogin], title: 'Ficha da família – CestaCerta' },
  { path: 'resultado', component: Resultado, canActivate: [exigirLogin], title: 'Resultado – CestaCerta' },
  { path: '**', redirectTo: '' },
];
