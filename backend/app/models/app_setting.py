from sqlmodel import Field, SQLModel


class AppSetting(SQLModel, table=True):
    """A runtime setting changed from the dashboard, stored as text under a short key."""

    __tablename__ = "app_setting"

    key: str = Field(primary_key=True)
    value: str
