from pydantic import BaseModel , ConfigDict 

class CategoryRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    category_id:int
    name:str 
    description:str|None=None
    icon:str | None=None
