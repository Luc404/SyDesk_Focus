import { STATUS_LABEL, PESO_PRIORIDADE } from './core/models/ticket.model';

describe('modelos de ticket', () => {
  it('mapeia EM_ANDAMENTO para "Aguardando validação"', () => {
    expect(STATUS_LABEL.EM_ANDAMENTO).toBe('Aguardando validação');
  });

  it('ordena ALTA antes de MEDIA e BAIXA', () => {
    expect(PESO_PRIORIDADE.ALTA).toBeLessThan(PESO_PRIORIDADE.MEDIA);
    expect(PESO_PRIORIDADE.MEDIA).toBeLessThan(PESO_PRIORIDADE.BAIXA);
  });
});
