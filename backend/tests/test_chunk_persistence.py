import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.models.chunk import Chunk
from tests.test_document_model import _doc, _workspace


@pytest.mark.integration
@pytest.mark.asyncio
async def test_chunks_enforce_workspace_and_unique_position():
    async with SessionLocal() as session:
        user, workspace = await _workspace(session)
        _, other = await _workspace(session)
        document = _doc(user, workspace)
        session.add(document)
        await session.flush()
        session.add(
            Chunk(
                document_id=document.id,
                workspace_id=workspace.id,
                chunk_index=0,
                conteudo="primeiro",
            )
        )
        await session.flush()
        for chunk in (
            Chunk(
                document_id=document.id,
                workspace_id=other.id,
                chunk_index=1,
                conteudo="outro tenant",
            ),
            Chunk(
                document_id=document.id,
                workspace_id=workspace.id,
                chunk_index=0,
                conteudo="posição repetida",
            ),
        ):
            with pytest.raises(IntegrityError):
                async with session.begin_nested():
                    session.add(chunk)
                    await session.flush()
        await session.rollback()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_chunk_failure_rolls_back_document():
    async with SessionLocal() as session:
        user, workspace = await _workspace(session)
        document = _doc(user, workspace)
        session.add(document)
        await session.flush()
        document_id = document.id
        session.add_all(
            [
                Chunk(
                    document_id=document_id,
                    workspace_id=workspace.id,
                    chunk_index=0,
                    conteudo="a",
                ),
                Chunk(
                    document_id=document_id,
                    workspace_id=workspace.id,
                    chunk_index=0,
                    conteudo="b",
                ),
            ]
        )
        with pytest.raises(IntegrityError):
            await session.flush()
        await session.rollback()
        assert (
            await session.scalar(
                select(func.count())
                .select_from(Chunk)
                .where(Chunk.document_id == document_id)
            )
            == 0
        )
