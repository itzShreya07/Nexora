from pydantic import BaseModel


class NotificationCreate(BaseModel):

    notification_type: str
    recipient: str
    message: str


class NotificationUpdate(BaseModel):

    status: str