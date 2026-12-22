import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const roleGuard = (roles: string[]): CanActivateFn => () => {
  const auth = inject(AuthService);
  const role = auth.role();
  return role && roles.includes(role) ? true : inject(Router).createUrlTree(['/']);
};
