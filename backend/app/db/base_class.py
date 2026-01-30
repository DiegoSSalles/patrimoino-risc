import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import CHAR, Column, DateTime, String, Text, func, select
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import DeclarativeBase, Session, load_only

from app import core
from app.error import CustomException, custom_HTTPException
from app.util.functions import delete_file, pascal_to_snake_case, save_file

from .session import SessionLocal

__all__ = ["Base"]


def generate_uuid():
    return str(uuid.uuid4())


class Response:
    def __init__(self, data: Any, meta: dict | None = None) -> None:
        self.data = data
        self.meta = meta if meta is not None else {}


class Base(DeclarativeBase):
    __name__: str
    id = Column(UUID(as_uuid=True), primary_key=True, default=generate_uuid)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, onupdate=datetime.now)

    @declared_attr
    def __tablename__(cls) -> str:
        return pascal_to_snake_case(cls.__name__)

    def create(self) -> object:
        try:
            _db = SessionLocal()
            data = self
            _db.add(data)
            _db.flush()
            _db.commit()
            _db.refresh(data)
            return data

        except SQLAlchemyError as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def login(self, attribute: str, value: Any, password: str) -> object:
        """executa login em usuario

        Args:
            attribute (str): Nome do atributo para verificar o valor
            value (str): username para efetuar o login
            password (str): senha para ser verificada

        Raises:
            CustomException: 404 usuario ou senha incorretos
            CustomException: 401 status do usuario inativo
            CustomException: 401 senha incorreta_

        Returns:
            object: _description_
        """
        try:
            _db = SessionLocal()

            data = (
                _db.query(self)
                .filter(getattr(self, attribute) == value)
                .first()
            )
            if not data:
                raise CustomException(
                    status_code=404,
                    detail="Usuario ou senha invalidos",
                )
            if hasattr(data, "active"):
                if not data.active:
                    raise CustomException(
                        status_code=401, detail="Usuario Inativo"
                    )

            if not core.verify_password(password, data.password):
                raise CustomException(
                    status_code=401,
                    detail="Usuario ou senha invalidos",
                )
            return data
        except SQLAlchemyError as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def query_by_partial_match(self, attribute: str, value: str) -> object:
        """Realiza uma busca parcial nos registros de uma tabela baseada em um atributo e valor.

        Args:
            attribute (str): Nome do atributo a ser buscado.
            value (str): Valor parcial para busca.
            skip (int, optional): Número de registros para pular (paginação). Padrão: 0.
            limit (int, optional): Máximo de registros a retornar (paginação). Padrão: 100.

        Returns:
            object: Lista de objetos encontrados que correspondem à busca parcial.
        """
        try:
            _db = Session()
            if hasattr(self, attribute):
                pattern = f"%{value}%"
                query = _db.query(self).filter(
                    getattr(self, attribute).ilike(pattern)
                )
                data = query.all()
                return data
            else:
                raise ValueError(
                    f"Atributo '{attribute}' não encontrado na tabela '{self._tablename_}'."
                )
        except SQLAlchemyError as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def query_params(
        self,
        all_data: bool = False,
        attribute: str | None = None,
        value: str | None = None,
        json_string: dict | None = None,
        operator: str = "=",
        skip: int | None = None,
        limit: int | None = None,
        include: list[str] | None = None,
    ) -> object:
        """Este método realiza consultas personalizadas de acordo com a requisição do front-end.

        Args:
            all_data (bool): Se True, retorna uma lista de todos os dados equivalentes.
            attribute (str | None): Nome da chave a ser pesquisada. Deve ser um atributo válido da tabela.
            value (str | None): Conteúdo da busca relacionado à chave.
            operator (str): Operador de comparação. Padrão: "=".
            skip (int | None, optional): Número da página em caso de busca paginada.
            limit (int | None, optional): Quantidade por página.
            exclude (list[str] | None): Lista de atributos a serem excluídos da consulta.

        Raises:
            CustomException: 404 em caso de busca com um atributo não relacionado na tabela.
            CustomException: 422 em caso de uma consulta específica que não sejam passados atributos ou valores para busca.

        Returns:
            object: Retorna um objeto SQLAlchemy podendo ser vazio em caso de não encontrar nenhuma correspondência.
        """

        _db = SessionLocal()
        meta = {"total_items": _db.query(func.count(self.id)).scalar()}

        try:
            query = select(self)
            if attribute:
                # Verificar se o atributo é válido
                if not hasattr(self, attribute):
                    raise CustomException(
                        status_code=404,
                        detail=f"Atributo '{attribute}' não encontrado na tabela '{self.__tablename__}'.",
                    )

                # Construir a condição de filtro com base no operador
                if operator == "=":
                    query = query.filter(getattr(self, attribute) == value)
                elif operator == "~":
                    query = query.filter(
                        getattr(self, attribute).ilike(f"%{value}%")
                    )
                elif operator == "!":
                    query = query.filter(getattr(self, attribute) != value)
                elif operator == "<":
                    query = query.filter(getattr(self, attribute) < value)
                elif operator == ">":
                    query = query.filter(getattr(self, attribute) > value)
                elif operator == "<=":
                    query = query.filter(getattr(self, attribute) <= value)
                elif operator == ">=":
                    query = query.filter(getattr(self, attribute) >= value)
                elif operator == "|":
                    lower, upper = value.split("|")

                    # Tentar converter para diferentes tipos
                    types_to_try = [
                        int,
                        float,
                        lambda x: datetime.strptime(x, "%Y-%m-%d").date(),
                        lambda x: datetime.strptime(x, "%H:%M:%S").time(),
                    ]
                    for conversion_fn in types_to_try:
                        try:
                            lower_value = conversion_fn(lower)
                            upper_value = conversion_fn(upper)

                            # Lidar com intervalos de inteiros, floats, datas ou tempos
                            query = query.filter(
                                getattr(self, attribute).between(
                                    lower_value, upper_value
                                )
                            )
                            break  # Se a conversão for bem-sucedida, não precisamos continuar tentando outros tipos
                        except ValueError:
                            continue  # Se a conversão falhar, tentamos o próximo tipo

                    else:
                        # Se não conseguirmos converter para nenhum tipo, levantamos uma exceção informando o formato correto do intervalo
                        raise CustomException(
                            status_code=422,
                            detail="O intervalo deve estar em um formato compatível com inteiros, floats, datas ou tempos.",
                        )
                else:
                    raise CustomException(
                        status_code=422,
                        detail=f"Operador '{operator}' não suportado.",
                    )
            if json_string:
                # Verificar se há campos inválidos no json_string
                invalid_fields = [
                    field
                    for field in json_string.keys()
                    if not hasattr(self, field)
                ]
                if invalid_fields:
                    raise CustomException(
                        status_code=404,
                        detail=f"Os campos '{', '.join(invalid_fields)}' não encontrados na tabela '{self.__tablename__}'.",
                    )

                # Construir condições de filtro para cada par chave-valor do json_string
                for field, val in json_string.items():
                    if operator == "=":
                        query = query.filter(getattr(self, field) == val)
                    elif operator == "~":
                        attribute_type = (
                            getattr(self, field).property.columns[0].type
                        )
                        if not isinstance(
                            attribute_type, (String, Text, CHAR)
                        ):
                            raise CustomException(
                                422,
                                f"O operador ILIKE não pode ser aplicado ao tipo de dados do atributo '{field}'.",
                            )
                        query = query.filter(
                            getattr(self, field).ilike(f"%{val}%")
                        )
                    else:
                        raise CustomException(
                            status_code=422,
                            detail=f"Operador '{operator}' não suportado para json_string.",
                        )
            if include:
                include_columns = [
                    getattr(self, col) for col in include if hasattr(self, col)
                ]
                query = query.options(load_only(*include_columns))
            if skip is not None and limit is not None:
                _offset = skip * limit
                query = query.offset(_offset).limit(limit)
            if all_data:
                data = _db.execute(query).scalars().unique().all()
            else:
                data = _db.execute(query).scalar_one()

            return Response(data=data, meta=meta)

        except Exception as e:
            raise custom_HTTPException(e)

        finally:
            _db.close()

    @classmethod
    def remove(self, id: UUID) -> str:
        """metodo utilizado para remover um dado da tabela correspondente

        Args:
            uuid (UUID): Id do dado a ser removido.

        Raises:
            CustomException: 404 em caso de nao encontar dado correspondete ao id remetido.
            CustomException: 400 em caso de um problema durante a exclusão

        Returns:
            str: retorna ok em caso de sucesso.
        """
        try:
            _db = SessionLocal()
            data = _db.query(self).filter_by(uuid=uuid).first()
            if not data:
                raise CustomException(
                    status_code=404, detail="Dado não encontrado"
                )
            _db.delete(data)
            _db.commit()
            return "OK"
        except Exception as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def remove_data_and_files(self, id: UUID, files: list) -> str:
        """metodo utilizado para remover um dado da tabela correspondente

        Args:
            uuid (UUID): Id do dado a ser removido.

        Raises:
            CustomException: 404 em caso de nao encontar dado correspondete ao id remetido.
            CustomException: 400 em caso de um problema durante a exclusão

        Returns:
            str: retorna ok em caso de sucesso.
        """
        try:
            _db = SessionLocal()
            exclude_files = []
            data = _db.query(self).filter_by(uuid=uuid).first()
            if not data:
                raise CustomException(
                    status_code=404, detail="Dado não encontrado"
                )
            for f in files:
                attr = getattr(data, f)
                if attr:
                    exclude_files.append(attr)

            _db.delete(data)
            _db.commit()

            for exclude_f in exclude_files:
                delete_file(core.settings.UPLOAD_DIR, exclude_f)
            return "OK"
        except Exception as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def update(self, id: UUID, **json_data) -> object:
        """funçao para atuilizar dados de uma tabela a partir de um dict

        Args:
            uuid (UUID): UUID do dado a ser atualizado

        Raises:
            CustomException: 404 caso nao haja correspondeica do uuid a dados nesta tabela

        Returns:
            object: retorna o objeto atualizado
        """
        try:
            _db = SessionLocal()
            data = _db.query(self).filter_by(id=id).first()
            if not data:
                raise CustomException(
                    status_code=404,
                    detail="Dado não encontrado",
                )
            for key, value in json_data.items():
                setattr(data, key, value)
            _db.add(data)
            _db.commit()
            _db.refresh(data)
            return data
        except Exception as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()

    @classmethod
    def update_form(self, id: UUID, files: list, **form) -> object:
        """funçao para atuilizar dados de uma tabela a partir de um dict

        Args:
            uuid (UUID): UUID do dado a ser atualizado

        Raises:
            CustomException: 404 caso nao haja correspondeica do uuid a dados nesta tabela

        Returns:
            object: retorna o objeto atualizado
        """
        try:
            _db = SessionLocal()
            list_exclude_files = []
            except_exlude_files = []
            data = _db.query(self).filter_by(uuid=uuid).first()
            if not data:
                raise CustomException(
                    status_code=404,
                    detail="Dado não encontrado",
                )

            for key, value in form.items():
                if value or str(type(value)) == "<class 'bool'>":
                    if key in files:
                        list_exclude_files.append(getattr(data, key))
                        filename = save_file(value, "image")
                        except_exlude_files.append(filename)
                        setattr(data, key, filename)
                    else:
                        setattr(data, key, value)
            _db.add(data)
            _db.commit()
            _db.refresh(data)
            if list_exclude_files:
                for filename in list_exclude_files:
                    delete_file(core.settings.UPLOAD_DIR, filename)
            return data

        except Exception as e:
            if except_exlude_files:
                for filename in except_exlude_files:
                    delete_file(core.settings.UPLOAD_DIR, filename)
            raise custom_HTTPException(e)

        finally:
            _db.close()

    @classmethod
    def create_form(self, files: list, **form) -> object:
        try:
            _db = SessionLocal()
            except_exlude_files = []
            data = self()
            for key, value in form.items():
                if value:
                    for f in files:
                        if key == f:
                            filename = save_file(value, f[key])
                            except_exlude_files.append(filename)
                            setattr(data, key, filename)
                        else:
                            setattr(data, key, value)
            _db.add(data)
            _db.commit()
            _db.refresh(data)
            return data

        except Exception as e:
            if except_exlude_files:
                for filename in except_exlude_files:
                    delete_file(core.settings.UPLOAD_DIR, filename)
            raise custom_HTTPException(e)

        finally:
            _db.close()

    @classmethod
    def get(
        self,
        attribute: str | None = None,
        value: Any | None = None,
    ) -> object:
        """_summary_

        Args:
            attribute (str): _description_
            value (Any): _description_

        Returns:
            object: _description_
        """
        try:
            _db = SessionLocal()
            data = (
                _db.query(self)
                .filter(getattr(self, attribute) == value)
                .first()
            )

            return data
        except Exception as e:
            raise custom_HTTPException(e)
        finally:
            _db.close()


