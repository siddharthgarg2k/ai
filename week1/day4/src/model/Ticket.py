from pydantic import BaseModel

class Ticket(BaseModel):
    customerName: str
    productName: str
    issue: str
    customerEmail: str
    customerPhone: str