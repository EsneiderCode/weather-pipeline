from datetime import datetime
from pydantic import BaseModel, ValidationError, Field, field_validator
from typing import Literal, Annotated

EventName = Literal["app_open", "product_view", "add_to_cart", "purchase"]

class Event(BaseModel):
    user_id: Annotated[int, Field(gt=0)]
    event_name:  EventName
    event_time: datetime
    @field_validator("event_time")
    @classmethod
    def check_not_in_future(cls, value: datetime) -> datetime:
        if value > datetime.now():
            raise ValueError("Event time cannot be in the future")
        return value

test_records = [
    {"user_id": 1,     "event_name": "app_open",     "event_time": "2026-11-01T10:00:00"},
    {"user_id": "7",   "event_name": "purchase",     "event_time": "2026-11-01T10:20:00"},
    {"user_id": "abc", "event_name": "purchase",     "event_time": "2026-11-01T10:20:00"},
    {"user_id": 2,     "event_name": "product_view"},
    {"user_id": -5,  "event_name": "purchase", "event_time": "2026-11-01T10:20:00"},
{"user_id": 3,   "event_name": "purchse",  "event_time": "2026-11-01T10:20:00"} ,  
{"user_id": 3,   "event_name": "purchase", "event_time": "2099-01-01T10:00:00"} , 
]
if __name__ == "__main__":

    rejected = []
    accepted = []

    for test in test_records:
        try:
            event = Event.model_validate(test)
            accepted.append(event)
        except ValidationError as err:
            rejected.append({"record": test, "errors": err.errors()})

        
    print(f"Accepted: {len(accepted)} | Rejected: {len(rejected)}")

    for item in rejected:
        for error in item["errors"]:
            print(error["loc"], error["type"], "->", error["input"])