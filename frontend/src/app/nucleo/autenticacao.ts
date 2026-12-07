import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';

import { SessaoService } from './sessao.service';

/** Envia o token em todas as chamadas e volta ao login se a sessão expirar. */
export const autenticacaoInterceptor: HttpInterceptorFn = (requisicao, proximo) => {
  const sessao = inject(SessaoService);
  const router = inject(Router);
  const token = sessao.token();

  const comToken = token
    ? requisicao.clone({ setHeaders: { Authorization: `Bearer ${token}` } })
    : requisicao;

  return proximo(comToken).pipe(
    catchError((erro: HttpErrorResponse) => {
      if (erro.status === 401 && !requisicao.url.endsWith('/auth/login')) {
        sessao.limpar();
        router.navigate(['/login']);
      }
      return throwError(() => erro);
    }),
  );
};

export const exigirLogin: CanActivateFn = () => {
  const sessao = inject(SessaoService);
  return sessao.token() ? true : inject(Router).createUrlTree(['/login']);
};
