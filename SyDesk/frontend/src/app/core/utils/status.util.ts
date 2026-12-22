import { STATUS_LABEL } from '../models/ticket.model';

export function rotuloStatus(status: string): string {
  return STATUS_LABEL[status as keyof typeof STATUS_LABEL] ?? status;
}

export function classeStatus(status: string): string {
  switch (status) {
    case 'ABERTO':
      return 'selo-azul';
    case 'EM_ANDAMENTO':
      return 'selo-ambar';
    case 'CONCLUIDO':
      return 'selo-verde';
    case 'CANCELADO':
      return 'selo-vermelho';
    case 'ATIVO':
      return 'selo-verde';
    case 'INATIVO':
      return 'selo-cinza';
    default:
      return 'selo-cinza';
  }
}
