from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal, Annotated

WeatherCity = Literal["Berlin", "Leipzig", "Chemnitz"]

class Weather(BaseModel):
    city: WeatherCity
    temperature: Annotated[float, Field(ge=-60, le=60)]
    measured_at: datetime
