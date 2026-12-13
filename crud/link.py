from crud.base import CRUDBase
from models.link import Link
from schemas.link import LinkCreate, LinkUpdate

link = CRUDBase[Link, LinkCreate, LinkUpdate](Link)
