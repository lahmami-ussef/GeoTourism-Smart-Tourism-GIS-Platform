from pydantic import BaseModel ,ConfigDict
from app.schemas.category import CategoryRead

class PlaceRead(BaseModel):

    model_config=ConfigDict(from_attributes=True)


    place_id:int 
    name : str 
    name_ar:str | None=None
    description:str|None=None
    address:str|None=None
    phone:str|None=None
    website:str|None=None
    opening_hours:str|None=None
    price_level:int|None=None
    attributes:dict={}
    laltitude:float
    longitude:float
    category:CategoryRead

 