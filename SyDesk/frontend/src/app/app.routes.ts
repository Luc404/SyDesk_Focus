import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';
import { roleGuard } from './core/guards/role.guard';
import { LayoutComponent } from './shared/layout/layout.component';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./pages/login/login.component').then((m) => m.LoginComponent),
  },
  {
    path: 'cadastro',
    loadComponent: () => import('./pages/cadastro/cadastro.component').then((m) => m.CadastroComponent),
  },
  {
    path: 'esqueceu-senha',
    loadComponent: () =>
      import('./pages/esqueceu-senha/esqueceu-senha.component').then((m) => m.EsqueceuSenhaComponent),
  },
  {
    path: 'redefinir-senha',
    loadComponent: () =>
      import('./pages/redefinir-senha/redefinir-senha.component').then((m) => m.RedefinirSenhaComponent),
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        path: '',
        loadComponent: () => import('./pages/home/home.component').then((m) => m.HomeComponent),
      },
      {
        path: 'meus-chamados',
        loadComponent: () =>
          import('./pages/meus-chamados/meus-chamados.component').then((m) => m.MeusChamadosComponent),
      },
      {
        path: 'chamados/:id',
        loadComponent: () =>
          import('./pages/detalhe-chamado/detalhe-chamado.component').then((m) => m.DetalheChamadoComponent),
      },
      {
        path: 'tecnico',
        canActivate: [roleGuard(['TECNICO', 'ADMIN'])],
        loadComponent: () =>
          import('./pages/fila-tecnico/fila-tecnico.component').then((m) => m.FilaTecnicoComponent),
      },
      {
        path: 'admin',
        canActivate: [roleGuard(['ADMIN'])],
        children: [
          {
            path: '',
            loadComponent: () =>
              import('./pages/painel-admin/painel-admin.component').then((m) => m.PainelAdminComponent),
          },
          {
            path: 'usuarios',
            loadComponent: () =>
              import('./pages/admin/usuarios.component').then((m) => m.AdminUsuariosComponent),
          },
          {
            path: 'convites',
            loadComponent: () =>
              import('./pages/admin/convites.component').then((m) => m.AdminConvitesComponent),
          },
          {
            path: 'servicos',
            loadComponent: () =>
              import('./pages/admin/servicos.component').then((m) => m.AdminServicosComponent),
          },
          {
            path: 'setores',
            loadComponent: () =>
              import('./pages/admin/setores.component').then((m) => m.AdminSetoresComponent),
          },
          {
            path: 'unidades',
            loadComponent: () =>
              import('./pages/admin/unidades.component').then((m) => m.AdminUnidadesComponent),
          },
          {
            path: 'equipe',
            loadComponent: () =>
              import('./pages/admin/equipe.component').then((m) => m.AdminEquipeComponent),
          },
        ],
      },
      {
        path: 'gestor',
        loadComponent: () =>
          import('./pages/painel-gestor/painel-gestor.component').then((m) => m.PainelGestorComponent),
      },
      {
        path: 'chat-ia',
        loadComponent: () => import('./pages/chat-ia/chat-ia.component').then((m) => m.ChatIaComponent),
      },
      {
        path: 'conversas',
        loadComponent: () =>
          import('./pages/conversas/conversas.component').then((m) => m.ConversasComponent),
      },
    ],
  },
  { path: '**', redirectTo: '' },
];
