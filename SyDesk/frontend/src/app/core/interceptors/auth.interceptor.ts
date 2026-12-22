import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, switchMap, throwError } from 'rxjs';
import { AuthService } from '../services/auth.service';

let emRefresh = false;

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const token = auth.token;
  const reqAutenticada = token
    ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` }, withCredentials: true })
    : req.clone({ withCredentials: true });

  return next(reqAutenticada).pipe(
    catchError((erro: HttpErrorResponse) => {
      if (erro.status === 401 && !req.url.includes('/auth/') && !emRefresh) {
        emRefresh = true;
        return auth.refresh().pipe(
          switchMap((resp) => {
            emRefresh = false;
            const retry = req.clone({
              setHeaders: { Authorization: `Bearer ${resp.access_token}` },
              withCredentials: true,
            });
            return next(retry);
          }),
          catchError((err) => {
            emRefresh = false;
            auth.limpar();
            return throwError(() => err);
          }),
        );
      }
      return throwError(() => erro);
    }),
  );
};
