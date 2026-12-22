from pydantic import BaseModel, ConfigDict
class ORModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class MensagemResponse(BaseModel):
    mensagem: str
    