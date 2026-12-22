from typing import ClassVar
from pydantic import BaseModel, model_validator

class PartialUpdate(BaseModel):
    campos_limpaveis: ClassVar[set[str]] = set()

    @model_validator(mode="after")
    def validar_payload(self):
        dados = self.model_dump(exclude_unset=True)
        for campo, valor in list(dados.items()):
            if isinstance(valor, str) and valor.strip() == "":
                dados[campo] = None
        uteis = {k: v for k, v in dados.items()
                 if v is not None or k in self.campos_limpaveis}
        if not uteis:
            raise ValueError("Informe ao menos um campo para atualizar.")
        object.__setattr__(self, "_dados_uteis", uteis)
        return self
    def dados_para_update(self) -> dict:
        return getattr(self, "_dados_uteis", {})