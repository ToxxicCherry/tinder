from pydantic_settings import BaseSettings
from pydantic import BaseModel, field_validator
from selenium.webdriver.common.by import By
from typing import Optional


class Url(BaseModel):
    url: str


class Urls(BaseModel):
    explore: Url
    recs: Url
    map: Url


class Locator(BaseModel):
    by: str
    value: str

    @field_validator("by", mode="before")
    @classmethod
    def parse_by(cls, v):
        aliases = {
            'tag name': 'tag_name',
        }
        v = aliases.get(v, v)

        method = getattr(By, v.upper(), None)
        if not method:
            raise ValueError(f"Invalid locator method: {v}")
        return method


    @property
    def as_tuple(self) -> tuple[str, str]:
        return self.by, self.value

    def map_city_locator(self, city: str) -> tuple[str, str]:
        return self.by, self.value.replace('city', city)



class Locators(BaseModel):
    photo: Locator
    improve_like: Locator
    no_ladies: Locator
    active_like: Locator
    ltp: Locator
    ltp_alter: Locator
    lsp: Locator
    for_fun: Locator
    friends: Locator
    nothing_serious: Locator
    body: Locator
    map_input: Locator
    map_city: Locator
    map_city_confirm: Locator
    ltp_tab: Locator
    boost: Locator

class Selenium(BaseModel):
    binary_location: str
    arg_user_data_dir: str
    arg_profile_dir: str


class Db(BaseModel):
    url: str


class Settings(BaseSettings):
    locators: Optional[Locators] = None
    urls: Optional[Urls] = None
    db: Optional[Db] = None
    cities: Optional[list[str]] = None
    selenium: Optional[Selenium] = None

    model_config = {
        "env_file": ".env",
        "env_nested_delimiter": "__"
    }

    @field_validator("cities", mode="before")
    @classmethod
    def load_cities_from_json(cls, v):
        import json
        from pathlib import Path
        if v is None:
            path = Path("cities.json")
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
            else:
                return []
        return v


settings = Settings()
